
def chunk_text(text, chunk_size=300, overlap=50):
    """
    Split text into overlapping chunks to preserve context for vector retrieval.
    Overlap prevents information loss when sentences span chunk boundaries.
    """ 

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        # Move the window forward while maintaining overlap with the previous chunk
        start += chunk_size - overlap

    return chunks