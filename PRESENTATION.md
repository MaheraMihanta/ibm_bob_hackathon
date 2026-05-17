# Fuzzy RAG: Explainable Retrieval-Augmented Generation

## Project Presentation for IBM Bob Hackathon

---

## 🎯 Executive Summary

**Fuzzy RAG** is an explainable Retrieval-Augmented Generation system that combines vector similarity with fuzzy logic to provide context-aware, transparent document ranking. Built with IBM Bob assistance on AMD MI300 GPUs.

**Key Innovation**: Unlike traditional RAG systems that rank documents solely by semantic similarity, Fuzzy RAG considers **authority**, **freshness**, and **complexity** using interpretable fuzzy rules.

---

## 🔍 The Problem

### Traditional RAG Limitations

1. **Black-Box Ranking**
   - Users don't understand why documents are retrieved
   - No transparency in ranking decisions

2. **Context-Blind**
   - Ignores document authority (official vs. draft)
   - Ignores freshness (recent vs. outdated)
   - Ignores complexity (technical vs. simple)

3. **One-Size-Fits-All**
   - No adaptation to query intent
   - "Show me official docs" treated same as "Explain simply"

4. **Enterprise Trust Issues**
   - Source credibility matters but is ignored
   - Recency critical but not considered

---

## 💡 Our Solution

### Multi-Attribute Fuzzy Ranking

```
Traditional RAG:  Query → Vector Search → Top-K → LLM
Fuzzy RAG:        Query → Vector Search → Fuzzy Reranking → Top-K → LLM
                                          ↑
                                    (Authority, Freshness, Complexity)
```

### Fuzzy Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| **Authority** | Source credibility | Official: 1.0, Draft: 0.3 |
| **Freshness** | Document recency | Recent: 1.0, 1yr+: 0.0 |
| **Complexity** | Text difficulty | Simple: 0.0, Technical: 1.0 |
| **Similarity** | Vector similarity | Semantic match: 0.0-1.0 |

### Fuzzy Rules (Interpretable!)

```
Rule 1: IF similarity is HIGH AND authority is HIGH
        THEN relevance is VERY_HIGH

Rule 2: IF similarity is HIGH AND freshness is HIGH
        THEN relevance is VERY_HIGH

Rule 3: IF similarity is MEDIUM AND authority is HIGH AND freshness is HIGH
        THEN relevance is HIGH

Rule 4: IF query is SIMPLE AND complexity is LOW
        THEN relevance gets BONUS

Rule 5: IF similarity is LOW
        THEN relevance is CAPPED (unless authority + freshness exceptional)
```

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit UI                         │
│  ┌──────────────┐              ┌──────────────┐        │
│  │   Baseline   │              │    Fuzzy     │        │
│  │   Ranking    │  Comparison  │   Ranking    │        │
│  │  (Vector)    │    View      │  (Fuzzy)     │        │
│  └──────────────┘              └──────────────┘        │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│              Fuzzy RAG Engine                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │Document  │→ │ Vector   │→ │  Fuzzy   │→ LLM        │
│  │Ingestion │  │ Search   │  │Reranking │             │
│  └──────────┘  └──────────┘  └──────────┘             │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│              Infrastructure                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │ Qdrant   │  │sentence- │  │  vLLM    │             │
│  │Embedded  │  │transform.│  │AMD MI300 │             │
│  └──────────┘  └──────────┘  └──────────┘             │
└─────────────────────────────────────────────────────────┘
```

### Technology Stack

- **Vector Store**: Qdrant (embedded mode)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **LLM**: vLLM on AMD MI300 (Qwen3-4B-Instruct)
- **Fuzzy Logic**: Custom implementation
- **UI**: Streamlit
- **Development**: IBM Bob AI Assistant

---

## ✨ Key Features

### 1. Explainability First

Every ranking decision is transparent:
- See which fuzzy rules were triggered
- Understand attribute scores
- Compare baseline vs. fuzzy ranking

### 2. Context-Aware Retrieval

Adapts to query intent:
- "Show me official documentation" → Boosts authority
- "What are the latest updates?" → Boosts freshness
- "Explain simply" → Prefers low complexity

### 3. Flexible Deployment

- **Embedded Qdrant**: No Docker required
- **Multiple LLM providers**: vLLM, Ollama, Mock
- **CPU/GPU support**: Runs on AMD MI300 or CPU

### 4. Enterprise-Ready

- Source authority scoring
- Time-based freshness decay
- Complexity matching

---

## 📊 Demo Results

### Example Query: "Show me the official documentation"

**Baseline Ranking (Vector Only)**
```
#1: draft_notes.txt     (similarity: 0.85)
#2: official_spec.pdf   (similarity: 0.82)
#3: old_manual.pdf      (similarity: 0.78)
```

**Fuzzy Ranking (Context-Aware)**
```
#1: official_spec.pdf   (fuzzy: 0.91, authority: 1.0, freshness: 1.0)
#2: draft_notes.txt     (fuzzy: 0.75, authority: 0.3, freshness: 1.0)
#3: old_manual.pdf      (fuzzy: 0.45, authority: 0.8, freshness: 0.1)
```

**Triggered Rules**:
- Rule 1: High similarity + High authority → Very high relevance
- Rule 2: High similarity + High freshness → Very high relevance

---

## 🚀 Performance

### Latency Breakdown (AMD MI300)

| Stage | Time |
|-------|------|
| Embedding | ~50ms per document |
| Vector Search | ~10-20ms |
| Fuzzy Reranking | ~5-10ms |
| LLM Generation (vLLM) | ~2-5s |
| **Total** | **~3-6s per query** |

### Scalability

- Handles 1000+ documents efficiently
- Embedded Qdrant: ~158GB KV cache on MI300
- Concurrent queries supported

---

## 🎓 Technical Innovation

### Fuzzy Logic Implementation

**Membership Functions** (Trapezoidal):
```python
def high_membership(x):
    if x < 0.5: return 0.0
    if x < 0.7: return (x - 0.5) / 0.2
    return 1.0
