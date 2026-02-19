"""
Embeddings Module
Generates vector embeddings for text chunks using HuggingFace sentence-transformers.
"""

from langchain_community.embeddings import HuggingFaceEmbeddings


class EmbeddingEngine:
    """Manages text embedding generation using sentence-transformers."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding engine.

        Args:
            model_name: HuggingFace model name for embeddings.
                        Default: 'all-MiniLM-L6-v2' (fast, good quality)
                        Alternative: 'all-mpnet-base-v2' (higher quality, slower)
        """
        self.model_name = model_name
        self.embeddings = HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        print(f"[EMB] Embedding model loaded: {model_name}")

    def get_embeddings(self):
        """Return the embedding function for use with vector stores."""
        return self.embeddings

    def embed_query(self, text: str):
        """Generate embedding for a single query text."""
        return self.embeddings.embed_query(text)

    def embed_documents(self, texts: list):
        """Generate embeddings for a list of document texts."""
        return self.embeddings.embed_documents(texts)
