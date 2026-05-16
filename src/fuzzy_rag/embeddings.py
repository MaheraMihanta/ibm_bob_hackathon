"""
Embedding generation module for Fuzzy RAG.

This module handles text embedding using sentence-transformers models.
Supports batch processing and caching for efficiency.
"""

from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from loguru import logger

from .config import config


class EmbeddingGenerator:
    """
    Generate embeddings for text using sentence-transformers.
    
    Attributes:
        model: SentenceTransformer model instance
        device: Device to run model on (cpu/cuda)
        batch_size: Batch size for encoding
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        device: Optional[str] = None,
        batch_size: Optional[int] = None
    ):
        """
        Initialize embedding generator.
        
        Args:
            model_name: Name of sentence-transformer model (default from config)
            device: Device to use (default from config)
            batch_size: Batch size for encoding (default from config)
        """
        self.model_name = model_name or config.embedding_model
        self.device = device or config.embedding_device
        self.batch_size = batch_size or config.embedding_batch_size
        
        logger.info(f"Loading embedding model: {self.model_name}")
        logger.info(f"Using device: {self.device}")
        
        try:
            self.model = SentenceTransformer(self.model_name, device=self.device)
            self.vector_size = self.model.get_sentence_embedding_dimension()
            logger.info(f"Model loaded successfully. Vector size: {self.vector_size}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    def encode(
        self,
        texts: List[str],
        show_progress: bool = False,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Encode texts into embeddings.
        
        Args:
            texts: List of texts to encode
            show_progress: Show progress bar
            normalize: Normalize embeddings to unit length
        
        Returns:
            Array of embeddings with shape (len(texts), vector_size)
        """
        if not texts:
            logger.warning("Empty text list provided for encoding")
            return np.array([])
        
        logger.debug(f"Encoding {len(texts)} texts")
        
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=self.batch_size,
                show_progress_bar=show_progress,
                normalize_embeddings=normalize,
                convert_to_numpy=True
            )
            
            logger.debug(f"Generated embeddings with shape: {embeddings.shape}")
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to encode texts: {e}")
            raise
    
    def encode_single(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Encode a single text into embedding.
        
        Args:
            text: Text to encode
            normalize: Normalize embedding to unit length
        
        Returns:
            Embedding vector
        """
        return self.encode([text], normalize=normalize)[0]
    
    def encode_query(self, query: str) -> np.ndarray:
        """
        Encode a query text (convenience method).
        
        Args:
            query: Query text
        
        Returns:
            Query embedding vector
        """
        logger.debug(f"Encoding query: {query[:100]}...")
        return self.encode_single(query, normalize=True)
    
    def encode_documents(
        self,
        documents: List[str],
        show_progress: bool = True
    ) -> np.ndarray:
        """
        Encode multiple documents (convenience method).
        
        Args:
            documents: List of document texts
            show_progress: Show progress bar
        
        Returns:
            Array of document embeddings
        """
        logger.info(f"Encoding {len(documents)} documents")
        return self.encode(documents, show_progress=show_progress, normalize=True)
    
    def compute_similarity(
        self,
        query_embedding: np.ndarray,
        doc_embeddings: np.ndarray
    ) -> np.ndarray:
        """
        Compute cosine similarity between query and documents.
        
        Args:
            query_embedding: Query embedding vector (1D)
            doc_embeddings: Document embeddings (2D array)
        
        Returns:
            Array of similarity scores in [0, 1]
        """
        # Ensure query is 2D for matrix multiplication
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        # Compute cosine similarity (dot product for normalized vectors)
        similarities = np.dot(doc_embeddings, query_embedding.T).flatten()
        
        # Clip to [0, 1] range (should already be in [-1, 1] for normalized vectors)
        similarities = np.clip(similarities, 0.0, 1.0)
        
        return similarities
    
    def get_vector_size(self) -> int:
        """
        Get the dimension of embedding vectors.
        
        Returns:
            Vector dimension
        """
        return self.vector_size


# Global embedding generator instance (lazy initialization)
_embedding_generator: Optional[EmbeddingGenerator] = None


def get_embedding_generator() -> EmbeddingGenerator:
    """
    Get or create global embedding generator instance.
    
    Returns:
        EmbeddingGenerator instance
    """
    global _embedding_generator
    
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator()
    
    return _embedding_generator


def encode_text(text: str) -> np.ndarray:
    """
    Convenience function to encode a single text.
    
    Args:
        text: Text to encode
    
    Returns:
        Embedding vector
    """
    generator = get_embedding_generator()
    return generator.encode_single(text)


def encode_texts(texts: List[str], show_progress: bool = False) -> np.ndarray:
    """
    Convenience function to encode multiple texts.
    
    Args:
        texts: List of texts to encode
        show_progress: Show progress bar
    
    Returns:
        Array of embeddings
    """
    generator = get_embedding_generator()
    return generator.encode(texts, show_progress=show_progress)

# Made with Bob
