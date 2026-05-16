# RAG Evaluation Skill

## Purpose
This skill helps Bob create evaluation datasets, implement metrics, and compare the performance of baseline (vector-only) vs fuzzy ranking systems.

## When to Use
- Creating evaluation datasets
- Implementing or updating metrics
- Running comparative experiments
- Analyzing ranking performance
- Generating evaluation reports

## Key Responsibilities

### 1. Dataset Creation
- Create diverse test queries covering different scenarios
- Annotate expected relevant documents
- Include edge cases (temporal queries, authority requirements, complexity preferences)
- Maintain dataset in `data/eval/questions.jsonl`

### 2. Metrics Implementation
- Implement standard IR metrics: Recall@k, Precision@k, MRR, nDCG
- Add fuzzy-specific metrics: rule activation rate, authority boost rate
- Measure latency for each pipeline stage
- Track explicability metrics (rules triggered per query)

### 3. Comparative Analysis
- Always compare baseline vs fuzzy ranking
- Document when fuzzy ranking improves/degrades results
- Identify query types where fuzzy logic adds value
- Generate clear comparison reports

## Evaluation Dataset Format

### questions.jsonl Structure
```jsonl
{
  "query": "Explain the XT300 motor schematic, I need the official approved version",
  "expected_docs": ["doc_123", "doc_456"],
  "preferences": {
    "authority": "high",
    "freshness": "recent",
    "complexity": "medium"
  },
  "category": "technical_with_authority"
}
```

### Query Categories
1. **Technical queries** - High complexity expected
2. **Simple explanations** - Low complexity preferred
3. **Temporal queries** - Freshness critical
4. **Authority queries** - Official/approved sources required
5. **Hybrid queries** - Multiple preferences combined

## Metrics to Implement

### Retrieval Metrics
```python
def recall_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    """
    Recall@k: Proportion of relevant docs in top-k results.
    
    Args:
        retrieved: List of retrieved document IDs (ordered by rank)
        relevant: List of relevant document IDs
        k: Cutoff rank
    
    Returns:
        Recall score in [0, 1]
    """
    top_k = set(retrieved[:k])
    relevant_set = set(relevant)
    if not relevant_set:
        return 0.0
    return len(top_k & relevant_set) / len(relevant_set)
```

### Fuzzy-Specific Metrics
```python
def authority_boost_rate(results: list[dict]) -> float:
    """
    Measure how often high-authority docs are boosted by fuzzy ranking.
    
    Args:
        results: List of ranking results with vector_rank and fuzzy_rank
    
    Returns:
        Proportion of high-authority docs that improved rank
    """
    boosted = 0
    high_auth_docs = 0
    
    for doc in results:
        if doc['authority'] > 0.7:
            high_auth_docs += 1
            if doc['fuzzy_rank'] < doc['vector_rank']:
                boosted += 1
    
    return boosted / high_auth_docs if high_auth_docs > 0 else 0.0
```

## Evaluation Workflow

### Step 1: Create Dataset
```python
# Create 20-30 diverse queries
queries = [
    # Temporal queries (5)
    {"query": "Latest updates on...", "preferences": {"freshness": "high"}},
    
    # Authority queries (5)
    {"query": "Official documentation for...", "preferences": {"authority": "high"}},
    
    # Complexity queries (5)
    {"query": "Explain simply...", "preferences": {"complexity": "low"}},
    
    # Hybrid queries (5)
    {"query": "Recent official guide...", "preferences": {"freshness": "high", "authority": "high"}},
    
    # General queries (5-10)
    {"query": "How does X work?", "preferences": {}}
]
```

### Step 2: Run Experiments
```python
# Compare baseline vs fuzzy
baseline_results = run_retrieval(queries, use_fuzzy=False)
fuzzy_results = run_retrieval(queries, use_fuzzy=True)

# Compute metrics
metrics = {
    "baseline": compute_metrics(baseline_results),
    "fuzzy": compute_metrics(fuzzy_results),
    "improvement": compute_improvement(baseline_results, fuzzy_results)
}
```

