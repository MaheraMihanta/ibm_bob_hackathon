"""
Retrieval module for Fuzzy RAG.

This module implements:
- Hybrid retrieval (vector search + fuzzy reranking)
- Query preference extraction
- Result ranking and explanation
"""

from typing import List, Dict, Any, Optional, Tuple
import re
from dataclasses import dataclass, field
from loguru import logger

from .config import config, QueryPreference
from .vector_store import get_vector_store
from .fuzzy_scoring import compute_fuzzy_score, FuzzyRule


@dataclass
class RetrievalResult:
    """
    Represents a retrieval result with both vector and fuzzy scores.
    
    Attributes:
        id: Document ID
        text: Document text
        source: Source file
        chunk_id: Chunk identifier
        chunk_index: Chunk index in document
        vector_score: Vector similarity score
        vector_rank: Rank based on vector similarity
        fuzzy_score: Fuzzy relevance score
        fuzzy_rank: Rank based on fuzzy score
        freshness: Freshness attribute
        authority: Authority attribute
        complexity: Complexity attribute
        triggered_rules: List of triggered fuzzy rules
        metadata: Additional metadata
    """
    id: str
    text: str
    source: str
    chunk_id: str
    chunk_index: int
    vector_score: float
    vector_rank: int
    fuzzy_score: float
    fuzzy_rank: int
    freshness: float
    authority: float
    complexity: float
    triggered_rules: List[FuzzyRule] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "id": self.id,
            "text": self.text,
            "source": self.source,
            "chunk_id": self.chunk_id,
            "chunk_index": self.chunk_index,
            "vector_score": self.vector_score,
            "vector_rank": self.vector_rank,
            "fuzzy_score": self.fuzzy_score,
            "fuzzy_rank": self.fuzzy_rank,
            "freshness": self.freshness,
            "authority": self.authority,
            "complexity": self.complexity,
            "triggered_rules": [
                {
                    "name": r.name,
                    "activation": r.activation,
                    "explanation": r.explanation
                }
                for r in self.triggered_rules
            ],
            "metadata": self.metadata,
        }
    
    def get_rank_improvement(self) -> int:
        """
        Get rank improvement from fuzzy reranking.
        
        Returns:
            Positive if rank improved, negative if worsened, 0 if unchanged
        """
        return self.vector_rank - self.fuzzy_rank


class QueryAnalyzer:
    """Analyze query to extract fuzzy preferences."""
    
    # Keywords for detecting preferences
    SIMPLE_KEYWORDS = [
        "simple", "simply", "easy", "basic", "beginner", "explain",
        "vulgarise", "vulgariser", "débutant", "facile"
    ]
    
    COMPLEX_KEYWORDS = [
        "technical", "advanced", "detailed", "in-depth", "expert",
        "technique", "avancé", "détaillé", "approfondi"
    ]
    
    RECENT_KEYWORDS = [
        "recent", "latest", "new", "current", "updated", "up-to-date",
        "récent", "dernier", "nouveau", "actuel", "à jour"
    ]
    
    AUTHORITY_KEYWORDS = [
        "official", "approved", "certified", "authoritative", "reliable",
        "officiel", "approuvé", "certifié", "fiable"
    ]
    
    @staticmethod
    def extract_preferences(query: str) -> Dict[str, float]:
        """
        Extract fuzzy preferences from query text.
        
        Args:
            query: Query text
        
        Returns:
            Dictionary of preferences with scores [0, 1]
        """
        query_lower = query.lower()
        
        preferences = {
            "simple": 0.0,
            "complex": 0.0,
            "recent": 0.0,
            "authoritative": 0.0,
        }
        
        # Check for simplicity preference
        simple_count = sum(1 for kw in QueryAnalyzer.SIMPLE_KEYWORDS if kw in query_lower)
        if simple_count > 0:
            preferences["simple"] = min(1.0, simple_count * 0.5)
        
        # Check for complexity preference
        complex_count = sum(1 for kw in QueryAnalyzer.COMPLEX_KEYWORDS if kw in query_lower)
        if complex_count > 0:
            preferences["complex"] = min(1.0, complex_count * 0.5)
        
        # Check for recency preference
        recent_count = sum(1 for kw in QueryAnalyzer.RECENT_KEYWORDS if kw in query_lower)
        if recent_count > 0:
            preferences["recent"] = min(1.0, recent_count * 0.5)
        
        # Check for authority preference
        auth_count = sum(1 for kw in QueryAnalyzer.AUTHORITY_KEYWORDS if kw in query_lower)
        if auth_count > 0:
            preferences["authoritative"] = min(1.0, auth_count * 0.5)
        
        logger.debug(f"Extracted preferences: {preferences}")
        return preferences


