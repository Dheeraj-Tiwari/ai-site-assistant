# backend/rag_engine.py
import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List
from web_scraper import scrape_url_text
import requests

# ==========================
# Configuration and Paths
# ==========================
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)
SENTENCES_FILE = os.path.join(DATA_DIR, "website_texts.json")
FAISS_INDEX_FILE = os.path.join(DATA_DIR, "faiss_index.bin")

# ==========================
# Embedding Model
# ==========================
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
embedder = SentenceTransformer(EMBED_MODEL_NAME)
EMBED_DIM = embedder.get_sentence_embedding_dimension()  # usually 384

# ==========================
# Helper to Create FAISS Index
# ==========================
def create_index():
    return faiss.IndexFlatIP(EMBED_DIM)  # inner product after normalization


# ==========================
# Safe Load of Existing Data
# ==========================
sentences = []

if os.path.exists(SENTENCES_FILE):
    try:
        with open(SENTENCES_FILE, "r", encoding="utf-8") as f:
            sentences = json.load(f)
    except Exception:
        sentences = []

if os.path.exists(FAISS_INDEX_FILE) and os.path.getsize(FAISS_INDEX_FILE) > 0:
    try:
        index = faiss.read_index(FAISS_INDEX_FILE)
    except Exception:
        print("[WARN] FAISS index corrupted — rebuilding from scratch next time.")
        index = None
else:
    index = None


# ==========================
# Chunking Function
# ==========================
def chunks_from_text(text: str, max_chunk_words=80) -> List[str]:
    """Split text into manageable chunks."""
    raw_chunks = text.replace("\n", " ").split(". ")
    chunks = []
    for r in raw_chunks:
        words = r.split()
        if not words:
            continue
        # split long sentence into smaller chunks
        if len(words) > max_chunk_words:
            for i in range(0, len(words), max_chunk_words):
                chunks.append(" ".join(words[i:i + max_chunk_words]))
        else:
            chunks.append(r.strip())
    return [c for c in chunks if len(c.split()) > 3]  # remove tiny fragments


# ==========================
# Build Knowledge Base
# ==========================
def build_knowledge_base(url: str):
    """Scrape website, embed content, and save FAISS + JSON."""
    global index, sentences
    text = scrape_url_text(url, max_pages=10)
    if not text:
        raise ValueError("No text was scraped from the URL.")

    chunks = chunks_from_text(text)
    if not chunks:
        raise ValueError("No useful chunks built from scraped text.")

    # create embeddings
    embs = embedder.encode(chunks, convert_to_numpy=True, show_progress_bar=True)
    faiss.normalize_L2(embs)

    # rebuild new index
    index = create_index()
    index.add(np.array(embs, dtype=np.float32))

    # save files
    faiss.write_index(index, FAISS_INDEX_FILE)
    with open(SENTENCES_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    sentences = chunks
    return len(chunks)


# ==========================
# Retrieve Relevant Chunks
# ==========================
def retrieve(query: str, k=4):
    """Return top-k chunks from FAISS index."""
    if index is None or not sentences:
        return []
    q_emb = embedder.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(q_emb)
    D, I = index.search(np.array(q_emb, dtype=np.float32), k)
    results = []
    for idx in I[0]:
        if 0 <= idx < len(sentences):
            results.append(sentences[idx])
    return results


# ==========================
# Web Search (Fallback)
# ==========================
def duckduckgo_search_snippet(query: str, max_chars=800):
    try:
        url = "https://duckduckgo.com/html/"
        res = requests.post(url, data={"q": query}, timeout=10, headers={"User-Agent": "ai-site-assistant/1.0"})
        html = res.text
        text = " ".join(html.split())
        return text[:max_chars]
    except Exception:
        return ""


# ==========================
# LLM Call (OpenRouter or HF)
# ==========================
def call_llm(prompt: str) -> str:
    or_key = os.getenv("OPENROUTER_API_KEY")
    hf_key = os.getenv("HUGGINGFACE_API_TOKEN")

    if or_key:
        try:
            headers = {"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"}
            payload = {
                "model": "mistralai/mistral-7b-instruct",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 512
            }
            resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=20)
            j = resp.json()
            return j["choices"][0]["message"]["content"]
        except Exception as e:
            return f"LLM Error (OpenRouter): {e}"

    if hf_key:
        try:
            headers = {"Authorization": f"Bearer {hf_key}"}
            model = os.getenv("HUGGINGFACE_MODEL", "gpt2")
            resp = requests.post(f"https://api-inference.huggingface.co/models/{model}", headers=headers, json={"inputs": prompt}, timeout=30)
            j = resp.json()
            if isinstance(j, list) and j and "generated_text" in j[0]:
                return j[0]["generated_text"]
            if isinstance(j, dict) and "generated_text" in j:
                return j["generated_text"]
            return str(j)[:1000]
        except Exception as e:
            return f"LLM Error (HuggingFace): {e}"

    return "No LLM API key configured (set OPENROUTER_API_KEY or HUGGINGFACE_API_TOKEN)."


# ==========================
# Main Answer Function
# ==========================
def get_answer(question: str):
    context_chunks = retrieve(question, k=4)
    combined_context = "\n\n".join(context_chunks)
    if not combined_context or len(combined_context.split()) < 40:
        combined_context = duckduckgo_search_snippet(question)

    prompt = (
        "You are an assistant that must answer questions using only the given context. "
        "If the answer is not present in the context, say you couldn't find it in the site and provide a helpful suggestion. "
        f"\n\nContext:\n{combined_context}\n\nQuestion: {question}\nAnswer concisely:"
    )
    response = call_llm(prompt)
    return {"answer": response, "context_used": combined_context[:1000]}
