# backend/main.py

# backend/main.py (top of file)
from dotenv import load_dotenv
load_dotenv()   # this loads variables from .env


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from rag_engine import build_knowledge_base, get_answer
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # make tighter in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BuildRequest(BaseModel):
    url: str

class QueryRequest(BaseModel):
    query: str

@app.get("/")
def health():
    return {"status": "ok", "message": "AI site assistant backend is up."}

@app.post("/build")
def build(req: BuildRequest):
    try:
        count = build_knowledge_base(req.url)
        return {"status": "ok", "chunks": count}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/query")
def query(req: QueryRequest):
    return get_answer(req.query)
