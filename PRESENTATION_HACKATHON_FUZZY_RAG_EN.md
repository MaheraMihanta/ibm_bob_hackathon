# Explainable Fuzzy RAG

## Presentation for the IBM Bob Hackathon

**Project:** Fuzzy-logic RAG for more transparent retrieval  
**Goal:** submit a credible, explainable, and measurable demo  
**Date:** May 17, 2026

---

# The Problem

Traditional RAG systems rank documents mainly through vector proximity.

In a business context, that is not enough:

- a draft can rank above an official specification;
- an old document can hide a recent update;
- an overly technical passage can be shown to a beginner;
- the system rarely explains why a source was selected.

**Hackathon challenge:** make document ranking more reliable and easier to understand.

---

# Our Angle

**An explainable RAG system that shows why a document was selected, not only that it is vector-close.**

The system combines:

- semantic similarity;
- source authority;
- document freshness;
- complexity matching;
- understandable fuzzy rules.

The key output is a `fuzzy_relevance` score with the triggered rules attached.

---

# Solution At A Glance

```text
User question
        |
        v
Top-k vector search
        |
        v
Fuzzy-logic reranking
similarity + authority + freshness + complexity
        |
        v
Cited LLM answer + ranking explanation
```

The MVP keeps the architecture simple: Streamlit for the demo, Qdrant for the vector store, multilingual embeddings, and an interchangeable LLM provider (`mock`, Ollama, or vLLM).

---

# MVP Architecture

| Layer | Role | Proposed choice |
|---|---|---|
| Interface | Upload, query, ranking comparison | Streamlit |
| Ingestion | PDF, TXT, MD, chunking | Python |
| Indexing | Embeddings + metadata | sentence-transformers + Qdrant |
| Retrieval | Vector baseline | top-k candidates |
| Reranking | Explainable score | fuzzy rule engine |
| Generation | Cited answer | interchangeable LLM provider |

The `mock` mode prevents the demo from depending on GPU or LLM provider availability.

---

# Fuzzy Attributes

| Attribute | Question answered | Example signal |
|---|---|---|
| Similarity | Does the content match the topic? | normalized vector score |
| Authority | Is the source reliable? | official, approved, draft |
| Freshness | Is the document up to date? | document age |
| Complexity | Does the level match the request? | long sentences, technical density |
| Theme | Does the document belong to the right domain? | MVP keyword tags |

These attributes remain understandable for judges and adjustable per domain.

---

# Explainable Rules

Example MVP rules:

- if similarity is high and authority is high, relevance becomes very high;
- if similarity is high and freshness is high, relevance becomes very high;
- if similarity is medium but authority and freshness are high, relevance stays high;
- if the query asks for a simple explanation, less complex documents receive a bonus;
- if similarity is low, relevance is capped unless the source is exceptional.

Each result can display the rules that contributed to the final score.

---

# Demo Experience

1. The user uploads documents.
2. The system creates chunks, embeddings, and fuzzy metadata.
3. The user asks a question with a clear intent:
   `I need the recent official documentation, explained simply.`
4. The interface shows two columns:
   vector baseline and fuzzy ranking.
5. The LLM generates a cited answer with the selected sources.

The judges immediately see the difference between "close" and "contextually relevant."

---

# IBM Bob Integration

The project makes Bob usage visible in the repository:

- `.bob/rules/project_rules.md` protects RAG explainability;
- `.bob/skills/fuzzy-rag-implementation/` guides changes to the engine;
- `.bob/skills/rag-evaluation/` structures the evaluation metrics;
- `.bob/skills/hackathon-submission/` prepares the README, demo, and checklist;
- `.bobignore` excludes secrets, caches, and private data.

This structure shows that Bob is not only mentioned: it is integrated into the project workflow.

---

# Value Proof

| Area | Proposed measure |
|---|---|
| Retrieval quality | Recall@5, Recall@10, MRR@10, nDCG@10 |
| Fuzzy effect | rank difference between baseline and fuzzy ranking |
| Authority | official documents in the top 5 |
| Freshness | recent documents when the query asks for them |
| Explainability | number of triggered and displayed rules |
| System | p50/p95/p99 latency per stage |

The goal is not only to produce an answer, but to prove why it is defensible.

---

# Delivery Strategy

**Phase 1: minimal demo**  
Ingestion, vector search, Streamlit UI, `mock` LLM mode.

**Phase 2: fuzzy logic**  
Membership functions, weighted rules, vector vs fuzzy comparison.

**Phase 3: augmented generation**  
Prompt with sources, fuzzy signals, citations, and limitations.

**Phase 4: evaluation**  
Question set, retrieval metrics, CSV or JSON export.

**Phase 5: submission**  
README, demo video, exported IBM Bob report, presentation PDF.

---

# Deployment And Robustness

The MVP does not depend on a single environment.

- Local: Streamlit + Qdrant + CPU embeddings + `mock` LLM.
- Advanced local: Ollama to generate answers without cloud dependency.
- GPU cloud: ROCm-compatible vLLM on AMD when available.
- Demo: `mock` mode keeps the application presentable even without a GPU.

This reduces the risk of failure on submission day.

---

# Risks And Mitigations

| Risk | Mitigation |
|---|---|
| AMD GPU unavailable | `mock` provider and Ollama option |
| Few annotated samples | manual dataset of 10 to 30 questions |
| Fuzzy rules seen as arbitrary | display scores and triggered rules |
| Demo too complex | prioritize ingestion, retrieval, reranking, explanation |
| Bob not visible enough | include `.bob`, skills, rules, and exported report |

The project is designed to remain presentable even if an advanced component is missing.

---

# Roadmap After MVP

- Fuzzy c-means over embeddings for themes.
- Multi-vector soft-querying.
- Learned weights and membership functions.
- Comparison with a cross-encoder reranker.
- FastAPI API for product integration.
- Prometheus/Grafana monitoring and load tests.

The MVP stays simple while opening a clear scientific path.

---

# Conclusion

Fuzzy RAG turns retrieval into an explainable decision.

For the hackathon, the proposal is strong because it combines:

- a realistic demo;
- an easy-to-understand innovation;
- visible IBM Bob integration;
- measurable evaluation;
- an architecture that survives time and GPU constraints.

**Key message:** an enterprise-ready RAG system must be relevant, source-grounded, and explainable.

