# BU Chatbot

BU Chatbot is a FastAPI-based Bahria University assistant that uses Chroma DB for vector search, markdown-aware chunking, and a React frontend served from the backend build.

## Stack

- FastAPI backend
- Chroma DB vector store
- FastEmbed embeddings
- Groq for answer generation when configured
- React + Vite frontend

## Run

```powershell
# backend
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& .\venv\Scripts\Activate.ps1)
python -m uvicorn main:app --reload --port 8000

# frontend dev mode
cd frontend
npm run dev
```

## API

- Swagger UI: http://localhost:8000/docs
- Frontend: http://localhost:8000/frontend/
- Chat: `POST /api/chat`
- Ingest PDF: `POST /api/ingest/pdf`
- Retrieve context: `POST /api/retrieve`

## Notes

- Chat sessions are stored in memory.
- PDF/text chunks are stored in Chroma DB.
- The legacy MongoDB files were removed.
