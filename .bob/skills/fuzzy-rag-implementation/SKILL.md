# Fuzzy RAG Implementation Skill

## Purpose
This skill helps Bob implement and modify the fuzzy RAG system while maintaining explicability, correctness, and consistency with the project's core principles.

## When to Use
- Implementing or modifying retrieval logic
- Adding or changing fuzzy scoring rules
- Modifying membership functions
- Updating vector search or reranking logic
- Changing document attribute extraction

## Key Responsibilities

### 1. Preserve Explicability
- Every ranking decision must be traceable
- Document why a document ranks higher/lower
- Show which fuzzy rules were triggered
- Never introduce opaque scoring without justification

### 2. Maintain Fuzzy Logic Integrity
- Membership functions must output values in [0, 1]
- Rule weights must be documented and justified
- Defuzzification method must be consistent
- Fuzzy attributes (freshness, authority, complexity) must be extracted uniformly

### 3. Code Quality Standards
- Add type hints to all function signatures
- Write docstrings for all public functions
- Use named constants from config.py (no magic numbers)
- Keep functions focused (single responsibility)
- Add inline comments for complex fuzzy logic

### 4. Testing Requirements
- Add or update tests when retrieval logic changes
- Compare baseline (vector-only) vs fuzzy ranking
- Test edge cases (very old docs, very new docs, high/low authority)
- Verify that fuzzy scores are normalized correctly

## Implementation Checklist

When implementing fuzzy scoring:
- [ ] Define linguistic interpretation of the rule
- [ ] Specify membership function parameters
- [ ] Document rule weight and justification
- [ ] Add test cases
- [ ] Compare with baseline ranking
- [ ] Verify explicability (can you explain why doc A > doc B?)

When modifying retrieval:
- [ ] Read existing code first
- [ ] Understand current fuzzy rules
- [ ] Add tests for new behavior
- [ ] Update metrics comparison
- [ ] Document changes
- [ ] Verify no regression in explicability

## Common Patterns

### Membership Function Template
```python
def membership_high(value: float, threshold: float = 0.7) -> float:
    """
    Triangular membership function for 'high' linguistic term.
    
    Args:
        value: Input value in [0, 1]
        threshold: Point where membership = 1.0
    
    Returns:
        Membership degree in [0, 1]
    """
    if value >= threshold:
        return 1.0
    elif value >= threshold - 0.3:
        return (value - (threshold - 0.3)) / 0.3
    else:
        return 0.0
```

### Fuzzy Rule Template
```python
def apply_rule_high_sim_high_auth(
    similarity: float,
    authority: float,
    weight: float = 0.3
) -> tuple[float, str]:
    """
    Rule: If similarity is high AND authority is high, 
    then relevance is very high.
    
    Args:
        similarity: Normalized similarity score [0, 1]
        authority: Authority score [0, 1]
        weight: Rule weight (default 0.3)
    
    Returns:
        (rule_activation, explanation)
    """
    sim_high = membership_high(similarity)
    auth_high = membership_high(authority)
    
    # T-norm (min for AND)
    activation = min(sim_high, auth_high) * weight
    
    explanation = (
        f"Rule activated ({activation:.2f}): "
        f"High similarity ({sim_high:.2f}) AND "
        f"High authority ({auth_high:.2f})"
    )
    
    return activation, explanation
```

## Files to Modify

Primary files for fuzzy RAG logic:
- `src/fuzzy_rag/fuzzy_scoring.py` - Membership functions and rules
- `src/fuzzy_rag/retrieval.py` - Retrieval and reranking logic
- `src/fuzzy_rag/ingestion.py` - Document attribute extraction
- `src/fuzzy_rag/config.py` - Fuzzy parameters and thresholds

## Validation Steps

Before committing changes:
1. Run tests: `pytest tests/`
2. Check type hints: `mypy src/`
3. Verify explicability: Can you explain each ranking change?
4. Compare metrics: Is fuzzy ranking better than baseline?
5. Review logs: Are triggered rules logged correctly?

## Anti-Patterns to Avoid

❌ **Don't**: Replace fuzzy scores with neural reranker scores without comparison
✅ **Do**: Compare fuzzy vs neural vs hybrid and document trade-offs

❌ **Don't**: Use magic numbers in fuzzy rules
✅ **Do**: Define thresholds in config.py with clear names

❌ **Don't**: Add rules without testing edge cases
✅ **Do**: Test with extreme values (0.0, 1.0, boundary cases)

❌ **Don't**: Modify ranking without updating metrics
✅ **Do**: Always measure impact on Recall@k, MRR, nDCG

## References

- Project rules: `.bob/rules/project_rules.md`
- Implementation plan: `PLAN_IMPLEMENTATION_RAG_FLOU.md`
- Fuzzy logic theory: Zadeh (1965), Mamdani (1975)