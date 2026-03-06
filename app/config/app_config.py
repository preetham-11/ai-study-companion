"""
Central configuration file for paths and system settings.
All hardcoded values should be placed here.
"""

# -----------------------------
# Data Paths
# -----------------------------

DATA_DIR = "data"

TEXTBOOK_FOLDER = f"{DATA_DIR}/textbooks"

FAISS_INDEX_PATH = f"{DATA_DIR}/faiss_index.bin"

CHUNKS_PATH = f"{DATA_DIR}/chunks.pkl"

DOCUMENT_TREE_PATH = f"{DATA_DIR}/document_tree.pkl"


# -----------------------------
# Model Settings
# -----------------------------

OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "qwen2.5:3b"


# -----------------------------
# Retrieval Settings
# -----------------------------

TOP_K = 2
VECTOR_THRESHOLD = 1.5