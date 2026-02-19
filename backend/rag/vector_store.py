"""
Vector Store Module
Manages ChromaDB vector database for storing and querying syllabus embeddings.
"""

import os
import chromadb
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from typing import List, Optional
from .embeddings import EmbeddingEngine


class VectorStore:
    """ChromaDB-based vector store for syllabus document retrieval."""

    COLLECTION_NAME = "syllabus_collection"

    def __init__(self, persist_dir: str = None):
        if persist_dir is None:
            self.persist_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "data",
                "chroma_db"
            )
        else:
            self.persist_dir = persist_dir

        os.makedirs(self.persist_dir, exist_ok=True)

        self.embedding_engine = EmbeddingEngine()
        self.vectorstore: Optional[Chroma] = None

        # Try to load existing store
        self._load_existing_store()

    def _load_existing_store(self):
        """Load existing ChromaDB vector store if available."""
        try:
            self.vectorstore = Chroma(
                collection_name=self.COLLECTION_NAME,
                embedding_function=self.embedding_engine.get_embeddings(),
                persist_directory=self.persist_dir,
            )
            count = self.vectorstore._collection.count()
            if count > 0:
                print(f"[VDB] Loaded existing vector store with {count} documents")
            else:
                print("[VDB] Vector store initialized (empty)")
        except Exception as e:
            print(f"[WARN] Could not load vector store: {e}")
            self.vectorstore = None

    def add_documents(self, documents: List[Document]) -> None:
        """
        Add document chunks to the vector store.
        Creates a new store if none exists.
        """
        if not documents:
            print("[WARN] No documents to add")
            return

        if self.vectorstore is None:
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embedding_engine.get_embeddings(),
                collection_name=self.COLLECTION_NAME,
                persist_directory=self.persist_dir,
            )
        else:
            self.vectorstore.add_documents(documents)

        self.vectorstore.persist()
        count = self.vectorstore._collection.count()
        print(f"[OK] Vector store updated. Total documents: {count}")

    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        """Perform similarity search on the vector store."""
        if self.vectorstore is None:
            print("[WARN] Vector store is empty. Please upload a syllabus first.")
            return []

        results = self.vectorstore.similarity_search(query, k=k)
        return results

    def similarity_search_with_score(self, query: str, k: int = 5):
        """Perform similarity search with relevance scores."""
        if self.vectorstore is None:
            return []

        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return results

    def clear_store(self):
        """Clear all documents from the vector store."""
        try:
            client = chromadb.PersistentClient(path=self.persist_dir)
            client.delete_collection(self.COLLECTION_NAME)
            self.vectorstore = None
            self._load_existing_store()
            print("[OK] Vector store cleared")
        except Exception as e:
            print(f"[ERR] Error clearing vector store: {e}")

    def get_document_count(self) -> int:
        """Return the number of documents in the store."""
        if self.vectorstore is None:
            return 0
        try:
            return self.vectorstore._collection.count()
        except Exception:
            return 0

    def get_retriever(self, k: int = 5):
        """Return a LangChain retriever interface."""
        if self.vectorstore is None:
            return None
        return self.vectorstore.as_retriever(search_kwargs={"k": k})
