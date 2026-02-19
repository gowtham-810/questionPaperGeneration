"""
PDF Document Loader Module
Loads and extracts text from syllabus PDF documents.
"""

import os
from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document
from typing import List


class SyllabusLoader:
    """Loads syllabus PDF documents for RAG processing."""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            self.data_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "data"
            )
        else:
            self.data_dir = data_dir

        os.makedirs(self.data_dir, exist_ok=True)

    def load_pdf(self, file_path: str) -> List[Document]:
        """
        Load a single PDF file and return list of Document objects.
        Each page becomes a separate Document with metadata.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        loader = PyPDFLoader(file_path)
        documents = loader.load()

        # Enrich metadata
        for i, doc in enumerate(documents):
            doc.metadata["source_file"] = os.path.basename(file_path)
            doc.metadata["page_number"] = i + 1
            doc.metadata["total_pages"] = len(documents)

        return documents

    def load_all_pdfs(self) -> List[Document]:
        """Load all PDF files from the data directory."""
        all_documents = []

        for filename in os.listdir(self.data_dir):
            if filename.lower().endswith(".pdf"):
                file_path = os.path.join(self.data_dir, filename)
                try:
                    docs = self.load_pdf(file_path)
                    all_documents.extend(docs)
                    print(f"[OK] Loaded: {filename} ({len(docs)} pages)")
                except Exception as e:
                    print(f"[ERR] Error loading {filename}: {e}")

        print(f"\n[INFO] Total documents loaded: {len(all_documents)}")
        return all_documents

    def save_uploaded_pdf(self, file_content: bytes, filename: str) -> str:
        """Save an uploaded PDF file to the data directory."""
        file_path = os.path.join(self.data_dir, filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        print(f"[SAVE] Saved uploaded file: {filename}")
        return file_path
