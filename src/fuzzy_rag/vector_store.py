"""
Vector store module for Fuzzy RAG using Qdrant.

This module handles:
- Connection to Qdrant vector database
- Collection creation and management
- Document indexing with embeddings and metadata
- Vector search with metadata filtering
"""

from typing import List, Dict, Any, Optional
import uuid
from dataclasses import asdict

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    SearchParams,
)
from loguru import logger

from .config import config
from .ingestion import DocumentChunk
from .embeddings import get_embedding_generator


class VectorStore:
    """
    Vector store interface using Qdrant.
    
    Attributes:
        client: Qdrant client instance
        collection_name: Name of the collection
        vector_size: Dimension of embedding vectors
    """
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        collection_name: Optional[str] = None,
        mode: Optional[str] = None,
        path: Optional[str] = None
    ):
        """
        Initialize vector store connection.
        
        Args:
            host: Qdrant host (default from config, for client mode)
            port: Qdrant port (default from config, for client mode)
            collection_name: Collection name (default from config)
            mode: Connection mode: 'client' or 'embedded' (default from config)
            path: Storage path for embedded mode (default from config)
        """
        self.mode = mode or config.qdrant_mode
        self.collection_name = collection_name or config.collection_name
        
        if self.mode == "embedded":
            # Use embedded Qdrant (no separate server needed)
            self.path = path or config.qdrant_path
            logger.info(f"Using Qdrant in embedded mode at {self.path}")
            
            try:
                self.client = QdrantClient(path=self.path)
                logger.info("Successfully initialized embedded Qdrant")
            except Exception as e:
                logger.error(f"Failed to initialize embedded Qdrant: {e}")
                raise
        else:
            # Use client mode (connect to Qdrant server)
            self.host = host or config.qdrant_host
            self.port = port or config.qdrant_port
            logger.info(f"Connecting to Qdrant server at {self.host}:{self.port}")
            
            try:
                self.client = QdrantClient(host=self.host, port=self.port)
                logger.info("Successfully connected to Qdrant server")
            except Exception as e:
                logger.error(f"Failed to connect to Qdrant server: {e}")
                raise
        
        # Get vector size from embedding generator
        embedding_gen = get_embedding_generator()
        self.vector_size = embedding_gen.get_vector_size()
        
        logger.info(f"Vector size: {self.vector_size}")
    
    def create_collection(self, recreate: bool = False) -> None:
        """
        Create collection in Qdrant.
        
        Args:
            recreate: If True, delete existing collection and create new one
        """
        try:
            # Check if collection exists
            collections = self.client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)
            
            if exists:
                if recreate:
                    logger.warning(f"Deleting existing collection: {self.collection_name}")
                    self.client.delete_collection(self.collection_name)
                else:
                    logger.info(f"Collection {self.collection_name} already exists")
                    return
            
            # Create collection
            logger.info(f"Creating collection: {self.collection_name}")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE
                )
            )
            logger.info(f"Collection {self.collection_name} created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise
    
    def index_chunks(
        self,
        chunks: List[DocumentChunk],
        show_progress: bool = True
    ) -> None:
        """
        Index document chunks with embeddings and metadata.
        
        Args:
            chunks: List of DocumentChunk objects
            show_progress: Show progress bar for embedding generation
        """
        if not chunks:
            logger.warning("No chunks to index")
            return
        
        logger.info(f"Indexing {len(chunks)} chunks")
        
        # Generate embeddings for all chunks
        texts = [chunk.text for chunk in chunks]
        embedding_gen = get_embedding_generator()
        embeddings = embedding_gen.encode_documents(texts, show_progress=show_progress)
        
        # Create points for Qdrant
        points = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding.tolist(),
                payload={
                    "text": chunk.text,
                    "chunk_id": chunk.chunk_id,
                    "source": chunk.source,
                    "chunk_index": chunk.chunk_index,
                    "freshness": chunk.freshness,
                    "authority": chunk.authority,
                    "complexity": chunk.complexity,
                    "metadata": chunk.metadata,
                }
            )
            points.append(point)
        
        # Upload to Qdrant in batches
        batch_size = 100
        for i in range(0, len(points), batch_size):
            batch = points[i:i + batch_size]
            try:
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=batch
                )
                logger.debug(f"Uploaded batch {i // batch_size + 1}/{(len(points) - 1) // batch_size + 1}")
            except Exception as e:
                logger.error(f"Failed to upload batch: {e}")
                raise
        
        logger.info(f"Successfully indexed {len(chunks)} chunks")
    
    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        score_threshold: Optional[float] = None,
        filter_conditions: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query: Query text
            top_k: Number of results to return (default from config)
            score_threshold: Minimum similarity score (default from config)
            filter_conditions: Optional metadata filters
        
        Returns:
            List of search results with scores and metadata
        """
        top_k = top_k or config.top_k_vector
        score_threshold = score_threshold or config.similarity_threshold
        
        logger.debug(f"Searching for: {query[:100]}...")
        
        # Generate query embedding
        embedding_gen = get_embedding_generator()
        query_embedding = embedding_gen.encode_query(query)
        
        # Build filter if provided
        query_filter = None
        if filter_conditions:
            # Simple filter implementation (can be extended)
            conditions = []
            for key, value in filter_conditions.items():
                conditions.append(
                    FieldCondition(
                        key=key,
                        match=MatchValue(value=value)
                    )
                )
            if conditions:
                query_filter = Filter(must=conditions)
        
        # Search in Qdrant
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding.tolist(),
                limit=top_k,
                score_threshold=score_threshold,
                query_filter=query_filter,
                with_payload=True
            )
            
            logger.debug(f"Found {len(results)} results")
            
            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    "id": result.id,
                    "score": result.score,
                    "text": result.payload.get("text", ""),
                    "chunk_id": result.payload.get("chunk_id", ""),
                    "source": result.payload.get("source", ""),
                    "chunk_index": result.payload.get("chunk_index", 0),
                    "freshness": result.payload.get("freshness", 0.5),
                    "authority": result.payload.get("authority", 0.5),
                    "complexity": result.payload.get("complexity", 0.5),
                    "metadata": result.payload.get("metadata", {}),
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.
        
        Returns:
            Collection information dictionary
        """
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": self.collection_name,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status,
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {e}")
            return {}
    
    def delete_collection(self) -> None:
        """Delete the collection."""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to delete collection: {e}")
            raise
    
    def clear_collection(self) -> None:
        """Clear all points from the collection."""
        try:
            # Delete and recreate collection
            self.delete_collection()
            self.create_collection()
            logger.info(f"Cleared collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")
            raise


# Global vector store instance
_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """
    Get or create global vector store instance.
    
    Returns:
        VectorStore instance
    """
    global _vector_store
    
    if _vector_store is None:
        _vector_store = VectorStore()
        # Ensure collection exists
        _vector_store.create_collection(recreate=False)
    
    return _vector_store


def index_documents(chunks: List[DocumentChunk], show_progress: bool = True) -> None:
    """
    Convenience function to index documents.
    
    Args:
        chunks: List of DocumentChunk objects
        show_progress: Show progress bar
    """
    store = get_vector_store()
    store.index_chunks(chunks, show_progress=show_progress)


def search_documents(
    query: str,
    top_k: Optional[int] = None,
    score_threshold: Optional[float] = None
) -> List[Dict[str, Any]]:
    """
    Convenience function to search documents.
    
    Args:
        query: Query text
        top_k: Number of results
        score_threshold: Minimum score
    
    Returns:
        List of search results
    """
    store = get_vector_store()
    return store.search(query, top_k=top_k, score_threshold=score_threshold)

# Made with Bob
