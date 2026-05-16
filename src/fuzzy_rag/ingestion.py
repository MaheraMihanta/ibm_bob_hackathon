"""
Document ingestion and processing module for Fuzzy RAG.

This module handles:
- Loading documents from various formats (TXT, MD, PDF, DOCX)
- Chunking documents with overlap
- Extracting fuzzy attributes (freshness, authority, complexity)
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timedelta
import re
from dataclasses import dataclass, field

from pypdf import PdfReader
from docx import Document as DocxDocument
from loguru import logger

from .config import config, DocumentStatus


@dataclass
class DocumentChunk:
    """
    Represents a chunk of a document with metadata and fuzzy attributes.
    
    Attributes:
        text: Chunk text content
        chunk_id: Unique identifier for the chunk
        source: Source file path
        chunk_index: Index of chunk in document
        metadata: Additional metadata
        freshness: Freshness score [0, 1]
        authority: Authority score [0, 1]
        complexity: Complexity score [0, 1]
    """
    text: str
    chunk_id: str
    source: str
    chunk_index: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    freshness: float = 0.5
    authority: float = 0.5
    complexity: float = 0.5
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary for storage."""
        return {
            "text": self.text,
            "chunk_id": self.chunk_id,
            "source": self.source,
            "chunk_index": self.chunk_index,
            "metadata": self.metadata,
            "freshness": self.freshness,
            "authority": self.authority,
            "complexity": self.complexity,
        }


