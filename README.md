📌 Notebook LLM Lite

A Multi-Document Research AI (RAG System) built with Vue 3, FastAPI, PostgreSQL (pgvector), and Groq LLM API.

It allows users to upload multiple PDFs and ask questions across all documents using semantic search + Retrieval-Augmented Generation.

🚀 Features
📄 Multi-Document Intelligence
Upload multiple PDF documents
Store and manage documents in PostgreSQL
Persistent document indexing
🧠 RAG (Retrieval-Augmented Generation)
Semantic search using pgvector
Embedding-based document retrieval
Context-aware LLM responses (Groq LLM)
💬 AI Chat Assistant
Ask questions across all uploaded documents
Returns grounded answers with citations
Shows relevant source chunks + similarity score
⚡ Fast & Lightweight
FastAPI backend
Optimized chunking strategy
Lightweight embeddings (384-dim)
🎨 Vue 3 Frontend
Reactive chat interface
Document sidebar
Source viewer panel
Clean dark UI (TailwindCSS)
🧱 Tech Stack
Frontend
Vue 3 (Composition API)
TailwindCSS
Axios
Backend
FastAPI
PostgreSQL + pgvector
Groq API (LLM)
RapidOCR + Docling (PDF parsing)
Sentence-based chunking
📁 Project Structure
notebook-llm-lite/
│
├── backend/
│   ├── app/
│   │   ├── database.py          # DB connection (PostgreSQL + pgvector)
│   │   ├── main.py             # FastAPI entrypoint
│   │   ├── models.py           # DB models (documents, chunks)
│   │
│   │   ├── routers/
│   │   │   ├── upload.py       # PDF upload + ingestion pipeline
│   │   │   ├── chat.py         # RAG chat endpoint
│   │   │   ├── documents.py    # (future: document listing)
│   │
│   │   ├── services/
│   │   │   ├── parser.py       # PDF → text extraction (Docling)
│   │   │   ├── chunking.py     # Sentence-based chunking
│   │   │   ├── embeddings.py   # Vector embeddings generation
│   │   │   ├── vector_search.py# pgvector similarity search
│   │   │   ├── llm.py          # Groq LLM wrapper
│   │
│   │   ├── schemas/
│   │   │   ├── chat_schema.py  # Request/response models
│   │
│   └── uploads/                # Stored PDF files
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.vue      # Upload + document list
│   │   │   ├── Chat.vue         # Chat interface
│   │   │   ├── Sources.vue      # Retrieved chunks display
│   │
│   │   ├── api/
│   │   │   ├── client.js        # Axios base config
│   │   │   ├── upload.js        # Upload API
│   │   │   ├── chat.js         # Chat API
│   │
│   │   ├── App.vue
│   │   ├── main.js
│
│   ├── vite.config.js
│   └── index.html
│
└── README.md
⚙️ How It Works (Pipeline)
1️⃣ Upload PDF
File uploaded via FastAPI /upload
Stored locally + processed
2️⃣ Text Extraction
Docling extracts structured text from PDF
3️⃣ Chunking
Sentence-based chunking (with overlap)
Removes noise & improves retrieval quality
4️⃣ Embedding Generation
Each chunk converted into vector embedding (384-dim)
5️⃣ Storage
Stored in PostgreSQL using pgvector
6️⃣ Query Flow
User asks question
Query embedding generated
pgvector similarity search runs
Top chunks retrieved
Context sent to Groq LLM
Final grounded answer returned
🔌 API Endpoints
📤 Upload Document
POST /upload

Response:

{
  "message": "Upload successful",
  "document_id": 1,
  "filename": "file.pdf",
  "chunks_stored": 42
}
💬 Chat (RAG Query)
POST /chat

Request:

{
  "question": "What is SLA tracking?"
}

Response:

{
  "answer": "SLA tracking refers to...",
  "sources": ["file.pdf"],
  "matches": [
    {
      "id": 1,
      "filename": "file.pdf",
      "content": "...",
      "distance": 0.23
    }
  ]
}
🧠 Key Design Choices
🔹 pgvector instead of FAISS
Persistent storage
Scalable multi-document search
Works directly with PostgreSQL
🔹 Sentence-based chunking
Better context preservation
Reduces broken semantic fragments
🔹 Groq LLM
Ultra-fast inference
Low latency responses
⚠️ Important Notes
.env must include:
GROQ_API_KEY=your_key
DATABASE_URL=your_postgres_url
Uploads are stored in:
/backend/uploads
Vector DB is required:
CREATE EXTENSION vector;
🧪 Current Status

✔ Multi-document upload
✔ PDF parsing (Docling)
✔ Semantic search (pgvector)
✔ RAG-based chat system
✔ Vue 3 frontend
✔ Source citations

🔥 Future Improvements
Document delete API
Real-time streaming responses
Multi-user support
Authentication system
Hybrid search (BM25 + vector)
UI document preview
📌 Summary

This project is a lightweight RAG-based “Second Brain” system that allows users to:

Upload PDFs
Store them in a vector database
Ask natural language questions
Get grounded AI answers with citations
