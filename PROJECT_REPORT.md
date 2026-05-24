# BU Chatbot Project Report

## 1. Project Overview

BU Chatbot is an AI-powered chatbot designed to answer questions about Bahria University using information extracted from local PDF documents. The system uses a Retrieval-Augmented Generation approach, commonly called RAG, where relevant document content is first retrieved from a vector database and then used to generate an answer for the user.

The project contains a FastAPI backend, a React and Vite frontend, and a Chroma DB vector database for storing document embeddings. Chat sessions are currently stored in memory, while document chunks and embeddings are persisted in Chroma DB.

The main purpose of this project is to provide students or users with quick answers about Bahria University topics such as admissions, fee structure, courses, facilities, policies, and other university-related information available in uploaded or locally stored PDF documents.

## 2. Technology Stack

The backend is built using FastAPI. It exposes REST API endpoints for chat, PDF ingestion, text ingestion, document retrieval, and RAG system statistics.

The frontend is built using React with Vite. It provides a chat interface where users can start new conversations, send questions, view AI responses, and manage in-memory chat sessions.

Chroma DB is used as the vector database. It stores document chunks along with their embeddings and metadata.

FastEmbed is used to generate vector embeddings from text. These embeddings allow the system to search for semantically similar document chunks based on the user query.

Groq or Gemini can be used as the language model provider when an API key is configured. If no external AI model is configured, the backend falls back to a readable extractive response using the retrieved PDF context.

## 3. Main Project Structure

```text
BU-Chatbot/
├── main.py
├── requirements.txt
├── README.md
├── utils/
│   ├── rag_engine.py
│   ├── text_chunker.py
│   ├── pdf_processor.py
│   ├── embeddings.py
│   ├── vector_db.py
│   └── tools.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── hooks/
│   │   ├── services/
│   │   └── components/
│   └── package.json
├── frontend_build/
├── data/
│   ├── pdfs/
│   └── markdowns/
└── chroma_data/
```

`main.py` is the main backend entry point. It creates the FastAPI app, initializes the RAG engine, manages chat sessions, defines API routes, and serves the built frontend.

The `utils/` folder contains the complete RAG pipeline. It handles PDF processing, markdown conversion, text chunking, embedding generation, vector storage, and retrieval.

The `frontend/` folder contains the React application. It includes the chat UI, sidebar, message bubbles, input box, chat service calls, and chat state hooks.

The `frontend_build/` folder contains the production frontend build served by FastAPI.

The `data/pdfs/` folder stores local PDF files used as source documents.

The `data/markdowns/` folder stores markdown files generated from processed PDFs.

The `chroma_data/` folder stores the persistent Chroma DB database.

## 4. System Architecture

The system follows a client-server architecture.

The user interacts with the React frontend. When the user sends a message, the frontend sends an HTTP request to the FastAPI backend. The backend retrieves relevant document chunks from Chroma DB, optionally sends the retrieved context to an LLM, generates an answer, saves the chat messages in memory, and returns the response to the frontend.

The frontend then displays the assistant response in the chat window.

High-level architecture:

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Backend
  |
  v
RAG Engine
  |
  +--> PDF Processor
  +--> Text Chunker
  +--> FastEmbed Embeddings
  +--> Chroma Vector DB
  |
  v
Groq/Gemini LLM or Extractive Fallback
  |
  v
Final Answer
```

## 5. Full Chat Flow

When a user asks a question in the chat interface, the following steps happen:

1. The user types a question in the frontend chat input.

2. The React frontend sends a `POST /api/chat` request to the backend. The request contains the user message and optionally the current chat session ID.

3. The backend checks if the chat session already exists. If no session exists, a new session ID is created using UUID.

4. The backend sends the user query to the RAG engine.

5. The RAG engine converts the user query into an embedding using FastEmbed.

6. The query embedding is searched against stored document embeddings in Chroma DB.

7. Chroma DB returns the most relevant document chunks.

8. The backend builds a context string from the retrieved chunks.

9. If Gemini or Groq is configured, the backend sends the user question and retrieved PDF context to the language model.

10. The language model generates a concise answer based only on the retrieved PDF context.

11. If no language model is configured, or if the LLM fails, the backend returns an extractive fallback response using the retrieved document snippets.

12. The backend stores both the user message and assistant response in memory.

13. The frontend receives the response and displays it in the chat window.

## 6. RAG Pipeline Flow

RAG means Retrieval-Augmented Generation. Instead of asking the AI model to answer from general knowledge only, this project first retrieves relevant information from university PDFs and then uses that information to answer the user.

The RAG pipeline has two major stages: ingestion and retrieval.

## 7. Document Ingestion Flow

Document ingestion is the process of taking PDF or text data and storing it in the vector database.

For PDF ingestion:

1. A PDF file is loaded from `data/pdfs/` or uploaded through the API.

2. `utils/pdf_processor.py` extracts text from each PDF page using PyPDF2.

3. The extracted text is converted into markdown-like format. Page markers are converted into headings such as `## Page 1`.

