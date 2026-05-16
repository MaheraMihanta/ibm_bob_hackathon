# Project Rules - Fuzzy RAG System

## Core Principles

### 1. Explicability First
- **Always preserve the explicability of the RAG system**: Every ranking change must remain traceable
- **Never replace fuzzy scores with opaque scores** without clear justification
- **Document all fuzzy rules** with their linguistic interpretation
- **Show triggered rules** in the UI for transparency

### 2. Testing and Metrics
- **Add or update a test/metric** whenever retrieval logic changes
- **Compare baseline vs fuzzy ranking** systematically
- **Track performance regressions** in recall, MRR, and nDCG
- **Log all ranking decisions** for post-analysis

### 3. Code Quality
- **Type hints required** for all function signatures
- **Docstrings required** for all public functions and classes
- **Keep functions focused**: one responsibility per function
- **Avoid magic numbers**: use named constants in config.py

### 4. Data and Security
- **Protect secrets**: use `.env` files, never commit API keys or credentials
- **Respect .bobignore**: don't access blocked files or directories
- **Validate user inputs**: sanitize file uploads and queries
- **Handle errors gracefully**: provide meaningful error messages

### 5. Documentation
- **Document important decisions** in README or submission report
- **Update README** when architecture changes
- **Add inline comments** for complex fuzzy logic
- **Keep PLAN_IMPLEMENTATION_RAG_FLOU.md** as reference, don't modify it

### 6. Fuzzy Logic Integrity
- **Membership functions must be normalized** to [0, 1]
- **Rule weights must sum to 1.0** or be clearly documented
- **Defuzzification method must be consistent** across the system
- **Fuzzy attributes must be extracted consistently** from all documents

### 7. Performance
- **Measure latency** for each pipeline stage (embedding, search, reranking, generation)
- **Optimize hot paths** but keep code readable
- **Cache embeddings** when possible
- **Use batch processing** for multiple documents

### 8. Hackathon Submission
- **Keep MVP scope realistic**: focus on core features first
- **Demonstrate value clearly**: show where fuzzy ranking improves results
- **Prepare fallbacks**: mock LLM if GPU unavailable
- **Export Bob report**: document all Bob-assisted tasks

## Workflow Guidelines

### When modifying retrieval logic:
1. Read existing code first
2. Add tests for new behavior
3. Update metrics comparison
4. Document changes in commit message
5. Verify explicability is maintained

### When adding fuzzy rules:
1. Define linguistic interpretation
2. Specify membership functions
3. Add rule to documentation
4. Test with edge cases
5. Compare with baseline

### When changing UI:
1. Maintain comparison view (vector vs fuzzy)
2. Show rule explanations
3. Display confidence scores
4. Keep interface simple and clear

## Bob Usage

- Use `fuzzy-rag-implementation` skill for core RAG modifications
- Use `rag-evaluation` skill for metrics and testing
- Use `hackathon-submission` skill for documentation and submission prep
- Always ask Bob to verify explicability when changing ranking logic