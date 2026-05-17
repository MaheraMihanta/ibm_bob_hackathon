# Fuzzy RAG - Project Descriptions

## Short Description (100 words)

Fuzzy RAG is an explainable Retrieval-Augmented Generation system that combines vector similarity with fuzzy logic to provide context-aware document ranking. Unlike traditional RAG systems that rely solely on semantic similarity, Fuzzy RAG considers multiple attributes—authority, freshness, and complexity—using fuzzy rules to rerank results. Built with IBM Bob assistance, it features a Streamlit interface showing side-by-side comparison of baseline vs. fuzzy rankings, with transparent rule explanations. The system runs on AMD MI300 GPUs using vLLM for efficient inference, with embedded Qdrant for vector storage, making it ideal for enterprise knowledge retrieval where source credibility and recency matter.

---

## Long Description (500 words)

### Overview

Fuzzy RAG is an innovative Retrieval-Augmented Generation (RAG) system that addresses a critical limitation in traditional RAG implementations: the lack of explainability and context-awareness in document retrieval. While conventional RAG systems rank documents purely by semantic similarity, Fuzzy RAG incorporates fuzzy logic to consider multiple contextual factors, providing more relevant and trustworthy results for enterprise knowledge retrieval.

### The Problem

Traditional RAG systems face several challenges:
1. **Black-box ranking**: Users don't understand why certain documents are retrieved
2. **Context-blind**: Semantic similarity alone ignores document authority, freshness, and complexity
3. **One-size-fits-all**: No adaptation to query intent (e.g., "show me official docs" vs. "explain simply")
4. **Trust issues**: In enterprise settings, source credibility and recency are crucial but often ignored

### Our Solution

Fuzzy RAG introduces a transparent, multi-attribute ranking system:

**1. Fuzzy Attribute Extraction**
- **Authority**: Automatically scores documents based on status (official: 1.0, approved: 0.8, draft: 0.3)
- **Freshness**: Time-based decay function (recent documents score higher)
- **Complexity**: Analyzes sentence length and technical density
- **Similarity**: Traditional vector similarity (baseline)

**2. Fuzzy Rule Engine**
Five interpretable rules combine attributes:
- Rule 1: High similarity + High authority → Very high relevance
- Rule 2: High similarity + High freshness → Very high relevance
- Rule 3: Medium similarity + High authority + High freshness → High relevance
- Rule 4: Simple query + Low complexity → Relevance bonus
- Rule 5: Low similarity cap (unless exceptional authority + freshness)

**3. Transparent Comparison**
The Streamlit interface displays:
- **Baseline ranking** (vector-only) vs. **Fuzzy ranking** side-by-side
- Triggered rules with explanations for each result
- Attribute scores (authority, freshness, complexity) for full transparency

### Technical Architecture

**Vector Store**: Qdrant (embedded mode for simplicity, no Docker required)
**Embeddings**: sentence-transformers (all-MiniLM-L6-v2, 384 dimensions)
**LLM Integration**: Multiple providers supported:
- vLLM (AMD MI300 GPU, Qwen3-4B-Instruct)
- Ollama (local inference)
- Mock (testing without GPU)

**Fuzzy Logic**: Custom implementation with:
- Trapezoidal membership functions
- Weighted rule aggregation
- Center-of-gravity defuzzification

### Key Features

1. **Explainability First**: Every ranking decision is traceable through fuzzy rules
2. **Context-Aware**: Adapts to query intent and document characteristics
3. **Flexible Deployment**: Embedded mode (no Docker), vLLM for GPU, or mock for testing
4. **Enterprise-Ready**: Considers source authority and document freshness
5. **Built with IBM Bob**: Leveraged AI coding assistant for rapid development

### Use Cases

- **Technical Documentation**: Prioritize official, recent specs over outdated drafts
- **Compliance & Legal**: Ensure authoritative sources are ranked higher
- **Knowledge Management**: Balance recency with source credibility
- **Educational Content**: Match complexity to user expertise level

### Performance

On AMD MI300 GPU:
- Embedding: ~50ms per document
- Vector search: ~10-20ms
- Fuzzy reranking: ~5-10ms
- LLM generation (vLLM): ~2-5s
- **Total latency**: ~3-6s per query

### Impact

Fuzzy RAG demonstrates that RAG systems can be both powerful and explainable. By making ranking decisions transparent and context-aware, it builds user trust while improving result relevance. The fuzzy logic approach is generalizable to any domain where multiple factors influence document relevance.

### Future Work

- Adaptive rule weights based on user feedback
- Domain-specific fuzzy rules (medical, legal, technical)
- Multi-modal fuzzy attributes (images, tables, code)
- Integration with enterprise knowledge graphs

---

## Tagline

**"Explainable RAG with Fuzzy Logic - Because Context Matters"**

## Keywords

Retrieval-Augmented Generation, Fuzzy Logic, Explainable AI, Document Ranking, AMD MI300, vLLM, Vector Database, Enterprise Knowledge Retrieval, Context-Aware Search, IBM Bob