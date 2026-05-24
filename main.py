import os
import asyncio
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Any, Dict
from contextlib import asynccontextmanager 

from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field
from dotenv import load_dotenv

# LangChain imports 
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
try:
    from langchain_groq import ChatGroq
except Exception:
    ChatGroq = None

from utils.tools import (
    build_chat_title_prompt,
    build_pdf_answer_prompt,
)

# RAG Engine import is deferred until startup to avoid import-time side effects

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv() 

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
PDF_FOLDER = Path("data/pdfs")
REFUSAL_SIMILARITY_THRESHOLD = 0.2


class InMemoryChatStore:
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    async def create_session(self, session_id: str, title: str) -> None:
        self.sessions[session_id] = {
            "id": session_id,
            "title": title,
            "created_at": datetime.utcnow(),
            "messages": [],
        }

    async def update_session_title(self, session_id: str, title: str) -> None:
        session = self.sessions.get(session_id)
        if session:
            session["title"] = title

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self.sessions.get(session_id)

    async def add_message(self, session_id: str, role: str, content: str) -> None:
        session = self.sessions.get(session_id)
        if not session:
            raise KeyError(session_id)
        session["messages"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow(),
        })

    async def get_chat_history(self, session_id: str) -> List[Dict[str, Any]]:
        session = self.sessions.get(session_id)
        if not session:
            return []
        return session["messages"]

    async def list_sessions(self) -> List[Dict[str, Any]]:
        sessions = []
        for session in self.sessions.values():
            sessions.append({
                "id": session["id"],
                "title": session["title"],
                "created_at": session["created_at"],
                "message_count": len(session["messages"]),
            })
        sessions.sort(key=lambda item: item["created_at"], reverse=True)
        return sessions

    async def delete_session(self, session_id: str) -> bool:
        return self.sessions.pop(session_id, None) is not None


chat_store = InMemoryChatStore()

# RAG engine will be initialized at application startup. Keep as None until then.
rag_engine: Optional[Any] = None
chat_llm: Optional[Any] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
 
    logger.info("Starting up application...")

    # Initialize RAG engine during startup; failures should not prevent the app from
    # starting so Swagger / OpenAPI remain available for debugging.
    global rag_engine
    try:
        # Import here to avoid heavy dependencies during module import
        from utils.rag_engine import RAGEngine

        rag_engine = RAGEngine(
            collection_name="bahria_university_docs",
            persist_directory="./chroma_data",
            chunk_size=1000,
            chunk_overlap=200
        )
        logger.info("RAG Engine initialized in startup")
    except Exception as e:
        logger.error(f"RAG Engine failed to initialize at startup: {e}", exc_info=True)

    global chat_llm
    try:
        # Prefer Gemini if configured
        if GEMINI_API_KEY:
            try:
                import google.generativeai as genai

                genai.configure(api_key=GEMINI_API_KEY)
                chat_llm = {"type": "gemini", "client": genai}
                logger.info("Gemini chat model initialized in startup")
            except Exception as e:
                logger.error(f"Gemini initialization failed: {e}", exc_info=True)

        # Fallback to Groq if available
        if chat_llm is None and GROQ_API_KEY and ChatGroq is not None:
            chat_llm = {"type": "groq", "client": ChatGroq(temperature=0, model_name="llama-3.1-8b-instant", api_key=GROQ_API_KEY)}
            logger.info("Groq chat model initialized in startup")
    except Exception as e:
        logger.error(f"Chat model failed to initialize at startup: {e}", exc_info=True)

    try:
        await _ingest_local_pdfs()
    except Exception as e:
        logger.error(f"Startup PDF auto-ingest failed: {e}", exc_info=True)

    yield

    logger.info("Shutting down application...")

# --- APP DEFINITION ---
app = FastAPI(title="BU Chatbot API", lifespan=lifespan)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"], 
)

frontend_dir = "frontend_build" if os.path.isdir("frontend_build") else "frontend"
templates = Jinja2Templates(directory=frontend_dir)

# --- API MODELS ---
class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="User query text")
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str

# RAG Engine Models
class TextIngestionRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to ingest")
    source: str = Field(default="document", description="Source identifier")

