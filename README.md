# CNRSGPT — bge-small + MongoDB Atlas VS + Groq

## Ingestion + Indexation (1 fichier)
```bash
python -m venv .venv && source ./.venv/bin/activate
pip install -r requirements.txt
# Configurer .env (voir .env.sample)
python ingest_index.py
```

## Serving (Flask + RAG retrieval + Groq generation)
```bash
export ENABLE_REAL_RAG=true
python app.py
# http://127.0.0.1:5000
```

## Dossiers
```
data/articles/  # place tes 4 PDF ici
```
