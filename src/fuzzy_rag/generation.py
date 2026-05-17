"""
Generation module for Fuzzy RAG.

This module implements:
- LLM integration (mock, Ollama, OpenAI-compatible)
- Prompt construction with fuzzy context
- Response generation with citations
"""

from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import requests
from loguru import logger

from .config import config
from .retrieval import RetrievalResult


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int, temperature: float) -> str:
        """Generate response from prompt."""
        pass


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing without GPU."""
    
    def generate(self, prompt: str, max_tokens: int, temperature: float) -> str:
        """
        Generate mock response.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens (ignored)
            temperature: Temperature (ignored)
        
        Returns:
            Mock response
        """
        logger.info("Using MockLLMProvider (no actual LLM)")
        
        # Extract context from prompt
        if "Context:" in prompt and "Question:" in prompt:
            context_start = prompt.find("Context:") + len("Context:")
            context_end = prompt.find("Question:")
            context = prompt[context_start:context_end].strip()
            
            question_start = prompt.find("Question:") + len("Question:")
            question = prompt[question_start:].strip()
            
            # Generate simple mock response
            response = (
                f"Based on the provided context, here's a summary:\n\n"
                f"The documents discuss relevant information related to your question. "
                f"The most authoritative and recent sources indicate that this topic "
                f"requires careful consideration.\n\n"
                f"**Sources:**\n"
                f"- Document 1 (authority: high, freshness: recent)\n"
                f"- Document 2 (authority: medium, freshness: moderate)\n\n"
                f"**Note:** This is a mock response. Install and configure a real LLM "
                f"(Ollama or OpenAI-compatible) for actual generation."
            )
        else:
            response = (
                "Mock LLM response. Please configure a real LLM provider "
                "(Ollama or OpenAI-compatible) for actual generation."
            )
        
        return response


class OllamaProvider(LLMProvider):
    """Ollama LLM provider for local inference."""
    
    def __init__(self, base_url: str, model: str):
        """
        Initialize Ollama provider.
        
        Args:
            base_url: Ollama API base URL
            model: Model name (e.g., "llama2:7b")
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        logger.info(f"OllamaProvider initialized: {base_url}, model={model}")
    
    def generate(self, prompt: str, max_tokens: int, temperature: float) -> str:
        """
        Generate response using Ollama.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens
            temperature: Temperature
        
        Returns:
            Generated response
        """
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        try:
            logger.debug(f"Sending request to Ollama: {url}")
            response = requests.post(
                url,
                json=payload,
                timeout=config.llm_timeout
            )
            response.raise_for_status()
            
            result = response.json()
            generated_text = result.get("response", "")
            
            logger.debug(f"Generated {len(generated_text)} characters")
            return generated_text
            
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Ollama generation: {e}")
            raise


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI-compatible API provider."""
    
    def __init__(self, base_url: str, model: str, api_key: Optional[str] = None):
        """
        Initialize OpenAI-compatible provider.
        
        Args:
            base_url: API base URL
            model: Model name
            api_key: Optional API key
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        logger.info(f"OpenAICompatibleProvider initialized: {base_url}, model={model}")
    
    def generate(self, prompt: str, max_tokens: int, temperature: float) -> str:
        """
        Generate response using OpenAI-compatible API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens
            temperature: Temperature
        
        Returns:
            Generated response
        """
        url = f"{self.base_url}/v1/completions"
        
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        
        try:
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=config.llm_timeout
            )
            response.raise_for_status()
            
            result = response.json()
            generated_text = result["choices"][0]["text"]
            
            return generated_text
            
        except Exception as e:
            logger.error(f"OpenAI-compatible API request failed: {e}")
            raise


class VLLMProvider(LLMProvider):
    """vLLM provider for AMD MI300 GPU inference."""
    
    def __init__(self, model: str):
        """
        Initialize vLLM provider.
        
        Args:
            model: Model name (e.g., "Qwen/Qwen3-4B-Instruct-2507")
        """
        try:
            from vllm import LLM, SamplingParams
            self.LLM = LLM
            self.SamplingParams = SamplingParams
        except ImportError:
            logger.error("vLLM not installed. Install with: pip install vllm")
            raise
        
        self.model_name = model
        logger.info(f"Loading vLLM model: {model}")
        self.llm = self.LLM(model=model)
        logger.info(f"vLLM model loaded successfully")
    
    def generate(self, prompt: str, max_tokens: int, temperature: float) -> str:
        """
        Generate response using vLLM.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens
            temperature: Temperature
        
        Returns:
            Generated response
        """
        try:
            sampling_params = self.SamplingParams(
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=0.9,
            )
            
            logger.debug(f"Generating with vLLM (max_tokens={max_tokens}, temp={temperature})")
            outputs = self.llm.generate([prompt], sampling_params)
            
            # Extract generated text
            generated_text = outputs[0].outputs[0].text
            
            logger.debug(f"Generated {len(generated_text)} characters")
            return generated_text
            
        except Exception as e:
            logger.error(f"vLLM generation failed: {e}")
            raise


