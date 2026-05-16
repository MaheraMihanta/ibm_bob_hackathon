"""
Fuzzy RAG - Explicable Retrieval-Augmented Generation with Fuzzy Logic.

This package implements a RAG system that combines vector similarity with
fuzzy logic to provide explicable, context-aware document retrieval.
"""

__version__ = "0.1.0"
__author__ = "Fuzzy RAG Team"

from .config import config, FuzzyRAGConfig

__all__ = ["config", "FuzzyRAGConfig", "__version__"]

# Made with Bob
