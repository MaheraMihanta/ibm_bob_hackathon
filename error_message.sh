
AttributeError: module 'torch.utils._pytree' has no attribute 'register_pytree_node'
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/streamlit/runtime/scriptrunner/script_runner.py", line 534, in _run_script
    exec(code, module.__dict__)
File "/shared-docker/ibm_bob_hackathon/app.py", line 29, in <module>
    from src.fuzzy_rag.vector_store import get_vector_store, index_documents
File "/shared-docker/ibm_bob_hackathon/src/fuzzy_rag/vector_store.py", line 29, in <module>
    from .embeddings import get_embedding_generator
File "/shared-docker/ibm_bob_hackathon/src/fuzzy_rag/embeddings.py", line 10, in <module>
    from sentence_transformers import SentenceTransformer
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/sentence_transformers/__init__.py", line 3, in <module>
    from .datasets import SentencesDataset, ParallelSentencesDataset
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/sentence_transformers/datasets/__init__.py", line 3, in <module>
    from .ParallelSentencesDataset import ParallelSentencesDataset
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/sentence_transformers/datasets/ParallelSentencesDataset.py", line 4, in <module>
    from .. import SentenceTransformer
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/sentence_transformers/SentenceTransformer.py", line 11, in <module>
    import transformers
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/transformers/__init__.py", line 27, in <module>
    from . import dependency_versions_check
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/transformers/dependency_versions_check.py", line 16, in <module>
    from .utils.versions import require_version, require_version_core
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/transformers/utils/__init__.py", line 24, in <module>
    from .auto_docstring import (
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/transformers/utils/auto_docstring.py", line 30, in <module>
    from .generic import ModelOutput
File "/shared-docker/ibm_bob_hackathon/.venv/lib/python3.10/site-packages/transformers/utils/generic.py", line 465, in <module>
    _torch_pytree.register_pytree_node(