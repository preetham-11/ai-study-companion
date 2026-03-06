"""
Chat API router for the AI Study Companion backend.

This module initializes the retrieval pipeline, ensures the vector index is available,
warms up the embedding model and LLM, and exposes the chat endpoint used for RAG inference.
"""
import os
import time
import json
import requests
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.db.vector_store import VectorStore
from app.services.embedding_service import EmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.vectorless_retrieval_service import VectorlessRetrievalService

router = APIRouter()

OLLAMA_URL = "http://localhost:11434/api/generate"

# Initialize components
vector_store = VectorStore()
embedding_service = EmbeddingService()
ingestion_service = IngestionService(vector_store, embedding_service)

folder_path = "data/textbooks"

# Run Ingestion First
if not vector_store.documents and os.path.exists(folder_path):
    print("[Startup] Vector index is empty. Initiating document ingestion...")
    ingestion_service.ingest_folder(folder_path)
    print("[Startup] Document ingestion completed successfully.")
else:
    print("[Startup] Existing vector index detected. Skipping ingestion step.")

# Load Vectorless retrieval
vectorless_retriever = VectorlessRetrievalService()

# Warmup models
print("[Startup] Warming up embedding model...")
embedding_service.embed_text("warmup")
print("[Startup] Embedding model ready.")
print("[Startup] Warming up LLM...")
try:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": "qwen2.5:3b",
            "prompt": "Hello",
            "stream": False
        }
    )
    if response.status_code == 200:
        print("[Startup] LLM is responsive. Model warmed up and ready.")
    else:
        print("[Startup] LLM responded with unexpected status code.")
except:
    print("[Startup] LLM not reachable. Ensure Ollama is running.")

class ChatRequest(BaseModel):
    question: str

@router.post("/chat")
def chat_with_rag(request: ChatRequest):
    """
    Process a user query using retrieval-augmented generation (RAG).
    Retrieves relevant context and generates a response using the LLM.
    """
    start = time.time()
    query_embedding = embedding_service.embed_text(request.question)
    print(f"[Performance] Embedding time: {time.time() - start:.4f}s")

    # Retreval
    mode = "vector"
    if mode == "vector":
        relevant_docs = vector_store.search(query_embedding)
    else:
        relevant_docs = vectorless_retriever.search(request.question)

    if not relevant_docs:
        return {"response": "OUT OF CONTEXT"}

    context = "\n\n".join([doc["text"][:600] for doc in relevant_docs])

    # RAG Prompt
    prompt = f"""
    You are a concise academic assistant.

    You MUST base your answer strictly on the provided context.
    The context is the primary source of truth.

    Rules:
    - Do NOT use outside knowledge.
    - Do NOT guess.
    - Do NOT expand beyond the context.
    - Keep the answer short and clear.
    - If the answer is not fully supported by the context, respond with:
    OUT OF CONTEXT

    Context:
    {context}

    Question:
    {request.question}

    Final Answer:
    """

    def generate():
        # Stream responses from the LLM
        start_llm = time.time()

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "qwen2.5:3b",
                "prompt": prompt,
                "stream": True,
                "options": {
                    "num_predict": 120,
                    "temperature": 0.2
                }
            },
            stream=True
        )

        for line in response.iter_lines():
            if line:
                data = json.loads(line.decode("utf-8"))
                if "response" in data:
                    yield data["response"]

        print(f"[Performance] LLM inference time: {time.time() - start_llm:.4f}s")

    return StreamingResponse(generate(), media_type="text/plain")