4. The generated markdown is saved in `data/markdowns/` for inspection.

5. `utils/text_chunker.py` splits the markdown text into smaller chunks. The chunker is markdown-aware, so it can use headings and page sections to create meaningful chunks.

6. `utils/embeddings.py` generates vector embeddings for each chunk using FastEmbed.

7. `utils/vector_db.py` stores the chunks, embeddings, IDs, and metadata in Chroma DB.

8. The vector database persists this information inside `chroma_data/`.

## 8. Retrieval Flow

When the user asks a question:

1. The query is converted into an embedding.

2. Chroma DB compares the query embedding with stored document embeddings.

3. The most similar document chunks are returned.

4. These chunks become the context for answer generation.

5. The LLM uses the retrieved context to generate an answer.

This makes the chatbot more document-grounded and reduces the chance of unsupported answers.

## 9. Backend Components

## 9.1 `main.py`

`main.py` is the central backend file. It defines the FastAPI application, middleware, chat routes, RAG routes, session management, LLM initialization, and static frontend serving.

Important responsibilities:

- Initialize the RAG engine during application startup.
- Load environment variables using `python-dotenv`.
- Configure Gemini or Groq if an API key is available.
- Auto-ingest local PDFs from `data/pdfs/` at startup.
- Handle chat requests through `POST /api/chat`.
- Store chat sessions in memory.
- Serve the frontend from `/frontend`.
- Provide RAG management endpoints such as ingest, retrieve, stats, and clear.

## 9.2 In-Memory Chat Store

The project uses an in-memory chat store. This means chat sessions are stored only while the backend process is running. If the server restarts, chat history is lost.

Each session contains:

- Session ID
- Chat title
- Creation time
- List of messages

This approach is simple and useful for development, but for production it should be replaced with a persistent database.

## 9.3 `utils/rag_engine.py`

This file connects all RAG components together. It manages:

- PDF ingestion
- Text ingestion
- Embedding generation
- Vector storage
- Semantic retrieval
- RAG statistics
- Clearing the vector database

It acts as the main orchestrator of the retrieval system.

## 9.4 `utils/pdf_processor.py`

This file extracts text from PDF files and converts it into markdown-style text. It adds page markers, cleans extra line breaks, and saves markdown output for easier debugging.

## 9.5 `utils/text_chunker.py`

This file splits long text into smaller chunks. It supports markdown-aware chunking, which means it can recognize headings and preserve section information.

Chunking is important because embedding models and vector databases work better with smaller, focused pieces of text instead of one very large document.

## 9.6 `utils/embeddings.py`

This file uses FastEmbed to generate vector embeddings. An embedding is a numerical representation of text. Similar meanings produce similar vectors, which allows semantic search.

The default embedding model is:

```text
BAAI/bge-small-en-v1.5
```

## 9.7 `utils/vector_db.py`

This file manages Chroma DB operations. It can:

- Create or load a Chroma collection
- Add documents and embeddings
- Search for similar chunks
- Delete documents
- Clear the collection
- Return collection statistics

## 9.8 `utils/tools.py`

This file stores prompt templates used by the backend. The prompts instruct the LLM to answer using only the retrieved PDF context and to avoid unsupported answers.

## 10. Frontend Components

The frontend is a React application built with Vite.

## 10.1 `frontend/src/App.jsx`

This is the main frontend component. It connects the sidebar, header, chat window, chat input, settings modal, and toast notifications.

It uses custom hooks for chat state and chat list management.

## 10.2 `frontend/src/hooks/useChat.js`

This hook manages the current chat session. It handles:

- Sending user messages
- Adding user messages immediately to the UI
- Receiving assistant responses
- Loading chat history
- Starting a new chat
- Tracking loading and error states
- Scrolling to the latest message

## 10.3 `frontend/src/hooks/useChat.js` Chat List Logic

The same file also includes `useChatList`, which manages the sidebar chat list. It fetches chat sessions, deletes chats, and stores sidebar state.

## 10.4 `frontend/src/services/chatService.js`

This file uses Axios to communicate with the backend API. It includes methods for:

- Sending a chat message
- Getting all chats
- Getting one chat session
- Deleting a chat
- Creating a new chat

The frontend expects the backend API at:

```text
http://127.0.0.1:8000/api
```

unless `VITE_API_BASE_URL` is configured.

## 10.5 Chat UI Components

The main chat UI components are:

