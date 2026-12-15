# PayAssist AI

## Layout
```
PayAssist-AI/
  .env                  <- copy from .env.example and fill in
  data/faqs.json        <- 21 FAQs (included)
  backend/
    requirements.txt
    app/
      __init__.py  main.py  auth.py  auth_store.py  ticket_store.py  llm_provider.py
      graph/  (__init__.py state.py supervisor.py build_graph.py kb_agent.py ticket_agent.py escalation_agent.py chitchat_agent.py)
      rag/    (__init__.py build_index.py retriever.py)
  frontend/index.html
```
Put your uploaded files in `backend/app/` as shown (rename the `__init___*.py` files to `__init__.py`).

## Run
```bash
# 1. Backend
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.rag.build_index      # indexes data/faqs.json into ChromaDB (once, and after FAQ edits)
python -m app.main                 # API on http://127.0.0.1:8000

# 2. Frontend (new terminal)
cd frontend
python -m http.server 5173         # open http://localhost:5173
```
The backend CORS list allows only `localhost:5173` and `127.0.0.1:5173`, so keep that port.