### Step 3: Generate Report
```python
# Create comparison table
report = generate_comparison_report(metrics)
# Export to CSV/JSON
export_results(report, "results/evaluation_report.csv")
```

## Metrics Checklist

For each evaluation run, measure:
- [ ] Recall@5, Recall@10
- [ ] MRR@10
- [ ] nDCG@10
- [ ] Precision@5
- [ ] Authority boost rate (fuzzy-specific)
- [ ] Freshness boost rate (fuzzy-specific)
- [ ] Average rules triggered per query
- [ ] Latency p50/p95 (embedding, search, reranking, generation)

## Test Query Templates

### Temporal Queries
- "What are the latest updates on [topic]?"
- "Show me recent documentation about [topic]"
- "I need the most current version of [document]"

### Authority Queries
- "Official documentation for [topic]"
- "Approved guidelines on [topic]"
- "Certified information about [topic]"

### Complexity Queries
- "Explain [topic] simply"
- "I'm a beginner, how does [topic] work?"
- "Technical deep-dive into [topic]"

### Hybrid Queries
- "Recent official guide on [topic]"
- "Latest approved documentation for [topic]"
- "Simple explanation from official source about [topic]"

## Validation Steps

Before finalizing evaluation:
1. Verify dataset diversity (all query types covered)
2. Check annotation quality (expected docs are truly relevant)
3. Run baseline first (establish reference)
4. Run fuzzy ranking (compare with baseline)
5. Analyze cases where fuzzy helps/hurts
6. Document insights in evaluation report

## Expected Outcomes

Fuzzy ranking should improve:
- ✅ Recall for queries with authority/freshness preferences
- ✅ User satisfaction when preferences are explicit
- ✅ Explicability (users understand why doc X was chosen)

Fuzzy ranking may not improve:
- ⚠️ General queries without specific preferences
- ⚠️ Queries where vector similarity is already optimal
- ⚠️ Latency (additional reranking step)

## Report Template

```markdown
# Fuzzy RAG Evaluation Report

## Dataset
- Total queries: 25
- Query categories: 5 (temporal, authority, complexity, hybrid, general)
- Average relevant docs per query: 3.2

## Metrics Comparison

| Metric | Baseline | Fuzzy | Improvement |
|--------|----------|-------|-------------|
| Recall@5 | 0.65 | 0.72 | +10.8% |
| MRR@10 | 0.58 | 0.64 | +10.3% |
| nDCG@10 | 0.61 | 0.68 | +11.5% |

## Fuzzy-Specific Metrics
- Authority boost rate: 78% (high-authority docs improved rank)
- Freshness boost rate: 65% (recent docs improved rank)
- Avg rules triggered: 2.3 per query

## Latency Analysis
- Embedding: 45ms (p50), 67ms (p95)
- Vector search: 12ms (p50), 18ms (p95)
- Fuzzy reranking: 8ms (p50), 15ms (p95)
- Total retrieval: 65ms (p50), 100ms (p95)

## Key Insights
1. Fuzzy ranking significantly improves recall for authority queries (+18%)
2. Temporal queries benefit from freshness boost (+15% MRR)
3. General queries show minimal difference (±2%)
4. Latency overhead is acceptable (<10ms p50)

## Recommendations
- Deploy fuzzy ranking for production
- Add user feedback loop to refine rules
- Consider caching for frequently accessed docs
```

## Files to Modify

- `src/fuzzy_rag/evaluation.py` - Metrics implementation
- `data/eval/questions.jsonl` - Evaluation dataset
- `results/evaluation_report.md` - Generated reports

## References

- Project rules: `.bob/rules/project_rules.md`
- IR metrics: Manning et al., "Introduction to Information Retrieval"
- nDCG: Järvelin & Kekäläinen (2002)