- `ChatWindow.jsx`: displays all messages or the welcome screen.
- `MessageBubble.jsx`: displays individual user and assistant messages.
- `ChatInput.jsx`: handles user input and message submission.
- `WelcomeScreen.jsx`: displays suggested prompts.
- `Sidebar.jsx`: displays chat history and new chat controls.
- `Header.jsx`: displays settings and help buttons.

## 11. API Endpoints

The backend exposes several API endpoints.

## 11.1 Chat Endpoints

```text
POST /api/chat
```

Sends a user message and receives an assistant response.

```text
POST /api/new-chat
```

Creates a new chat session.

```text
GET /api/chats
```

Returns all in-memory chat sessions.

```text
GET /api/chats/{session_id}
```

Returns one chat session with its messages.

```text
DELETE /api/chats/{session_id}
```

Deletes a chat session.

## 11.2 RAG Endpoints

```text
POST /api/ingest/text
```

Ingests raw text into the RAG system.

```text
POST /api/ingest/pdf
```

Uploads and ingests a PDF file.

```text
POST /api/retrieve
```

Retrieves relevant document chunks for a query.

```text
GET /api/rag/stats
```

Returns statistics about the vector database, embedding model, and chunker configuration.

```text
POST /api/rag/clear
```

Clears all documents from the RAG system.

## 12. Startup Behavior

When the backend starts:

1. Environment variables are loaded.

2. The RAG engine is initialized.

3. Gemini is initialized if `GEMINI_API_KEY` is configured.

4. If Gemini is not configured, Groq is initialized if `GROQ_API_KEY` is configured.

5. Local PDFs inside `data/pdfs/` are automatically ingested.

6. The FastAPI app becomes available.

7. Swagger UI can be opened at:

```text
http://localhost:8000/docs
```

8. The frontend can be opened at:

```text
http://localhost:8000/frontend/
```

## 13. How to Run the Project

Backend:

```powershell
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& .\venv\Scripts\Activate.ps1)
python -m uvicorn main:app --reload --port 8000
```

Frontend development mode:

```powershell
cd frontend
npm run dev
```

Production-style frontend build:

```powershell
cd frontend
npm run build
```

After building the frontend, FastAPI serves it from:

```text
http://localhost:8000/frontend/
```

## 14. Environment Variables

The project can use the following environment variables:

```text
GEMINI_API_KEY
GEMINI_MODEL
GROQ_API_KEY
ALLOWED_ORIGINS
VITE_API_BASE_URL
```

`GEMINI_API_KEY` enables Gemini answer generation.

`GEMINI_MODEL` selects the Gemini model. If not set, the backend uses a default model.

`GROQ_API_KEY` enables Groq answer generation if Gemini is not configured.

`ALLOWED_ORIGINS` controls which frontend origins are allowed by CORS.

`VITE_API_BASE_URL` controls the backend API URL used by the React frontend.

## 15. Current Strengths

The project has a clear separation between backend, frontend, and RAG utilities.

The RAG system is modular, so each part can be improved independently.

The backend can still return useful answers even if no external LLM is configured.

The frontend provides a complete chat interface with chat history, new chat creation, message bubbles, loading states, and suggested prompts.

Chroma DB persistence allows document embeddings to remain available after restarting the application.

## 16. Current Limitations

Chat sessions are stored in memory. This means chat history is lost when the backend restarts.

The system depends on the quality of extracted PDF text. If a PDF is scanned or image-based, PyPDF2 may not extract useful text.

Repeated ingestion of the same PDF may create duplicate document ID issues unless ingestion IDs are handled carefully.

The frontend renders markdown responses, so HTML sanitization should be added before production deployment.

The project currently focuses on local documents and does not include user authentication.

The vector database stores retrieved chunks, but the system does not yet provide advanced document management such as deleting one uploaded PDF and all its chunks.

## 17. Future Improvements

Persistent chat history can be added using a database such as PostgreSQL, SQLite, or MongoDB.

PDF processing can be improved with OCR for scanned documents.

Document upload management can be expanded to list, delete, and re-index files.

The RAG system can include reranking to improve retrieval accuracy.

The frontend can show citations with page numbers and source document names.

Authentication can be added for admin-only document upload and RAG clearing.

Automated tests can be added for backend endpoints, RAG utilities, and frontend components.

Deployment configuration can be added using Docker.

## 18. Conclusion

BU Chatbot is a full-stack AI assistant that uses FastAPI, React, FastEmbed, and Chroma DB to answer questions from Bahria University PDF documents. The project demonstrates a practical RAG architecture where documents are converted into chunks, embedded into vectors, retrieved using semantic search, and used as context for AI-generated answers.

The system is useful as an academic assistant because it can answer university-related questions based on local source documents instead of relying only on general AI knowledge. With future improvements such as persistent chat storage, better PDF extraction, OCR support, and citation display, the project can become a stronger and more reliable university information assistant.