class DocumentProcessor:
    """Process documents and extract fuzzy attributes."""
    
    def __init__(self):
        """Initialize document processor."""
        self.chunk_size = config.chunk_size
        self.chunk_overlap = config.chunk_overlap
        logger.info(f"DocumentProcessor initialized (chunk_size={self.chunk_size}, overlap={self.chunk_overlap})")
    
    def load_document(self, file_path: str) -> str:
        """
        Load document content from file.
        
        Args:
            file_path: Path to document file
        
        Returns:
            Document text content
        
        Raises:
            ValueError: If file format is not supported
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        suffix = path.suffix.lower()
        
        try:
            if suffix == ".txt" or suffix == ".md":
                return self._load_text_file(path)
            elif suffix == ".pdf":
                return self._load_pdf(path)
            elif suffix == ".docx":
                return self._load_docx(path)
            else:
                raise ValueError(f"Unsupported file format: {suffix}")
        except Exception as e:
            logger.error(f"Failed to load document {file_path}: {e}")
            raise
    
    def _load_text_file(self, path: Path) -> str:
        """Load text or markdown file."""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    
    def _load_pdf(self, path: Path) -> str:
        """Load PDF file."""
        reader = PdfReader(str(path))
        text_parts = []
        for page in reader.pages:
            text_parts.append(page.extract_text())
        return "\n\n".join(text_parts)
    
    def _load_docx(self, path: Path) -> str:
        """Load DOCX file."""
        doc = DocxDocument(str(path))
        text_parts = [paragraph.text for paragraph in doc.paragraphs]
        return "\n\n".join(text_parts)
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
        
        Returns:
            List of text chunks
        """
        # Simple word-based chunking (can be improved with token-based chunking)
        words = text.split()
        chunks = []
        
        i = 0
        while i < len(words):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = " ".join(chunk_words)
            chunks.append(chunk_text)
            
            # Move forward by (chunk_size - overlap)
            i += self.chunk_size - self.chunk_overlap
            
            if i >= len(words):
                break
        
        logger.debug(f"Split text into {len(chunks)} chunks")
        return chunks
    
    def extract_freshness(
        self,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Extract freshness score based on file modification date or metadata.
        
        Args:
            file_path: Path to file
            metadata: Optional metadata with 'date' field
        
        Returns:
            Freshness score in [0, 1]
        """
        # Try to get date from metadata first
        if metadata and "date" in metadata:
            try:
                doc_date = datetime.fromisoformat(metadata["date"])
            except (ValueError, TypeError):
                doc_date = None
        else:
            doc_date = None
        
        # Fall back to file modification time
        if doc_date is None:
            path = Path(file_path)
            if path.exists():
                mtime = path.stat().st_mtime
                doc_date = datetime.fromtimestamp(mtime)
            else:
                # Default to current time if file doesn't exist
                doc_date = datetime.now()
        
        # Calculate age in days
        age_days = (datetime.now() - doc_date).days
        
        # Linear decay over configured period
        freshness = max(0.0, 1.0 - (age_days / config.freshness_decay_days))
        
        logger.debug(f"Freshness for {file_path}: {freshness:.3f} (age: {age_days} days)")
        return freshness
    
    def extract_authority(
        self,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Extract authority score based on file path, name, or metadata.
        
        Args:
            file_path: Path to file
            metadata: Optional metadata with 'status' field
        
        Returns:
            Authority score in [0, 1]
        """
        # Check metadata for explicit status
        if metadata and "status" in metadata:
            status = metadata["status"].lower()
            if status == DocumentStatus.OFFICIAL:
                return config.authority_official
            elif status == DocumentStatus.APPROVED:
                return config.authority_approved
            elif status == DocumentStatus.DRAFT:
                return config.authority_draft
        
        # Infer from file path/name
        path_lower = file_path.lower()
        
        if any(keyword in path_lower for keyword in ["official", "approved", "certified"]):
            return config.authority_official
        elif any(keyword in path_lower for keyword in ["draft", "wip", "temp"]):
            return config.authority_draft
        
        # Default authority
        return config.authority_default
    
    def extract_complexity(self, text: str) -> float:
        """
        Extract complexity score based on text characteristics.
        
        Args:
            text: Text to analyze
        
        Returns:
            Complexity score in [0, 1]
        """
        # Calculate average sentence length
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return 0.5
        
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
        
        # Normalize to [0, 1] based on configured thresholds
        if avg_sentence_length <= config.complexity_simple_sentence_length:
            complexity = 0.0
        elif avg_sentence_length >= config.complexity_complex_sentence_length:
            complexity = 1.0
        else:
            # Linear interpolation between simple and complex
            range_size = config.complexity_complex_sentence_length - config.complexity_simple_sentence_length
            complexity = (avg_sentence_length - config.complexity_simple_sentence_length) / range_size
        
        logger.debug(f"Complexity: {complexity:.3f} (avg sentence length: {avg_sentence_length:.1f})")
        return complexity
    
    def process_document(
        self,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[DocumentChunk]:
        """
        Process a document into chunks with fuzzy attributes.
        
        Args:
            file_path: Path to document file
            metadata: Optional metadata (date, status, etc.)
        
        Returns:
            List of DocumentChunk objects
        """
        logger.info(f"Processing document: {file_path}")
        
        # Load document
        text = self.load_document(file_path)
        
        # Extract fuzzy attributes
        freshness = self.extract_freshness(file_path, metadata)
        authority = self.extract_authority(file_path, metadata)
        
        # Chunk text
        chunks = self.chunk_text(text)
        
        # Create DocumentChunk objects
        doc_chunks = []
        for i, chunk_text in enumerate(chunks):
            # Extract complexity for each chunk
            complexity = self.extract_complexity(chunk_text)
            
            chunk = DocumentChunk(
                text=chunk_text,
                chunk_id=f"{Path(file_path).stem}_{i}",
                source=file_path,
                chunk_index=i,
                metadata=metadata or {},
                freshness=freshness,
                authority=authority,
                complexity=complexity
            )
            doc_chunks.append(chunk)
        
        logger.info(f"Created {len(doc_chunks)} chunks from {file_path}")
        return doc_chunks


# Global processor instance
_processor: Optional[DocumentProcessor] = None


def get_document_processor() -> DocumentProcessor:
    """
    Get or create global document processor instance.
    
    Returns:
        DocumentProcessor instance
    """
    global _processor
    
    if _processor is None:
        _processor = DocumentProcessor()
    
    return _processor


def process_document(
    file_path: str,
    metadata: Optional[Dict[str, Any]] = None
) -> List[DocumentChunk]:
    """
    Convenience function to process a document.
    
    Args:
        file_path: Path to document file
        metadata: Optional metadata
    
    Returns:
        List of DocumentChunk objects
    """
    processor = get_document_processor()
    return processor.process_document(file_path, metadata)

# Made with Bob
