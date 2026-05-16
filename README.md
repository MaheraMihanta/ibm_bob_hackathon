# Fuzzy RAG - Explicable Retrieval-Augmented Generation

[![IBM Bob](https://img.shields.io/badge/Built%20with-IBM%20Bob-blue)](https://bob.ibm.com)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> A RAG system that combines vector similarity with fuzzy logic to provide explicable, context-aware document retrieval.

## 🎯 Problem Statement

Traditional RAG systems rely solely on vector similarity, which can:
- ❌ Ignore document authority (official vs draft)
- ❌ Miss temporal relevance (recent vs outdated)
- ❌ Overlook complexity matching (simple vs technical)
- ❌ Lack explicability (why was this document chosen?)

## 💡 Solution

Fuzzy RAG adds a **fuzzy inference layer** that:
- ✅ Combines similarity with metadata (authority, freshness, complexity)
- ✅ Applies linguistic rules (IF similarity high AND authority high THEN relevance very high)
- ✅ Provides transparent explanations (shows which rules were triggered)
- ✅ Improves ranking for queries with specific preferences

## 🏗️ Architecture

```
Query → Embedding → Vector Search → Fuzzy Reranking → LLM Generation
                         ↓              ↓
                    Top-50 docs    Fuzzy rules
                                   (authority, freshness, complexity)
```

### Key Components

1. **Document Ingestion** (`ingestion.py`)
   - Load PDF, TXT, MD, DOCX files
   - Chunk with overlap (500 tokens, 100 overlap)
   - Extract fuzzy attributes (freshness, authority, complexity)

2. **Vector Store** (`vector_store.py`)
   - Qdrant for vector storage
   - Embeddings with sentence-transformers
   - Metadata storage for fuzzy attributes

3. **Fuzzy Scoring** (`fuzzy_scoring.py`)
   - Membership functions (low, medium, high, very_high)
   - 5 fuzzy rules for relevance inference
   - Weighted average defuzzification

4. **Retrieval** (`retrieval.py`)
   - Hybrid search (vector + fuzzy)
   - Query preference extraction
   - Ranking comparison (baseline vs fuzzy)

5. **Generation** (`generation.py`)
   - Mock LLM (testing)
   - Ollama (local inference)
   - OpenAI-compatible API support

6. **Streamlit UI** (`app.py`)
   - Document upload
   - Query interface
   - Side-by-side comparison
   - Rule explanations

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker (for Qdrant)
- 8GB RAM minimum
- (Optional) Ollama for local LLM

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/fuzzy-rag.git
cd fuzzy-rag
```

2. **Create virtual environment**
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Start Qdrant**
```bash
docker-compose up -d
```

5. **Run the application**
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### Optional: Install Ollama

For real LLM generation (not mock):

1. Install Ollama: https://ollama.ai
2. Pull a model:
```bash
ollama pull llama2:7b
```
3. Update `.env`:
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama2:7b
```

## 📖 Usage

### 1. Upload Documents

- Go to "Upload Documents" tab
- Select PDF, TXT, or MD files
- Click "Index Documents"
- Wait for processing and indexing

### 2. Query Documents

- Go to "Query & Compare" tab
- Enter your question
- Optionally specify preferences:
  - "simple" or "explain" → Low complexity preferred
  - "official" or "approved" → High authority required
  - "recent" or "latest" → High freshness required
- Click "Search"

### 3. View Results

**Vector Ranking (Baseline)**
- Pure semantic similarity
- No metadata consideration

**Fuzzy Ranking**
- Combines similarity + metadata
- Shows triggered rules
- Explains ranking decisions

### 4. Generate Answer

- Enable "Generate Answer"
- LLM creates response with citations
- Sources include fuzzy scores

## 🧪 Example Queries

### Authority-focused
```
"Show me the official documentation for the XT300 motor"
```
→ High-authority documents rank higher

### Freshness-focused
```
"What are the latest updates on the project?"
```
→ Recent documents rank higher

### Simplicity-focused
```
"Explain the concept simply for a beginner"
```
→ Low-complexity documents rank higher

### Hybrid
```
"I need the recent official guide, explained simply"
```
→ Combines multiple preferences

## 📊 Fuzzy Logic Details

### Fuzzy Attributes

**Freshness**
```python
freshness = 1.0 - (age_days / 365)  # Linear decay over 1 year
```

**Authority**
```python
authority = {
    "official": 1.0,
    "approved": 0.8,
    "draft": 0.3,
    "unknown": 0.5
}
```

**Complexity**
```python
complexity = (avg_sentence_length - 15) / (30 - 15)  # Normalized [0, 1]
```

### Fuzzy Rules

1. **Rule 1**: IF similarity high AND authority high → relevance very high (weight: 0.3)
2. **Rule 2**: IF similarity high AND freshness high → relevance very high (weight: 0.25)
3. **Rule 3**: IF similarity medium AND authority high AND freshness high → relevance high (weight: 0.2)
4. **Rule 4**: IF query simple AND complexity low → relevance bonus (weight: 0.15)
5. **Rule 5**: IF similarity low → cap relevance (weight: 0.1)
   - Exception: very high authority AND very high freshness

### Defuzzification

Weighted average of rule activations:
```python
fuzzy_score = sum(rule.activation * rule.weight for rule in triggered_rules)
```

## 🤖 IBM Bob Integration

This project was built with **IBM Bob** assistance:

### Custom Skills Created

1. **fuzzy-rag-implementation** (`.bob/skills/fuzzy-rag-implementation/`)
   - Guidelines for modifying RAG logic
   - Templates for membership functions and rules
   - Code quality standards

2. **rag-evaluation** (`.bob/skills/rag-evaluation/`)
   - Evaluation dataset format
   - Metrics implementation (Recall@k, MRR, nDCG)
   - Comparison report templates

3. **hackathon-submission** (`.bob/skills/hackathon-submission/`)
   - README template
   - Demo video script
   - Submission checklist

### Project Rules

See `.bob/rules/project_rules.md` for:
- Explicability requirements
- Testing guidelines
- Code quality standards
- Fuzzy logic integrity rules

## 📁 Project Structure

```
.
├── .bob/                          # IBM Bob configuration
│   ├── rules/                     # Project rules
│   │   └── project_rules.md
│   └── skills/                    # Custom skills
│       ├── fuzzy-rag-implementation/
│       ├── rag-evaluation/
│       └── hackathon-submission/
├── src/fuzzy_rag/                 # Core library
│   ├── __init__.py
│   ├── config.py                  # Configuration
│   ├── embeddings.py              # Embedding generation
│   ├── ingestion.py               # Document processing
│   ├── vector_store.py            # Qdrant interface
│   ├── fuzzy_scoring.py           # Fuzzy logic engine
│   ├── retrieval.py               # Hybrid retrieval
│   └── generation.py              # LLM generation
├── data/                          # Data directory
│   ├── raw/                       # Uploaded documents
│   └── eval/                      # Evaluation dataset
├── app.py                         # Streamlit UI
├── docker-compose.yml             # Qdrant setup
├── requirements.txt               # Dependencies
├── .bobignore                     # Bob exclusions
└── README.md                      # This file
```

## 🧪 Testing

### Manual Testing

1. Upload sample documents
2. Test queries with different preferences
3. Compare vector vs fuzzy rankings
4. Verify rule explanations

### Evaluation (Coming Soon)

```bash
python -m src.fuzzy_rag.evaluation
```

Metrics:
- Recall@5, Recall@10
- MRR@10
- nDCG@10
- Authority boost rate
- Freshness boost rate

## 🛣️ Roadmap

- [ ] Fuzzy c-means clustering for theme membership
- [ ] Soft-querying with multiple query vectors
- [ ] Automatic rule learning from annotated data
- [ ] Cross-encoder comparison
- [ ] FastAPI for production deployment
- [ ] Prometheus/Grafana monitoring
- [ ] Evaluation dataset and metrics
- [ ] Unit tests and integration tests

## 🐛 Troubleshooting

### Qdrant connection failed
```bash
# Make sure Qdrant is running
docker-compose up -d

# Check status
docker-compose ps
```

### Ollama not responding
```bash
# Start Ollama
ollama serve

# Test with curl
curl http://localhost:11434/api/generate -d '{"model":"llama2:7b","prompt":"test"}'
```

### Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Slow embedding generation
- First run downloads the model (~100MB)
- Subsequent runs use cached model
- Consider using GPU for faster inference

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Follow project rules in `.bob/rules/`
4. Add tests for new features
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built for the **IBM Bob Hackathon** on lablab.ai
- Powered by **IBM Bob** AI coding assistant
- Vector store: **Qdrant**
- Embeddings: **sentence-transformers**
- UI: **Streamlit**
- LLM: **Ollama**

## 📧 Contact

- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com

---

**Built with ❤️ and IBM Bob**