class IngestionResponse(BaseModel):
    status: str
    message: str
    stats: dict

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="Query text")
    n_results: int = Field(default=5, ge=1, le=10, description="Number of results")

class RetrievalResult(BaseModel):
    content: str
    similarity_score: float
    metadata: dict

class QueryResponse(BaseModel):
    results: List[RetrievalResult]
    query: str

class SystemStats(BaseModel):
    status: str
    database: dict
    embedding_model: dict
    chunker_config: dict

# --- HELPER FUNCTIONS ---
async def get_formatted_history(session_id: str):
    
    if not session_id:
        return []
        
    db_messages = await chat_store.get_chat_history(session_id)
    formatted_history = []
    
    for msg in db_messages:
        if msg["role"] == "user":
            formatted_history.append(HumanMessage(content=msg["content"]))
        else:
            formatted_history.append(AIMessage(content=msg["content"]))
            
    return formatted_history

# --- API ENDPOINTS ---

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request
    })


def _require_rag_engine() -> Any:
    global rag_engine
    if rag_engine is None:
        from utils.rag_engine import RAGEngine

        rag_engine = RAGEngine(
            collection_name="bahria_university_docs",
            persist_directory="./chroma_data",
            chunk_size=1000,
            chunk_overlap=200,
        )
    return rag_engine


def _require_chat_llm() -> Any:
    if chat_llm is None:
        raise HTTPException(status_code=503, detail="Chat model not initialized")
    return chat_llm


async def _generate_chat_title(user_message: str, context_text: str) -> str:
    if chat_llm is not None:
        try:
            # Build a simple title prompt and invoke the configured LLM
            prompt = build_chat_title_prompt()
            # Use a generic invoker that supports Groq (LangChain) and Gemini (google.generativeai)
            title = await _invoke_llm(prompt, {"user_message": user_message, "context": context_text})
            cleaned_title = " ".join(title.replace("\n", " ").split()).strip("-:;,. ")
            if cleaned_title:
                return cleaned_title[:60]
        except Exception as e:
            logger.warning(f"Failed to generate chat title with LLM: {e}")

    fallback_words = [word.strip(".,!?;:") for word in user_message.split()[:6] if word.strip()]
    fallback_title = " ".join(fallback_words).strip()
    return fallback_title[:60] if fallback_title else "Bahria University Chat"


def _build_extractive_pdf_answer(retrieved_docs: List[Dict[str, Any]]) -> str:
    if not retrieved_docs:
        return "No relevant PDF context was found in the indexed documents."

    snippets = []
    for doc in retrieved_docs[:3]:
        content = (doc.get("content") or "").strip()
        if content:
            snippets.append(content[:500])

    if not snippets:
        return "No relevant PDF context was found in the indexed documents."

    return (
        "Based on the PDF context, here is the most relevant information I found:\n\n"
        + "\n\n".join(f"- {snippet}" for snippet in snippets)
    )


def _best_similarity_score(retrieved_docs: List[Dict[str, Any]]) -> float:
    if not retrieved_docs:
        return 0.0

    scores = []
    for doc in retrieved_docs:
        score = doc.get("similarity_score")
        if isinstance(score, (int, float)):
            scores.append(float(score))
    return max(scores) if scores else 0.0


async def _ingest_local_pdfs() -> None:
    if not PDF_FOLDER.exists():
        logger.info("No data/pdfs folder found, skipping auto-ingest")
        return

    pdf_paths = sorted(PDF_FOLDER.glob("*.pdf"))
    if not pdf_paths:
        logger.info("No PDFs found in data/pdfs, skipping auto-ingest")
        return

    rag = _require_rag_engine()
    for pdf_path in pdf_paths:
        try:
            await asyncio.to_thread(rag.ingest_pdf, str(pdf_path))
            logger.info(f"Auto-ingested PDF at startup: {pdf_path.name}")
        except Exception as e:
            logger.error(f"Failed to auto-ingest {pdf_path}: {e}", exc_info=True)


