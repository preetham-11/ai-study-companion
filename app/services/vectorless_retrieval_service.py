import pickle
import os

TREE_PATH = "data/document_tree.pkl"

class VectorlessRetrievalService:
    """
    Performs retrieval over the hierarchical document index using keyword scoring.
    Traverses document trees and ranks nodes based on query term matches.
    """
    def __init__(self):
        if not os.path.exists(TREE_PATH):
            print("Vectorless index not found.")
            self.documents = []
            return

        with open(TREE_PATH, "rb") as f:
            self.documents = pickle.load(f)
        print(f"Loaded {len(self.documents)} vectorless documents")

    def _search_node(self, node, query, results):
        """
        Recursively search a node and its children for query matches.
        Matching nodes are scored based on keyword overlap.
        """
        query_words = query.lower().split()
        content = node.content.lower()

        # score based keyword match
        score = sum(word in content for word in query_words)

        if score > 0:
            results.append({
                "text": node.content,
                "type": node.node_type,
                "score": score
            })

        for child in node.children:
            self._search_node(child, query, results)

    def search(self, query, top_k=3):
        """
        Search all indexed documents and return the top-k highest scoring matches.
        """
        results = []
        for doc in self.documents:
            tree = doc["tree"]
            self._search_node(tree, query, results)

        results = sorted(results, key=lambda x: x["score"], reverse=True)
        return results[:top_k]