import faiss
import numpy as np
import os
import pickle

class VectorStore:
    """
    Manages the FAISS vector index and associated document metadata.
    Handles embedding storage, similarity search, and index persistence.
    """
    def __init__(self, dimension=384, index_path="data/faiss_index.bin", chunks_path="data/chunks.pkl"):
        self.dimension = dimension
        self.index_path = index_path
        self.chunks_path = chunks_path
        self.documents = []

        if os.path.exists(self.index_path) and os.path.exists(self.chunks_path):
            print("[VectorStore] Existing FAISS index detected. Loading vector index...")
            self.load_index()
            print(f"[VectorStore] Vector index loaded successfully ({len(self.documents)} chunks available).")
        else:
            print("[VectorStore] No existing index found. Initializing a new FAISS index.")
            self.index = faiss.IndexFlatL2(dimension)

    def add_embeddings(self, embeddings: np.ndarray, texts: list, metadata_list: list, save=True):
        """
        Add embeddings and corresponding text chunks to the FAISS index and metadata store.
        """
        self.index.add(embeddings)
        for text, metadata in zip(texts, metadata_list):
            self.documents.append({
                "text": text,
                "metadata": metadata
            })

        if save:
            self.save_index()

    def search(self, query_embedding: np.ndarray, top_k=2, threshold=1.5):
        """
        Perform similarity search on the FAISS index and return relevant documents.
        Results are filtered using a distance threshold to avoid weak matches.
        """
        distances, indices = self.index.search(
            np.array([query_embedding]), top_k
        )
        results = []

        for distance, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents) and distance < threshold:
                results.append(self.documents[idx])

        return results

    def save_index(self):
        """
        Persist the FAISS index and associated document metadata to disk.
        """
        faiss.write_index(self.index, self.index_path)
        with open(self.chunks_path, "wb") as f:
           pickle.dump(self.documents, f)
        print("[VectorStore] Vector index saved successfully.")

    def load_index(self):
        """
        Load the FAISS index and stored document chunks from disk.
        """
        self.index = faiss.read_index(self.index_path)
        with open(self.chunks_path, "rb") as f:
            self.documents = pickle.load(f)