class Generator:
    """
    Generator for RAG responses with fuzzy context.
    """
    
    def __init__(self, provider: Optional[LLMProvider] = None):
        """
        Initialize generator.
        
        Args:
            provider: LLM provider (default from config)
        """
        if provider is None:
            # Create provider based on config
            if config.llm_provider == "mock":
                self.provider = MockLLMProvider()
            elif config.llm_provider == "vllm":
                self.provider = VLLMProvider(model=config.llm_model)
            elif config.llm_provider == "ollama":
                self.provider = OllamaProvider(
                    base_url=config.llm_base_url,
                    model=config.llm_model
                )
            elif config.llm_provider == "openai":
                self.provider = OpenAICompatibleProvider(
                    base_url=config.llm_base_url,
                    model=config.llm_model,
                    api_key=None  # Should be set via env
                )
            else:
                logger.warning(f"Unknown provider {config.llm_provider}, using mock")
                self.provider = MockLLMProvider()
        else:
            self.provider = provider
        
        logger.info(f"Generator initialized with {type(self.provider).__name__}")
    
    def build_prompt(
        self,
        query: str,
        results: List[RetrievalResult],
        include_metadata: bool = None
    ) -> str:
        """
        Build prompt with retrieved context and fuzzy metadata.
        
        Args:
            query: User query
            results: Retrieved results
            include_metadata: Include fuzzy scores (default from config)
        
        Returns:
            Formatted prompt
        """
        include_metadata = include_metadata if include_metadata is not None else config.include_metadata_in_prompt
        
        # Build context from results
        context_parts = []
        for i, result in enumerate(results[:config.max_context_docs], 1):
            context_part = f"[Document {i}]\n"
            context_part += f"Source: {result.source}\n"
            
            if include_metadata:
                context_part += f"Authority: {result.authority:.2f}, "
                context_part += f"Freshness: {result.freshness:.2f}, "
                context_part += f"Complexity: {result.complexity:.2f}\n"
                context_part += f"Fuzzy Score: {result.fuzzy_score:.3f}\n"
            
            context_part += f"\n{result.text}\n"
            context_parts.append(context_part)
        
        context = "\n---\n".join(context_parts)
        
        # Build prompt
        prompt = f"""You are a helpful assistant that answers questions based on provided context.

Context:
{context}

Question: {query}

Instructions:
- Answer the question based ONLY on the provided context
- Cite sources by referring to [Document N]
- If the context doesn't contain enough information, say so clearly
- Consider the authority and freshness scores when weighing information
- Be concise but complete

Answer:"""
        
        return prompt
    
    def generate(
        self,
        query: str,
        results: List[RetrievalResult],
        include_metadata: bool = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate response for query with retrieved context.
        
        Args:
            query: User query
            results: Retrieved results
            include_metadata: Include fuzzy metadata in prompt
            max_tokens: Maximum tokens (default from config)
            temperature: Temperature (default from config)
        
        Returns:
            Dictionary with response, prompt, and metadata
        """
        max_tokens = max_tokens or config.llm_max_tokens
        temperature = temperature or config.llm_temperature
        
        logger.info(f"Generating response for query: {query[:100]}...")
        
        # Build prompt
        prompt = self.build_prompt(query, results, include_metadata)
        
        # Generate response
        try:
            response_text = self.provider.generate(
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            logger.info(f"Generated response ({len(response_text)} chars)")
            
            return {
                "query": query,
                "response": response_text,
                "prompt": prompt,
                "sources": [
                    {
                        "source": r.source,
                        "chunk_id": r.chunk_id,
                        "fuzzy_score": r.fuzzy_score,
                        "authority": r.authority,
                        "freshness": r.freshness,
                    }
                    for r in results[:config.max_context_docs]
                ],
                "num_sources": len(results[:config.max_context_docs]),
            }
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            raise


# Global generator instance
_generator: Optional[Generator] = None


def get_generator() -> Generator:
    """
    Get or create global generator instance.
    
    Returns:
        Generator instance
    """
    global _generator
    
    if _generator is None:
        _generator = Generator()
    
    return _generator


def generate_response(
    query: str,
    results: List[RetrievalResult],
    include_metadata: bool = None
) -> Dict[str, Any]:
    """
    Convenience function to generate response.
    
    Args:
        query: User query
        results: Retrieved results
        include_metadata: Include fuzzy metadata
    
    Returns:
        Response dictionary
    """
    generator = get_generator()
    return generator.generate(query, results, include_metadata)

# Made with Bob
