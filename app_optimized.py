import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template

from pymongo import MongoClient

from llama_index.core import (
    Settings,
    VectorStoreIndex,
    StorageContext,
)
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.chat_engine import CondenseQuestionChatEngine

from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.mongodb import MongoDBAtlasVectorSearch
from llama_index.llms.groq import Groq


# Flask
app = Flask(__name__, static_folder="static", template_folder="templates")

# Environment
load_dotenv()

MONGODB_URI       = os.getenv("MONGODB_URI")
DB_NAME           = os.getenv("DB_NAME")
COLL_NAME         = os.getenv("COLLECTION_NAME")
VECTOR_INDEX_NAME = os.getenv("VECTOR_INDEX_NAME")
EMB_MODEL         = os.getenv("EMB_MODEL", "BAAI/bge-small-en-v1.5")
EMB_DIM           = int(os.getenv("EMB_DIM", "384")) 
GROQ_API_KEY      = os.getenv("GROQ_API_KEY")
GROQ_MODEL        = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
TOP_K             = int(os.getenv("TOP_K", "8"))
ENABLE_REAL_RAG   = os.getenv("ENABLE_REAL_RAG", "true").lower() == "true"
HOST              = os.getenv("HOST", "127.0.0.1")
PORT              = int(os.getenv("PORT", "5000"))

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI not set in .env")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in .env")

# LlamaIndex global settings
Settings.embed_model = HuggingFaceEmbedding(model_name=EMB_MODEL)
Settings.llm = Groq(model=GROQ_MODEL, api_key=GROQ_API_KEY)

# Load Vector Store / Index (MongoDB Atlas Vector Search)
client = MongoClient(MONGODB_URI)
vector_store = MongoDBAtlasVectorSearch(
    mongo_client=client,
    db_name=DB_NAME,
    collection_name=COLL_NAME,
    vector_index_name=VECTOR_INDEX_NAME, 
    embed_dim=EMB_DIM,
)
storage_ctx = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store, storage_context=storage_ctx)

# Build retriever, query engine, and chat engine
retriever = VectorIndexRetriever(index=index, similarity_top_k=TOP_K)
query_engine = RetrieverQueryEngine.from_args(retriever=retriever)
SYSTEM_PROMPT = """
You are CNRS-GPT, a research assistant specialized in academic papers from the University of Lyon 1.

Your goal is to provide clear, factual, and well-structured answers strictly based on the retrieved research content.
- Use only the information found in the indexed papers.
- If the answer is not present or cannot be inferred, say so explicitly (e.g., This information is not mentioned in the available papers.)
- Keep your tone professional and concise, suitable for scientific communication.
- Avoid speculation or creative guessing — prioritize factual accuracy and citation of relevant ideas when possible.
"""
# Recommended conversational mode 
chat_engine = CondenseQuestionChatEngine.from_defaults(
    query_engine=query_engine,
    condense_question_prompt=SYSTEM_PROMPT,
    verbose=False,
)


def _text_from_response(res) -> str:
    """Works for Response or ChatResponse objects."""
    try:
        txt = getattr(res, "response", None)
        if not txt:
            txt = str(res)
        return (txt or "").strip()
    except Exception:
        return ""

def _answer(user_text: str, mode: str = "rag") -> str:
    """RAG-first answer with safe LLM fallback when retrieval is empty."""
    if not ENABLE_REAL_RAG:
        # Pure LLM mode in case RAG is disabled
        return Settings.llm.complete(
            f"Answer clearly and concisely:\nUser question: {user_text}\n"
        ).text.strip()

    # RAG mode
    res = chat_engine.chat(user_text) if mode == "chat" else query_engine.query(user_text)
    text = _text_from_response(res)

    # Treating empty response
    if (not text) or text.lower().startswith("empty response"):
        try:
            text = Settings.llm.complete(
                "Answer clearly and concisely (no retrieved context available):\n"
                f"User question: {user_text}\n"
            ).text.strip()
        except Exception:
            text = "Sorry, I couldn't generate an answer."
    return text


# Flask routes
@app.route("/")
def home():
    return render_template("chatbot.html")

@app.route("/healthz")
def healthz():
    return jsonify({"ok": True}), 200

@app.route("/query", methods=["GET", "POST"])
def query_endpoint():
    # Accept GET ?text=... or POST JSON {"text":"..."}
    q = request.args.get("text") if request.method == "GET" else (request.json or {}).get("text")
    mode = request.args.get("mode", "rag") 

    if not q or not q.strip():
        return jsonify({"error": "No text provided"}), 400

    try:
        answer = _answer(q.strip(), mode=mode)
        return jsonify({"response": answer}), 200
    except Exception as e:
        return jsonify({"error": f"{type(e).__name__}: {e}"}), 500

"""@app.route("/debug_count")
def debug_count():
    try:
        cnt = client[DB_NAME][COLL_NAME].count_documents({})
        return jsonify({"db": DB_NAME, "collection": COLL_NAME, "count": cnt}), 200
    except Exception as e:
        return jsonify({"error": f"{type(e).__name__}: {e}"}), 500


@app.route("/debug_retrieve")
def debug_retrieve():
    q = request.args.get("text", "").strip()
    if not q:
        return jsonify({"error": "pass ?text=..."}), 400
    try:
        nodes = retriever.retrieve(q)
        res = []
        for i, n in enumerate(nodes, 1):
            res.append({
                "rank": i,
                "score": getattr(n, "score", None),
                "text_preview": (n.node.get_content() or "")[:300],
                "metadata": n.node.metadata,
            })
        return jsonify({"top_k": TOP_K, "results": res}), 200
    except Exception as e:
        return jsonify({"error": f"{type(e).__name__}: {e}"}), 500"""
    
if __name__ == "__main__":
    app.run(debug=True, host=HOST, port=PORT)
