# Solo Agentic RAG Prototype

This is a local-first Streamlit prototype for the KBAI project brief. It implements nine separate agents, local PDF/TXT indexing, semantic/keyword/hybrid retrieval, bounded orchestration, citations, activity logs, and three evaluation modes.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Put your Groq key in .env
streamlit run app.py
```

The first indexing run downloads the configured Sentence Transformers embedding model. The application can still be imported and tested with the deterministic test embedder when the model is unavailable.

## Commands

```powershell
pytest -q
streamlit run app.py
```

The default seed documents are in `data/docs`. Uploaded files are stored in `data/uploads`; the generated index is stored in `data/index`.

The implementation intentionally does not use LangChain, LangGraph, CrewAI, AutoGen, or LlamaIndex.
