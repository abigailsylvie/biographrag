"""
FastAPI backend for BioGraphRAG chat UI.
Run: uvicorn app.backend:app --reload --port 8000
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    question: str

@app.get("/")
def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "index.html"))

@app.post("/ask")
def ask(query: Query):
    try:
        from retrieve import answer
        result = answer(query.question)
        return {
            "answer": result["answer"],
            "sources": result.get("sources", []),
            "graph_paths": result.get("graph_paths", []),
            "entities": result.get("entities", []),
        }
    except Exception as e:
        return {"answer": f"Error: {e}", "sources": [], "graph_paths": [], "entities": []}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/test")
def test():
    """Quick test — bypasses retrieve.py, just pings Ollama directly."""
    import requests as r
    try:
        resp = r.post("http://localhost:11434/api/generate", json={
            "model": "llama3.1", "prompt": "Say OK", "stream": False
        }, timeout=60)
        data = resp.json()
        return {"ollama": data.get("response", data)}
    except Exception as e:
        return {"error": str(e)}