async def _invoke_llm(prompt_template, kwargs: dict, system_context: str = "") -> str:
    """Invoke the configured LLM using either LangChain-compatible Groq or google.generativeai (Gemini).

    - `prompt_template` is a ChatPromptTemplate (used for Groq path).
    - `kwargs` contains variables for the prompt template (e.g., user_message, context).
    - `system_context` is a string to append to the system prompt for non-LangChain clients.
    """
    global chat_llm
    if chat_llm is None:
        raise RuntimeError("No chat LLM configured")

    # Groq via LangChain (keeps existing chain behavior)
    if chat_llm.get("type") == "groq":
        llm_client = chat_llm.get("client")
        chain = prompt_template | llm_client | StrOutputParser()
        return await chain.ainvoke(kwargs)

    # Gemini via google.generativeai
    if chat_llm.get("type") == "gemini":
        genai = chat_llm.get("client")
        # Build a plain-text prompt combining system + context + user input
        user_input = kwargs.get("input") or kwargs.get("user_message") or ""
        context_text = kwargs.get("context") or ""
        system_prompt = (
            "You are a helpful assistant for Bahria University. Use the provided PDF context to answer the user's question. "
            "If the PDF contains the answer, provide a concise response and cite the page/section when possible. "
            "If not, state that the information is not available in the provided documents."
        )
        full_prompt = system_prompt + "\n\nPDF CONTEXT:\n" + context_text + "\n\nUser: " + user_input

        # Use the synchronous client in a thread
        def _call_genai():
            try:
                model = genai.GenerativeModel(GEMINI_MODEL)
                resp = model.generate_content(full_prompt)
                return (getattr(resp, "text", "") or "").strip()
            except Exception as e:
                return f"LLM call failed: {e}"

        result = await asyncio.to_thread(_call_genai)
        return result

    raise RuntimeError("Unsupported chat LLM type")

@app.post("/api/chat", response_model=ChatResponse)
async def chat(msg: ChatMessage):
    session_id = msg.session_id
    needs_title_update = False
    existing_session = await chat_store.get_session(session_id) if session_id else None

    if not session_id or not existing_session:
        session_id = str(uuid.uuid4())
        title = " ".join(msg.message.split()[:5]).strip()
        if not title:
            title = "New Chat"
        await chat_store.create_session(session_id, title)
        needs_title_update = True
    elif existing_session.get("title") in {"New Chat", "Loading...", "Untitled Chat"}:
        needs_title_update = True
    
    history_chain = await get_formatted_history(session_id)

    try:
        rag = _require_rag_engine()

        retrieved_docs = rag.retrieve(msg.message, n_results=5)
        context_text = "\n\n".join(
            f"[Source {index + 1}] {doc['content']}"
            for index, doc in enumerate(retrieved_docs)
        ) or "No specific rules found in the knowledge base."

        best_similarity = _best_similarity_score(retrieved_docs)
        logger.info(f"Chat query: '{msg.message}' -> retrieved {len(retrieved_docs)} documents, best_similarity={best_similarity}")

        if not retrieved_docs:
            response = "No relevant PDF context was found in the indexed documents."
        elif chat_llm is not None:
            # Use the configured LLM to synthesize an answer from the retrieved PDF context
            try:
                prompt = build_pdf_answer_prompt()
                response = await _invoke_llm(prompt, {"chat_history": history_chain, "context": context_text, "input": msg.message})
                if not response or not response.strip():
                    response = _build_extractive_pdf_answer(retrieved_docs)
            except Exception as e:
                logger.error(f"LLM answer generation failed, falling back to extractive: {e}", exc_info=True)
                response = _build_extractive_pdf_answer(retrieved_docs)
        else:
            response = _build_extractive_pdf_answer(retrieved_docs)

        if needs_title_update:
            generated_title = await _generate_chat_title(msg.message, context_text)
            await chat_store.update_session_title(session_id, generated_title)

        await chat_store.add_message(session_id, "user", msg.message)
        await chat_store.add_message(session_id, "assistant", response)
        
        return ChatResponse(response=response, session_id=session_id)
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail="An error occurred while processing your request. Please try again later."
        )

@app.post("/api/new-chat")
async def new_chat():
    """Start a new chat session"""
    session_id = str(uuid.uuid4())
    title = "New Chat"
    await chat_store.create_session(session_id, title)
    return {
        "status": "ok",
        "message": "New chat started",
        "session_id": session_id,
        "title": title,
    }

