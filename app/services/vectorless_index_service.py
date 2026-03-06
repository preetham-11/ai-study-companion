import pickle
import os
from app.services.document_tree_builder import DocumentTreeBuilder

TREE_PATH = "data/document_tree.pkl"

class VectorlessIndexService:
    """
    Maintains a hierarchical index of documents for vectorless retrieval.
    The index stores parsed document trees alongside their metadata.
    """
    def __init__(self):
        self.tree_builder = DocumentTreeBuilder()
        self.documents = []

    def add_document(self, text, metadata):
        """
        Convert document text into a hierarchical tree and add it to the index.
        """
        tree = self.tree_builder.build_tree(text)
        self.documents.append({
            "tree": tree,
            "metadata": metadata
        })

    def save(self):
        with open(TREE_PATH, "wb") as f:
            pickle.dump(self.documents, f)

    def load(self):
        if os.path.exists(TREE_PATH):
            with open(TREE_PATH, "rb") as f:
                self.documents = pickle.load(f)