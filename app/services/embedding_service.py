from sentence_transformers import SentenceTransformer
import numpy as np
import logging

# Suppress verbose transformer logs
logging.getLogger("transformers").setLevel(logging.ERROR)

class EmbeddingService:
    """
    Handles text embedding generation using a pre-trained SentenceTransformer model.
    """
    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def embed_text(self, text: str):
        embedding = self.model.encode(text)
        return np.array(embedding, dtype="float32")

    def embed_batch(self, texts: list):
        embeddings = self.model.encode(texts)
        return np.array(embeddings, dtype="float32")