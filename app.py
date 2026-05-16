"""
Streamlit UI for Fuzzy RAG system.

This application provides:
- Document upload and ingestion
- Query interface with fuzzy preferences
- Comparison view (vector vs fuzzy ranking)
- Rule explanations and visualizations
"""

import streamlit as st
from pathlib import Path
import tempfile
import os
from typing import List

# Configure page
st.set_page_config(
    page_title="Fuzzy RAG - Explicable Retrieval",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import fuzzy_rag modules
try:
    from src.fuzzy_rag.config import config
    from src.fuzzy_rag.ingestion import process_document
    from src.fuzzy_rag.vector_store import get_vector_store, index_documents
    from src.fuzzy_rag.retrieval import retrieve_with_comparison
    from src.fuzzy_rag.generation import generate_response
except ImportError as e:
    st.error(f"Failed to import fuzzy_rag modules: {e}")
    st.stop()


# Initialize session state
if "documents_indexed" not in st.session_state:
    st.session_state.documents_indexed = False
if "num_documents" not in st.session_state:
    st.session_state.num_documents = 0


def main():
    """Main application."""
    
    # Title and description
    st.title("🔍 Fuzzy RAG - Explicable Retrieval-Augmented Generation")
    st.markdown("""
    A RAG system that combines **vector similarity** with **fuzzy logic** to provide 
    explicable, context-aware document retrieval.
    """)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # System info
        st.subheader("System Status")
        try:
            vector_store = get_vector_store()
            info = vector_store.get_collection_info()
            st.success("✅ Connected to Qdrant")
            st.metric("Documents Indexed", info.get("points_count", 0))
        except Exception as e:
            st.error(f"❌ Qdrant connection failed: {e}")
            st.info("Make sure Qdrant is running: `docker-compose up -d`")
        
        st.divider()
        
        # LLM provider
        st.subheader("LLM Provider")
        st.info(f"**Provider:** {config.llm_provider}")
        if config.llm_provider == "mock":
            st.warning("Using mock LLM. Configure Ollama for real generation.")
        elif config.llm_provider == "ollama":
            st.success(f"Model: {config.llm_model}")
        
        st.divider()
        
        # Fuzzy parameters
        with st.expander("🎛️ Fuzzy Parameters"):
            st.write("**Attribute Weights:**")
            st.write(f"- Similarity: {config.weight_similarity:.2f}")
            st.write(f"- Authority: {config.weight_authority:.2f}")
            st.write(f"- Freshness: {config.weight_freshness:.2f}")
            st.write(f"- Complexity: {config.weight_complexity:.2f}")
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload Documents", "🔎 Query & Compare", "📊 About"])
    
    # Tab 1: Document Upload
    with tab1:
        st.header("Upload Documents")
        st.markdown("Upload PDF, TXT, or MD files to index in the vector store.")
        
        uploaded_files = st.file_uploader(
            "Choose files",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True
        )
        
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("🚀 Index Documents", type="primary", disabled=not uploaded_files):
                if uploaded_files:
                    with st.spinner("Processing and indexing documents..."):
                        try:
                            all_chunks = []
                            
                            # Process each file
                            for uploaded_file in uploaded_files:
                                # Save to temp file
                                with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                                    tmp_file.write(uploaded_file.getvalue())
                                    tmp_path = tmp_file.name
                                
                                # Process document
                                st.info(f"Processing: {uploaded_file.name}")
                                chunks = process_document(tmp_path)
                                all_chunks.extend(chunks)
                                
                                # Clean up temp file
                                os.unlink(tmp_path)
                            
                            # Index all chunks
                            st.info(f"Indexing {len(all_chunks)} chunks...")
                            index_documents(all_chunks, show_progress=False)
                            
                            st.session_state.documents_indexed = True
                            st.session_state.num_documents = len(uploaded_files)
                            
                            st.success(f"✅ Indexed {len(all_chunks)} chunks from {len(uploaded_files)} documents!")
                            
                        except Exception as e:
                            st.error(f"❌ Indexing failed: {e}")
        
        with col2:
            if st.button("🗑️ Clear Collection"):
                try:
                    vector_store = get_vector_store()
                    vector_store.clear_collection()
                    st.session_state.documents_indexed = False
                    st.session_state.num_documents = 0
                    st.success("✅ Collection cleared!")
                except Exception as e:
                    st.error(f"❌ Failed to clear collection: {e}")
    
    # Tab 2: Query and Compare
    with tab2:
        st.header("Query Documents")
        
        if not st.session_state.documents_indexed:
            st.warning("⚠️ No documents indexed yet. Please upload documents first.")
        else:
            # Query input
            query = st.text_area(
                "Enter your question:",
                placeholder="e.g., 'Explain the XT300 motor schematic, I need the official approved version'",
                height=100
            )
            
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                top_k = st.slider("Number of results", 1, 10, 5)
            with col2:
                use_generation = st.checkbox("Generate Answer", value=True)
            with col3:
                show_comparison = st.checkbox("Show Comparison", value=True)
            
            if st.button("🔍 Search", type="primary", disabled=not query):
                if query:
                    with st.spinner("Retrieving documents..."):
                        try:
                            # Retrieve with comparison
                            baseline_results, fuzzy_results = retrieve_with_comparison(query, top_k=top_k)
                            
                            # Display results
                            if show_comparison:
                                st.subheader("📊 Ranking Comparison")
                                
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    st.markdown("### 🎯 Vector Ranking (Baseline)")
                                    display_results(baseline_results, show_rules=False)
                                
                                with col2:
                                    st.markdown("### 🧠 Fuzzy Ranking")
                                    display_results(fuzzy_results, show_rules=True)
                            else:
                                st.subheader("🧠 Fuzzy Ranking Results")
                                display_results(fuzzy_results, show_rules=True)
                            
                            # Generate answer if requested
                            if use_generation and fuzzy_results:
                                st.divider()
                                st.subheader("💬 Generated Answer")
                                
                                with st.spinner("Generating answer..."):
                                    try:
                                        response = generate_response(query, fuzzy_results)
                                        
                                        st.markdown(response["response"])
                                        
                                        with st.expander("📚 Sources Used"):
                                            for i, source in enumerate(response["sources"], 1):
                                                st.write(f"**{i}. {source['source']}**")
                                                st.write(f"   - Fuzzy Score: {source['fuzzy_score']:.3f}")
                                                st.write(f"   - Authority: {source['authority']:.2f}")
                                                st.write(f"   - Freshness: {source['freshness']:.2f}")
                                    
                                    except Exception as e:
                                        st.error(f"❌ Generation failed: {e}")
                                        if config.llm_provider == "ollama":
                                            st.info("Make sure Ollama is running: `ollama serve`")
                        
                        except Exception as e:
                            st.error(f"❌ Search failed: {e}")
    
    # Tab 3: About
    with tab3:
        st.header("About Fuzzy RAG")
        
        st.markdown("""
        ### 🎯 What is Fuzzy RAG?
        
        Fuzzy RAG is a Retrieval-Augmented Generation system that combines:
        - **Vector similarity** (semantic search)
        - **Fuzzy logic** (context-aware ranking)
        
        ### 🧠 How it works
        
        1. **Document Ingestion**: Extract text, metadata, and fuzzy attributes
           - Freshness: Based on document date/modification time
           - Authority: Based on source status (official, approved, draft)
           - Complexity: Based on sentence length and technical density
        
        2. **Vector Search**: Find top-50 candidates using semantic similarity
        
        3. **Fuzzy Reranking**: Apply fuzzy rules to rerank results
           - Rule 1: High similarity + High authority → Very high relevance
           - Rule 2: High similarity + High freshness → Very high relevance
           - Rule 3: Medium similarity + High authority + High freshness → High relevance
           - Rule 4: Simple query + Low complexity → Relevance bonus
           - Rule 5: Low similarity → Cap relevance (unless very high authority + freshness)
        
        4. **Generation**: LLM generates answer with cited sources
        
        ### ✨ Key Features
        
        - **Explicable**: See which rules were triggered and why
        - **Context-aware**: Considers authority, freshness, and complexity
        - **Transparent**: Compare vector vs fuzzy ranking side-by-side
        - **Flexible**: Works with mock LLM (testing) or Ollama (production)
        
        ### 🛠️ Built with
        
        - **IBM Bob**: AI coding assistant
        - **Qdrant**: Vector database
        - **sentence-transformers**: Embeddings
        - **Streamlit**: Web UI
        - **Ollama**: Local LLM inference
        
        ### 📖 Documentation
        
        See `README.md` for installation and usage instructions.
        
        ### 🤝 IBM Bob Integration
        
        This project was built with IBM Bob assistance:
        - Custom skills for fuzzy RAG implementation
        - Project rules for code quality and explicability
        - Evaluation metrics and testing guidelines
        
        See `.bob/` directory for skills and rules.
        """)


def display_results(results: List, show_rules: bool = True):
    """
    Display retrieval results.
    
    Args:
        results: List of RetrievalResult objects
        show_rules: Whether to show triggered rules
    """
    for i, result in enumerate(results, 1):
        with st.container():
            # Header with rank and scores
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.markdown(f"**#{i} - {result.source}**")
            with col2:
                st.metric("Vector Score", f"{result.vector_score:.3f}")
            with col3:
                st.metric("Fuzzy Score", f"{result.fuzzy_score:.3f}")
            
            # Attributes
            col1, col2, col3 = st.columns(3)
            with col1:
                st.caption(f"🏛️ Authority: {result.authority:.2f}")
            with col2:
                st.caption(f"📅 Freshness: {result.freshness:.2f}")
            with col3:
                st.caption(f"📊 Complexity: {result.complexity:.2f}")
            
            # Text preview
            text_preview = result.text[:300] + "..." if len(result.text) > 300 else result.text
            st.text(text_preview)
            
            # Triggered rules
            if show_rules and result.triggered_rules:
                with st.expander(f"🔍 Triggered Rules ({len(result.triggered_rules)})"):
                    for rule in result.triggered_rules:
                        st.write(f"**{rule.name}** (activation: {rule.activation:.3f})")
                        st.caption(rule.explanation)
            
            st.divider()


if __name__ == "__main__":
    main()

# Made with Bob