@app.get("/api/chats")
async def get_chats():
    """Get all chat sessions"""
    try:
        return {"chats": await chat_store.list_sessions()}
    except Exception as e:
        logger.error(f"Error fetching chats: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve chat sessions. Please try again later."
        )

@app.get("/api/chats/{session_id}")
async def get_chat(session_id: str):
    try:
        session = await chat_store.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        history_messages = await chat_store.get_chat_history(session_id)
        
        formatted_messages = []
        for msg in history_messages:
            formatted_messages.append({
                "role": msg["role"],
                "content": msg["content"],
                "timestamp": msg["timestamp"].isoformat()
            })
        
        return {
            "id": session_id,
            "title": session["title"],
            "created_at": session["created_at"].isoformat(),
            "messages": formatted_messages
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching chat {session_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve chat session. Please try again later."
        )

@app.delete("/api/chats/{session_id}")
async def delete_chat(session_id: str):
    try:
        if not await chat_store.get_session(session_id):
            raise HTTPException(status_code=404, detail="Chat not found")
        
        await chat_store.delete_session(session_id)
        
        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting chat {session_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to delete chat session. Please try again later."
        )

# --- RAG ENGINE ROUTES ---

@app.post("/api/ingest/text", response_model=IngestionResponse)
async def ingest_text(request: TextIngestionRequest):
    """Ingest text into the RAG system"""
    try:
        logger.info(f"Ingesting text from: {request.source}")
        stats = _require_rag_engine().ingest_text(request.text, source=request.source)
        
        return IngestionResponse(
            status="success",
            message=f"Successfully ingested {stats['total_chunks']} chunks",
            stats=stats
        )
    except Exception as e:
        logger.error(f"Error ingesting text: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=400,
            detail=f"Failed to ingest text: {str(e)}"
        )

@app.post("/api/ingest/pdf", response_model=IngestionResponse)
async def ingest_pdf(file: UploadFile = File(...)):
    """Ingest a PDF file into the RAG system"""
    try:
        # Save uploaded file temporarily
        temp_path = f"./temp_{file.filename}"
        contents = await file.read()
        
        with open(temp_path, "wb") as f:
            f.write(contents)
        
        logger.info(f"Ingesting PDF: {file.filename}")
        stats = _require_rag_engine().ingest_pdf(temp_path)
        
        # Clean up temp file
        import os
        os.remove(temp_path)
        
        return IngestionResponse(
            status="success",
            message=f"Successfully ingested PDF: {file.filename}",
            stats=stats
        )
    except Exception as e:
        logger.error(f"Error ingesting PDF: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=400,
            detail=f"Failed to ingest PDF: {str(e)}"
        )

@app.post("/api/retrieve", response_model=QueryResponse)
async def retrieve_documents(request: QueryRequest):
    """Retrieve relevant documents using RAG"""
    try:
        logger.info(f"Retrieving documents for query: {request.query}")
        results = _require_rag_engine().retrieve(request.query, n_results=request.n_results)
        
        # Convert to response format
        retrieval_results = [
            RetrievalResult(
                content=result["content"],
                similarity_score=result["similarity_score"],
                metadata=result["metadata"]
            )
            for result in results
        ]
        
        return QueryResponse(
            results=retrieval_results,
            query=request.query
        )
    except Exception as e:
        logger.error(f"Error retrieving documents: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=400,
            detail=f"Failed to retrieve documents: {str(e)}"
        )

@app.get("/api/rag/stats", response_model=SystemStats)
async def get_rag_stats():
    """Get statistics about the RAG system"""
    try:
        stats = _require_rag_engine().get_stats()
        return SystemStats(
            status="ok",
            database=stats.get("database", {}),
            embedding_model=stats.get("embedding_model", {}),
            chunker_config=stats.get("chunker_config", {})
        )
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get statistics: {str(e)}"
        )

@app.post("/api/rag/clear")
async def clear_rag_system():
    """Clear all data from the RAG system"""
    try:
        logger.warning("Clearing RAG system")
        _require_rag_engine().clear()
        
        return {
            "status": "success",
            "message": "RAG system cleared successfully"
        }
    except Exception as e:
        logger.error(f"Error clearing RAG system: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear RAG system: {str(e)}"
        )

# --- STATIC FILES ---
app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    
