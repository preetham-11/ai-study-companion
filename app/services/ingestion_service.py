import os

from app.services.embedding_service import EmbeddingService
from app.services.vectorless_index_service import VectorlessIndexService
from app.services.chunking_service import chunk_text
from app.db.vector_store import VectorStore
from app.utils.pdf_loader import extract_text_from_pdf

class IngestionService:
    """
    Handles ingestion of documents into both vector and vectorless indexes.
    """
    def __init__(self, vector_store: VectorStore, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.vectorless_index = VectorlessIndexService()

    def ingest_pdf(self, pdf_path: str):
        """
        Ingest a single PDF into both the vector index and vectorless tree index.
        """
        if not os.path.exists(pdf_path):
            print(f"File not found: {pdf_path}")
            return

        print(f"Ingesting single PDF: {pdf_path}")
        text = extract_text_from_pdf(pdf_path)
        
        if not text.strip():
            print(f"Skipping empty or unreadable PDF: {pdf_path}")
            return

        metadata = {
            "source_file": os.path.basename(pdf_path)
        }
        self.vectorless_index.add_document(text, metadata)
        chunks = chunk_text(text)

        if not chunks:
            print(f"No chunks generated for: {pdf_path}")
            return

        embeddings = self.embedding_service.embed_batch(chunks)
        metadata_list = [
            {
                "source_file": os.path.basename(pdf_path)
            }
            for _ in chunks
        ]

        self.vector_store.add_embeddings(
            embeddings,
            chunks,
            metadata_list,
            save=True
        )

    def _extract_metadata_from_filename(self, filename: str):
        name = filename.replace(".pdf", "").lower()

        # Class mapping
        class_map = {
            "a": 1,
            "b": 2,
            "c": 3,
            "d": 4,
            "e": 5,
            "f": 6,
            "g": 7,
            "h": 8,
            "i": 9,
            "j": 10,
        }

        subject_map = {
            "sc": "science",
            "ess": "social_science",
            "cu": "civics",
            "gp": "geography",
            "pr": "political_science",
            "hml": "hindi",
            "esa": "evs",
            "hve": "evs",
            "mh": "maths",
            "mr": "english",
        }

        class_letter = name[0]
        class_number = class_map.get(class_letter, None)

        subject_code = name[1:4]
        subject = subject_map.get(subject_code, "unknown")

        return {
            "class": class_number,
            "subject": subject,
            "source_file": filename
        }

    def ingest_folder(self, folder_path: str):
        """
        Ingest all PDFs from a directory into both retrieval indexes.
        Processes documents sequentially and persists indexes at the end.
        """
        if not os.path.exists(folder_path):
            print(f"Folder not found: {folder_path}")
            return

        print(f"Starting folder ingestion: {folder_path}")

        total_files = 0
        total_chunks = 0

        for file in os.listdir(folder_path):
            if not file.lower().endswith(".pdf"):
                continue

            pdf_path = os.path.join(folder_path, file)
            print(f"Ingesting {pdf_path}")

            text = extract_text_from_pdf(pdf_path)
            if not text.strip():
                print(f"Skipping empty or unreadable PDF: {file}")
                continue

            chunks = chunk_text(text)
            if not chunks:
                print(f"No chunks generated for: {file}")
                continue

            embeddings = self.embedding_service.embed_batch(chunks)
            file_metadata = self._extract_metadata_from_filename(file)
            self.vectorless_index.add_document(text, file_metadata)

            metadata_list = [
                file_metadata
                for _ in chunks
            ]

            # Add embeddings to vector index without saving each iteration
            self.vector_store.add_embeddings(
                embeddings,
                chunks,
                metadata_list,
                save=False
            )

            total_files += 1
            total_chunks += len(chunks)

        # Save only once after all PDFs processed
        self.vector_store.save_index()
        self.vectorless_index.save()

        print("=================================")
        print(f"Folder ingestion completed.")
        print(f"Total PDFs ingested: {total_files}")
        print(f"Total chunks stored: {len(self.vector_store.documents)}")
        print("=================================")

    # def ingest_text(self, text: str, source_name: str = "manual_text"):
    #     if not text.strip():
    #         return

    #     chunks = chunk_text(text)
    #     if not chunks:
    #         return

    #     embeddings = self.embedding_service.embed_batch(chunks)
    #     metadata_list = [
    #         {
    #             "source_file": source_name
    #         }
    #         for _ in chunks
    #     ]

    #     self.vector_store.add_embeddings(
    #         embeddings,
    #         chunks,
    #         metadata_list,
    #         save=True
    #     )