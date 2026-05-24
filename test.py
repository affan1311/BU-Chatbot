import os
import asyncio
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from utils.rag_engine import RAGEngine
from utils.tools import build_pdf_answer_prompt

try:
    from langchain_groq import ChatGroq
    from langchain_core.output_parsers import StrOutputParser
except Exception:
    ChatGroq = None
    StrOutputParser = None


def print_stats(rag: RAGEngine):
    stats = rag.get_stats()
    print("\n--- RAG Stats ---")
    print(json.dumps(stats, indent=2, default=str))


async def ask_with_llm(rag: RAGEngine, query: str, chat_llm):
    retrieved = rag.retrieve(query, n_results=5)
    print(f"\nRetrieved {len(retrieved)} results")
    for i, r in enumerate(retrieved, 1):
        print(f"\n-- Result {i} (score={r['similarity_score']:.4f}) from {r['metadata'].get('source')}")
        print(r['content'][:800])

    context = "\n\n".join(f"[Source {i+1}] {d['content']}" for i, d in enumerate(retrieved))

    if chat_llm is None:
        print("\nGroq LLM not available. Showing extractive snippets only.")
        return

    prompt = build_pdf_answer_prompt()
    chain = prompt | chat_llm | StrOutputParser()
    print('\nInvoking LLM (this may take a moment)...')
    answer = await chain.ainvoke({
        "chat_history": [],
        "context": context,
        "input": query,
    })
    print('\n--- LLM Answer ---\n')
    print(answer)


async def main():
    print("Initializing RAG Engine (this will load embeddings; may take a moment)...")
    rag = RAGEngine(collection_name='bahria_university_docs', persist_directory='./chroma_data')
    print_stats(rag)

    groq_key = os.getenv('GROQ_API_KEY')
    chat_llm = None
    if groq_key and ChatGroq is not None:
        print('\nInitializing Groq LLM from GROQ_API_KEY...')
        chat_llm = ChatGroq(temperature=0, model_name='llama-3.1-8b-instant', api_key=groq_key)
        print('Groq LLM initialized')
    elif groq_key:
        print('\nGROQ_API_KEY set but ChatGroq import failed; ensure langchain_groq is installed')

    while True:
        try:
            q = input('\nEnter a question (or blank to exit): ').strip()
        except (EOFError, KeyboardInterrupt):
            print('\nExiting...')
            return
        if not q:
            print('Exiting...')
            return

        await ask_with_llm(rag, q, chat_llm)


if __name__ == '__main__':
    asyncio.run(main())
