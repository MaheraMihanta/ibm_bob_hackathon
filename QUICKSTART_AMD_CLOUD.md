# Quick Start Guide - AMD Cloud Testing

This guide helps you deploy and test Fuzzy RAG on AMD cloud infrastructure.

## 🚀 Prerequisites

- AMD cloud instance with ROCm support
- Python 3.11+
- Docker installed
- SSH access to the instance

## 📦 Step 1: Setup Environment

### Connect to AMD Cloud Instance

```bash
ssh user@your-amd-instance.cloud
```

### Install Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose
sudo apt install docker-compose -y
```

## 📥 Step 2: Clone and Setup Project

```bash
# Clone repository
git clone https://github.com/yourusername/fuzzy-rag.git
cd fuzzy-rag

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

## 🐳 Step 3: Start Qdrant

```bash
# Start Qdrant container
docker-compose up -d

# Verify Qdrant is running
docker-compose ps
curl http://localhost:6333/health
```

Expected output: `{"title":"qdrant - vector search engine","version":"..."}`

## 🤖 Step 4: Install Ollama (Optional)

For real LLM generation instead of mock:

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama service
ollama serve &

# Pull a model (choose based on GPU memory)
ollama pull llama2:7b        # ~4GB VRAM
# or
ollama pull mistral:7b       # ~4GB VRAM
# or
ollama pull llama2:13b       # ~8GB VRAM
```

### Configure for Ollama

Create `.env` file:

```bash
cat > .env << EOF
LLM_PROVIDER=ollama
LLM_MODEL=llama2:7b
LLM_BASE_URL=http://localhost:11434
EMBEDDING_DEVICE=cpu
EOF
```

## 🎯 Step 5: Test the System

### Option A: Command Line Test

Create a test script:

```bash
cat > test_fuzzy_rag.py << 'EOF'
from src.fuzzy_rag.ingestion import process_document
from src.fuzzy_rag.vector_store import get_vector_store, index_documents
from src.fuzzy_rag.retrieval import retrieve_with_comparison
from src.fuzzy_rag.generation import generate_response

# Create test document
with open("test_doc.txt", "w") as f:
    f.write("""
    Official Documentation - XT300 Motor
    Last Updated: 2024-05-15
    Status: Approved
    
    The XT300 motor is a high-performance electric motor designed for industrial applications.
    It features advanced cooling systems and efficient power management.
    
    Technical Specifications:
    - Power: 300kW
    - Voltage: 480V
    - RPM: 3600
    - Efficiency: 95%
    """)

# Process and index
print("Processing document...")
chunks = process_document("test_doc.txt")
print(f"Created {len(chunks)} chunks")

print("\nIndexing...")
vector_store = get_vector_store()
vector_store.create_collection(recreate=True)
index_documents(chunks)
print("Indexing complete!")

# Test query
query = "What are the specifications of the XT300 motor? I need official documentation."
print(f"\nQuery: {query}")

print("\nRetrieving...")
baseline, fuzzy = retrieve_with_comparison(query, top_k=3)

print("\n=== BASELINE (Vector Only) ===")
for i, r in enumerate(baseline, 1):
    print(f"{i}. Score: {r.vector_score:.3f}, Authority: {r.authority:.2f}")

print("\n=== FUZZY RANKING ===")
for i, r in enumerate(fuzzy, 1):
    print(f"{i}. Score: {r.fuzzy_score:.3f}, Authority: {r.authority:.2f}")
    if r.triggered_rules:
        print(f"   Rules: {[rule.name for rule in r.triggered_rules]}")

print("\n=== GENERATING ANSWER ===")
response = generate_response(query, fuzzy)
print(response["response"])

print("\n✅ Test completed successfully!")
EOF

python test_fuzzy_rag.py
```

### Option B: Streamlit UI

```bash
# Start Streamlit
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

Access via: `http://your-amd-instance-ip:8501`

## 🔍 Step 6: Verify Fuzzy Logic

Test queries that demonstrate fuzzy ranking:

### Test 1: Authority Preference
```
Query: "Show me the official approved documentation"
Expected: High-authority documents rank higher
```

### Test 2: Freshness Preference
```
Query: "What are the latest updates?"
Expected: Recent documents rank higher
```

### Test 3: Simplicity Preference
```
Query: "Explain this simply for a beginner"
Expected: Low-complexity documents rank higher
```

### Test 4: Hybrid
```
Query: "I need recent official documentation, explained simply"
Expected: Combines multiple preferences
```

## 📊 Step 7: Performance Testing

### Test Latency

```python
import time
from src.fuzzy_rag.retrieval import retrieve_documents

query = "test query"
times = []

for i in range(10):
    start = time.time()
    results = retrieve_documents(query, use_fuzzy=True)
    elapsed = time.time() - start
    times.append(elapsed)
    print(f"Run {i+1}: {elapsed:.3f}s")

print(f"\nAverage: {sum(times)/len(times):.3f}s")
print(f"P50: {sorted(times)[5]:.3f}s")
print(f"P95: {sorted(times)[9]:.3f}s")
```

### Monitor GPU Usage (if using GPU)

```bash
# Install ROCm tools
sudo apt install rocm-smi -y

# Monitor GPU
watch -n 1 rocm-smi
```

## 🐛 Troubleshooting

### Qdrant Connection Failed

```bash
# Check if Qdrant is running
docker-compose ps

# Check logs
docker-compose logs qdrant

# Restart
docker-compose restart qdrant
```

### Ollama Not Responding

```bash
# Check if Ollama is running
ps aux | grep ollama

# Restart Ollama
pkill ollama
ollama serve &

# Test Ollama
curl http://localhost:11434/api/generate -d '{"model":"llama2:7b","prompt":"test"}'
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python path
python -c "import sys; print(sys.path)"
```

### Out of Memory

```bash
# Check memory usage
free -h

# Use smaller model
ollama pull llama2:7b  # instead of 13b

# Or use mock LLM
echo "LLM_PROVIDER=mock" > .env
```

## 📈 Performance Expectations

### AMD Instinct MI300X (if available)
- Embedding generation: ~50ms per document
- Vector search: ~10-20ms
- Fuzzy reranking: ~5-10ms
- LLM generation (7B): ~2-5s
- Total latency: ~3-6s per query

### CPU-only (fallback)
- Embedding generation: ~200-500ms per document
- Vector search: ~10-20ms
- Fuzzy reranking: ~5-10ms
- LLM generation (mock): instant
- Total latency: ~0.5-1s per query (with mock LLM)

## 🎯 Next Steps

1. ✅ Verify basic functionality
2. ✅ Test fuzzy ranking improvements
3. ✅ Measure performance metrics
4. 📊 Create evaluation dataset
5. 📹 Record demo video
6. 📝 Export IBM Bob report
7. 🚀 Submit to hackathon

## 📞 Support

If you encounter issues:
1. Check logs: `docker-compose logs`
2. Verify configuration: `cat .env`
3. Test components individually
4. Review README.md for detailed docs

## 🎉 Success Criteria

- ✅ Qdrant running and accessible
- ✅ Documents indexed successfully
- ✅ Queries return results
- ✅ Fuzzy ranking shows improvements
- ✅ Rules are triggered and explained
- ✅ UI is accessible and functional
- ✅ (Optional) LLM generates responses

Once all criteria are met, you're ready for the demo! 🚀