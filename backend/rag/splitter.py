"""
Text Splitter Module
Splits loaded documents into smaller, overlapping chunks for embedding.
"""

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from typing import List


class SyllabusSplitter:
    """Splits syllabus documents into semantic chunks for RAG retrieval."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
            is_separator_regex=False,
        )

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into smaller chunks while preserving metadata.
        Uses recursive character splitting with smart separators.
        """
        chunks = self.text_splitter.split_documents(documents)

        # Add chunk-level metadata
        for i, chunk in enumerate(chunks):
            chunk.metadata["chunk_id"] = i
            chunk.metadata["chunk_total"] = len(chunks)

        print(f"[SPLIT] Split {len(documents)} documents into {len(chunks)} chunks")
        return chunks

    def split_text(self, text: str) -> List[str]:
        """Split raw text into chunks (without Document wrapper)."""
        return self.text_splitter.split_text(text)
