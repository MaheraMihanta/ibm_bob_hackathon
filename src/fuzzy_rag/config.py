"""
Configuration module for Fuzzy RAG system.

This module centralizes all configuration parameters including:
- Vector store settings
- Embedding model configuration
- Fuzzy logic parameters
- LLM settings
- Retrieval parameters
"""

from typing import Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class FuzzyRAGConfig(BaseSettings):
    """Main configuration for Fuzzy RAG system."""
    
    # ========== Vector Store Settings ==========
    qdrant_mode: str = Field(default="embedded", description="Qdrant mode: 'client' or 'embedded'")
    qdrant_host: str = Field(default="localhost", description="Qdrant host (for client mode)")
    qdrant_port: int = Field(default=6333, description="Qdrant port (for client mode)")
    qdrant_path: str = Field(default="./qdrant_storage", description="Qdrant storage path (for embedded mode)")
    collection_name: str = Field(default="fuzzy_rag_docs", description="Qdrant collection name")
    vector_size: int = Field(default=384, description="Embedding vector dimension")
    
    # ========== Embedding Settings ==========
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Sentence transformer model for embeddings"
    )
    embedding_device: str = Field(default="cpu", description="Device for embeddings (cpu/cuda)")
    embedding_batch_size: int = Field(default=32, description="Batch size for embedding generation")
    
    # ========== Document Processing ==========
    chunk_size: int = Field(default=500, description="Chunk size in tokens")
    chunk_overlap: int = Field(default=100, description="Overlap between chunks in tokens")
    max_chunk_length: int = Field(default=1000, description="Maximum chunk length in tokens")
    
    # ========== Retrieval Settings ==========
    top_k_vector: int = Field(default=50, description="Number of candidates from vector search")
    top_k_final: int = Field(default=5, description="Number of final results after reranking")
    similarity_threshold: float = Field(default=0.3, description="Minimum similarity threshold")
    
    # ========== Fuzzy Logic Parameters ==========
    
    # Membership function thresholds
    fuzzy_low_threshold: float = Field(default=0.3, description="Threshold for 'low' membership")
    fuzzy_medium_threshold: float = Field(default=0.5, description="Threshold for 'medium' membership")
    fuzzy_high_threshold: float = Field(default=0.7, description="Threshold for 'high' membership")
    
    # Fuzzy attribute weights
    weight_similarity: float = Field(default=0.4, description="Weight for similarity score")
    weight_authority: float = Field(default=0.25, description="Weight for authority score")
    weight_freshness: float = Field(default=0.2, description="Weight for freshness score")
    weight_complexity: float = Field(default=0.15, description="Weight for complexity match")
    
    # Fuzzy rule weights (must sum to 1.0)
    rule_weight_high_sim_high_auth: float = Field(default=0.3, description="Rule: high sim AND high auth")
    rule_weight_high_sim_high_fresh: float = Field(default=0.25, description="Rule: high sim AND high fresh")
    rule_weight_med_sim_high_auth_fresh: float = Field(default=0.2, description="Rule: med sim AND high auth AND high fresh")
    rule_weight_simple_query_low_complex: float = Field(default=0.15, description="Rule: simple query AND low complexity")
    rule_weight_low_sim_cap: float = Field(default=0.1, description="Rule: low sim cap (unless very high auth+fresh)")
    
    # Authority scoring
    authority_official: float = Field(default=1.0, description="Authority score for official docs")
    authority_approved: float = Field(default=0.8, description="Authority score for approved docs")
    authority_draft: float = Field(default=0.3, description="Authority score for draft docs")
    authority_default: float = Field(default=0.5, description="Default authority score")
    
    # Freshness parameters
    freshness_decay_days: int = Field(default=365, description="Days for full freshness decay")
    freshness_recent_threshold: int = Field(default=90, description="Days to consider 'recent'")
    
    # Complexity parameters
    complexity_simple_sentence_length: float = Field(default=15.0, description="Avg sentence length for 'simple'")
    complexity_complex_sentence_length: float = Field(default=30.0, description="Avg sentence length for 'complex'")
    
    # ========== LLM Settings ==========
    llm_provider: Literal["mock", "vllm", "ollama", "openai"] = Field(
        default="mock",
        description="LLM provider (mock for testing, vllm for AMD GPU, ollama for local, openai for API)"
    )
    llm_model: str = Field(default="llama2:7b", description="LLM model name")
    llm_base_url: str = Field(default="http://localhost:11434", description="Ollama base URL")
    llm_temperature: float = Field(default=0.1, description="LLM temperature")
    llm_max_tokens: int = Field(default=512, description="Maximum tokens for LLM response")
    llm_timeout: int = Field(default=30, description="LLM request timeout in seconds")
    
    # ========== Generation Settings ==========
    max_context_docs: int = Field(default=3, description="Maximum documents to include in context")
    include_metadata_in_prompt: bool = Field(default=True, description="Include fuzzy scores in prompt")
    citation_required: bool = Field(default=True, description="Require citations in response")
    
    # ========== Logging and Monitoring ==========
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="logs/fuzzy_rag.log", description="Log file path")
    enable_metrics: bool = Field(default=True, description="Enable metrics collection")
    
    # ========== Environment Variables ==========
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def validate_rule_weights(self) -> None:
        """Validate that fuzzy rule weights sum to approximately 1.0."""
        total = (
            self.rule_weight_high_sim_high_auth +
            self.rule_weight_high_sim_high_fresh +
            self.rule_weight_med_sim_high_auth_fresh +
            self.rule_weight_simple_query_low_complex +
            self.rule_weight_low_sim_cap
        )
        if abs(total - 1.0) > 0.01:
            raise ValueError(
                f"Fuzzy rule weights must sum to 1.0, got {total:.3f}. "
                "Adjust weights in config or .env file."
            )
    
    def validate_attribute_weights(self) -> None:
        """Validate that fuzzy attribute weights sum to approximately 1.0."""
        total = (
            self.weight_similarity +
            self.weight_authority +
            self.weight_freshness +
            self.weight_complexity
        )
        if abs(total - 1.0) > 0.01:
            raise ValueError(
                f"Fuzzy attribute weights must sum to 1.0, got {total:.3f}. "
                "Adjust weights in config or .env file."
            )


# Global configuration instance
config = FuzzyRAGConfig()

# Validate weights on import
try:
    config.validate_rule_weights()
    config.validate_attribute_weights()
except ValueError as e:
    print(f"Warning: Configuration validation failed: {e}")
    print("Using default weights. Please check your .env file.")


# Named constants for fuzzy logic
class FuzzyTerms:
    """Linguistic terms for fuzzy logic."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class DocumentStatus:
    """Document status constants for authority scoring."""
    OFFICIAL = "official"
    APPROVED = "approved"
    DRAFT = "draft"
    UNKNOWN = "unknown"


class QueryPreference:
    """Query preference constants."""
    SIMPLE = "simple"
    COMPLEX = "complex"
    RECENT = "recent"
    AUTHORITATIVE = "authoritative"

# Made with Bob
