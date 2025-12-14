# CNRSGPT — RAG with MongoDB Atlas Vector Search & Groq

CNRSGPT is a **Retrieval-Augmented Generation (RAG)** demo application that allows users to query a small corpus of academic PDF documents using **semantic search** and **LLM-based answer generation**.

The system combines:
- **Dense embeddings** (BAAI bge-small)
- **MongoDB Atlas Vector Search**
- **Groq-hosted LLMs (LLaMA 3.x)**
- **Flask-based API + simple web UI**

This project is intended as a **technical demo / prototype**, showcasing a clean and minimal RAG pipeline.

---

## 🧠 Architecture Overview

```

PDFs → Chunking → Embeddings → MongoDB Atlas (Vector Search)
↓
User Question → Vector Retrieval → Context → Groq LLM → Answer

```

**Core components**
- Embeddings: `BAAI/bge-small-en-v1.5`
- Vector store: MongoDB Atlas Vector Search
- LLM: Groq (`llama-3.3-70b-versatile`)
- Backend: Python + Flask
- UI: HTML / JS (simple chat interface)

---

## 📁 Project Structure

```

.
├── ingest_index.py        # PDF ingestion + indexing
├── app_optimized.py       # Flask app (RAG API)
├── templates/
│   └── chatbot.html       # Web UI
├── static/
│   ├── script.js
│   └── style.css
├── data/
│   └── articles/          # Place your PDF files here
├── .env.sample            # Environment variables template
├── requirements.txt
└── README.md

````

---

## ⚙️ Prerequisites

- Python **3.10+**
- MongoDB Atlas cluster with **Vector Search enabled**
- Groq API key

---

## 🔐 Environment Variables

Create a `.env` file (see `.env.sample`):

```env
MONGODB_URI=mongodb+srv://<user>:<password>@cluster.mongodb.net
DB_NAME=cnrsgpt
COLLECTION_NAME=documents
VECTOR_INDEX_NAME=vector_index

EMB_MODEL=BAAI/bge-small-en-v1.5
EMB_DIM=384

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

TOP_K=8
ENABLE_REAL_RAG=true
````

---

## 📥 Step 1 — Ingest & Index PDFs

Place your PDF files in:

```
data/articles/
```

Then run:

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python ingest_index.py
```

This will:

* Load PDFs
* Split them into chunks
* Generate embeddings
* Store vectors in MongoDB Atlas

---

## 🚀 Step 2 — Run the Application

```bash
python app_optimized.py
```

Open your browser:

```
http://127.0.0.1:5000
```

You can now:

* Ask questions
* Retrieve relevant document chunks
* Generate grounded answers via Groq

## 🧪 RAG Modes

* `ENABLE_REAL_RAG=true`
  → Uses MongoDB vector retrieval

* `ENABLE_REAL_RAG=false`
  → LLM-only mode (no retrieval, for testing)

## 🎯 Purpose & Scope

This project is designed to demonstrate:

* A **clean RAG pipeline**
* Real vector search (not in-memory)
* Production-like architecture (env vars, modular code)
* Fast inference using Groq

It is **not** meant to be a full SaaS product.


## 👤 Author

**Fady Iben Habel**
Demo / experimental project