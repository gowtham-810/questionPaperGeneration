"""
Retriever Module
Retrieves relevant syllabus context based on user queries using the RAG pipeline.
"""

from typing import List, Dict
from langchain.schema import Document
from .vector_store import VectorStore
from .loader import SyllabusLoader
from .splitter import SyllabusSplitter


class SyllabusRetriever:
    """
    RAG Retriever that orchestrates the full pipeline:
    Load → Split → Embed → Store → Retrieve
    """

    def __init__(self):
        self.loader = SyllabusLoader()
        self.splitter = SyllabusSplitter(chunk_size=1000, chunk_overlap=200)
        self.vector_store = VectorStore()

    def ingest_pdf(self, file_path: str) -> Dict:
        """
        Full ingestion pipeline for a PDF file.
        Loads, splits, embeds, and stores the document.
        """
        # Step 1: Load PDF
        documents = self.loader.load_pdf(file_path)

        # Step 2: Split into chunks
        chunks = self.splitter.split_documents(documents)

        # Step 3: Add to vector store (embedding happens automatically)
        self.vector_store.add_documents(chunks)

        return {
            "status": "success",
            "file": file_path,
            "pages_loaded": len(documents),
            "chunks_created": len(chunks),
            "total_in_store": self.vector_store.get_document_count(),
        }

    def ingest_uploaded_file(self, file_content: bytes, filename: str) -> Dict:
        """Ingest an uploaded PDF file."""
        # Save file
        file_path = self.loader.save_uploaded_pdf(file_content, filename)

        # Run ingestion pipeline
        return self.ingest_pdf(file_path)

    def retrieve(self, query: str, k: int = 5) -> List[Document]:
        """
        Retrieve relevant syllabus chunks for a given query.

        Args:
            query: The search query (e.g., topic, unit name)
            k: Number of relevant chunks to retrieve

        Returns:
            List of relevant Document objects with content and metadata
        """
        return self.vector_store.similarity_search(query, k=k)

    def retrieve_with_scores(self, query: str, k: int = 5) -> List[Dict]:
        """Retrieve relevant chunks with similarity scores."""
        results = self.vector_store.similarity_search_with_score(query, k=k)
        return [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": float(score),
            }
            for doc, score in results
        ]

    def get_context_string(self, query: str, k: int = 5) -> str:
        """
        Get formatted context string from retrieved documents.
        This is what gets passed to the LLM.
        """
        docs = self.retrieve(query, k=k)
        if not docs:
            return "No relevant syllabus content found. Please upload a syllabus PDF first."

        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source_file", "Unknown")
            page = doc.metadata.get("page_number", "?")
            context_parts.append(
                f"--- Context {i} (Source: {source}, Page: {page}) ---\n{doc.page_content}"
            )

        return "\n\n".join(context_parts)

    def clear_all(self) -> Dict:
        """Clear all stored documents."""
        self.vector_store.clear_store()
        return {"status": "success", "message": "All documents cleared"}

    def get_stats(self) -> Dict:
        """Get retriever statistics."""
        return {
            "total_documents": self.vector_store.get_document_count(),
        }