```

**Rule Aggregation** (Weighted):
```python
fuzzy_score = (
    0.3 * rule1_activation +
    0.25 * rule2_activation +
    0.2 * rule3_activation +
    0.15 * rule4_activation +
    0.1 * rule5_activation
)
```

**Defuzzification** (Center of Gravity):
```python
final_score = sum(score * weight) / sum(weights)
```

---

## 🏆 Impact & Use Cases

### Enterprise Knowledge Retrieval

- **Technical Documentation**: Prioritize official, recent specs
- **Compliance & Legal**: Ensure authoritative sources
- **Customer Support**: Match complexity to user expertise
- **Research**: Balance recency with source credibility

### Benefits

1. **Increased Trust**: Users understand ranking decisions
2. **Better Relevance**: Context-aware results
3. **Reduced Hallucination**: Authoritative sources prioritized
4. **Adaptable**: Rules can be customized per domain

---

## 🛠️ Built with IBM Bob

### Bob's Contributions

1. **Architecture Design**: Modular fuzzy RAG structure
2. **Code Generation**: Fuzzy scoring, retrieval, generation modules
3. **Testing**: Evaluation metrics and comparison framework
4. **Documentation**: Comprehensive guides and examples
5. **Debugging**: Resolved Docker, dependency, and config issues

### Development Workflow

```
User Request → Bob Analysis → Code Generation → Testing → Iteration
```

**Total Development Time**: ~8 hours with Bob assistance
**Lines of Code**: ~2000+ (Python)
**Documentation**: 5 comprehensive guides

---

## 📈 Future Enhancements

### Short-Term

1. **Adaptive Weights**: Learn rule weights from user feedback
2. **More Attributes**: Add citation count, author reputation
3. **Query Analysis**: Better intent detection

### Long-Term

1. **Domain-Specific Rules**: Medical, legal, technical domains
2. **Multi-Modal**: Images, tables, code snippets
3. **Knowledge Graph Integration**: Entity-aware ranking
4. **Federated Learning**: Privacy-preserving rule adaptation

---

## 🎯 Conclusion

### Why Fuzzy RAG Matters

1. **Explainability**: Every decision is transparent
2. **Context-Awareness**: Adapts to query intent and document characteristics
3. **Enterprise-Ready**: Considers real-world factors (authority, freshness)
4. **Generalizable**: Applicable to any domain with multi-attribute relevance

### Key Takeaway

**RAG systems can be both powerful and explainable.** Fuzzy logic provides a principled way to combine multiple relevance factors while maintaining full transparency.

---

## 📞 Contact & Resources

### Project Links

- **GitHub**: [Your Repository URL]
- **Demo**: [Streamlit App URL]
- **Documentation**: See `GUIDE_COMPLET_UTILISATION.md`

### Team

- **Developer**: [Your Name]
- **AI Assistant**: IBM Bob
- **Hardware**: AMD MI300 GPU (AMD Developer Cloud)

### Acknowledgments

- IBM Bob for AI-assisted development
- AMD for MI300 GPU access
- Qdrant for vector database
- vLLM for efficient inference

---

## 🙏 Thank You!

**Questions?**

Contact: [Your Email]

**Try it yourself:**
```bash
git clone [your-repo]
cd fuzzy-rag
streamlit run app.py
```

---

**Fuzzy RAG: Because Context Matters in Retrieval** 🔍✨