class HybridRetriever:
    """
    Hybrid retriever combining vector search and fuzzy reranking.
    """
    
    def __init__(self):
        """Initialize hybrid retriever."""
        self.vector_store = get_vector_store()
        self.query_analyzer = QueryAnalyzer()
        logger.info("HybridRetriever initialized")
    
    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        use_fuzzy: bool = True
    ) -> List[RetrievalResult]:
        """
        Retrieve and rank documents.
        
        Args:
            query: Query text
            top_k: Number of final results (default from config)
            use_fuzzy: Whether to use fuzzy reranking
        
        Returns:
            List of RetrievalResult objects, ranked by fuzzy score if enabled
        """
        top_k = top_k or config.top_k_final
        
        logger.info(f"Retrieving documents for query: {query[:100]}...")
        logger.info(f"Fuzzy reranking: {'enabled' if use_fuzzy else 'disabled'}")
        
        # Step 1: Vector search
        vector_results = self.vector_store.search(
            query=query,
            top_k=config.top_k_vector,
            score_threshold=config.similarity_threshold
        )
        
        logger.info(f"Vector search returned {len(vector_results)} candidates")
        
        if not vector_results:
            logger.warning("No results found from vector search")
            return []
        
        # Step 2: Extract query preferences
        preferences = self.query_analyzer.extract_preferences(query)
        query_preference_simple = preferences.get("simple", 0.0)
        
        # Step 3: Apply fuzzy reranking if enabled
        results = []
        for i, doc in enumerate(vector_results):
            if use_fuzzy:
                # Compute fuzzy score
                fuzzy_score, triggered_rules = compute_fuzzy_score(
                    similarity=doc["score"],
                    authority=doc["authority"],
                    freshness=doc["freshness"],
                    complexity=doc["complexity"],
                    query_preference_simple=query_preference_simple
                )
            else:
                # Use vector score as fuzzy score
                fuzzy_score = doc["score"]
                triggered_rules = []
            
            result = RetrievalResult(
                id=doc["id"],
                text=doc["text"],
                source=doc["source"],
                chunk_id=doc["chunk_id"],
                chunk_index=doc["chunk_index"],
                vector_score=doc["score"],
                vector_rank=i + 1,  # Will be updated after sorting
                fuzzy_score=fuzzy_score,
                fuzzy_rank=0,  # Will be set after sorting
                freshness=doc["freshness"],
                authority=doc["authority"],
                complexity=doc["complexity"],
                triggered_rules=triggered_rules,
                metadata=doc["metadata"]
            )
            results.append(result)
        
        # Step 4: Sort by fuzzy score (or vector score if fuzzy disabled)
        if use_fuzzy:
            results.sort(key=lambda x: x.fuzzy_score, reverse=True)
        else:
            results.sort(key=lambda x: x.vector_score, reverse=True)
        
        # Step 5: Update fuzzy ranks
        for i, result in enumerate(results):
            result.fuzzy_rank = i + 1
        
        # Step 6: Return top-k results
        final_results = results[:top_k]
        
        logger.info(f"Returning {len(final_results)} final results")
        
        # Log ranking changes if fuzzy enabled
        if use_fuzzy:
            improvements = [r for r in final_results if r.get_rank_improvement() > 0]
            if improvements:
                logger.info(f"{len(improvements)} documents improved rank with fuzzy reranking")
        
        return final_results
    
    def retrieve_with_comparison(
        self,
        query: str,
        top_k: Optional[int] = None
    ) -> Tuple[List[RetrievalResult], List[RetrievalResult]]:
        """
        Retrieve documents with both baseline and fuzzy ranking for comparison.
        
        Args:
            query: Query text
            top_k: Number of results
        
        Returns:
            Tuple of (baseline_results, fuzzy_results)
        """
        logger.info("Retrieving with comparison (baseline vs fuzzy)")
        
        # Get baseline results (vector only)
        baseline_results = self.retrieve(query, top_k=top_k, use_fuzzy=False)
        
        # Get fuzzy results
        fuzzy_results = self.retrieve(query, top_k=top_k, use_fuzzy=True)
        
        return baseline_results, fuzzy_results


# Global retriever instance
_retriever: Optional[HybridRetriever] = None


def get_retriever() -> HybridRetriever:
    """
    Get or create global retriever instance.
    
    Returns:
        HybridRetriever instance
    """
    global _retriever
    
    if _retriever is None:
        _retriever = HybridRetriever()
    
    return _retriever


def retrieve_documents(
    query: str,
    top_k: Optional[int] = None,
    use_fuzzy: bool = True
) -> List[RetrievalResult]:
    """
    Convenience function to retrieve documents.
    
    Args:
        query: Query text
        top_k: Number of results
        use_fuzzy: Use fuzzy reranking
    
    Returns:
        List of RetrievalResult objects
    """
    retriever = get_retriever()
    return retriever.retrieve(query, top_k=top_k, use_fuzzy=use_fuzzy)


def retrieve_with_comparison(
    query: str,
    top_k: Optional[int] = None
) -> Tuple[List[RetrievalResult], List[RetrievalResult]]:
    """
    Convenience function to retrieve with comparison.
    
    Args:
        query: Query text
        top_k: Number of results
    
    Returns:
        Tuple of (baseline_results, fuzzy_results)
    """
    retriever = get_retriever()
    return retriever.retrieve_with_comparison(query, top_k=top_k)

# Made with Bob
