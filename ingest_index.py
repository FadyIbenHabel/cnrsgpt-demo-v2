import os
import re
from dotenv import load_dotenv

from llama_index.core import VectorStoreIndex, Document, Settings, StorageContext
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core import SimpleDirectoryReader

from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.mongodb import MongoDBAtlasVectorSearch
from pymongo import MongoClient

load_dotenv()
PDF_DIR      = os.getenv("PDF_DIR", "data")
MONGODB_URI  = os.getenv("MONGODB_URI")
DB_NAME      = os.getenv("DB_NAME", "cnrsgpt")
COLL_NAME    = os.getenv("COLLECTION_NAME", "papers")
EMB_MODEL    = os.getenv("EMB_MODEL", "BAAI/bge-small-en-v1.5") 

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI not set")

docs = SimpleDirectoryReader(PDF_DIR, recursive=True).load_data()

REF_RE = re.compile(r"\\n(?:references|bibliography|références)\\b.*", re.IGNORECASE | re.DOTALL)
URL_RE = re.compile(r"https?://\\S+|www\\.\\S+", re.IGNORECASE)
CITE_RE = re.compile(r"\[(?:\d+|[A-Za-z]{2,}\s?\d{2,4})\]")

def clean_text(t: str) -> str:
    t = REF_RE.sub("\\n", t)
    t = URL_RE.sub("", t)
    t = CITE_RE.sub("", t)
    t = re.sub(r"[ \\t]+\\n", "\\n", t)
    t = re.sub(r"\\n{3,}", "\\n\\n", t)
    return t.strip()

cleaned = []
for d in docs:
    txt = clean_text(d.text or "")
    if txt:
        cleaned.append(Document(text=txt))

Settings.embed_model = HuggingFaceEmbedding(model_name=EMB_MODEL)  
Settings.node_parser = SentenceSplitter(chunk_size=900, chunk_overlap=120)

client = MongoClient(MONGODB_URI)
vector_store = MongoDBAtlasVectorSearch(
    mongo_client=client,
    db_name=DB_NAME,
    collection_name=COLL_NAME,
    index_name="vector_index",
    embed_dim=384,  
)

storage_ctx = StorageContext.from_defaults(vector_store=vector_store)

index = VectorStoreIndex.from_documents(cleaned, storage_context=storage_ctx, show_progress=True)

print("Done!")
