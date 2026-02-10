"""Embedding generation functionality for the Vista."""

from typing import List
import logging
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Converts text chunks into vector embeddings using sentence-transformers or Gemini API."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", api_key: str = None):
        """Initialize with embedding model.
        
        Args:
            model_name: Name of the embedding model
            api_key: API key for cloud providers (required for Gemini)
            
        Raises:
            Exception: If model fails to load
        """
        self.model_name = model_name
        self.api_key = api_key
        self.is_gemini = "gemini" in model_name.lower()
        
        try:
            logger.info(f"Loading embedding model: {model_name}")
            
            if self.is_gemini:
                if not api_key:
                    raise ValueError("API key is required for Gemini embeddings")
                
                from google import genai
                self.client = genai.Client(api_key=api_key)
                logger.info(f"Initialized Gemini embedding client with model: {model_name}")
            else:
                self.model = SentenceTransformer(model_name)
                logger.info(f"Successfully loaded local embedding model: {model_name}")
                
        except Exception as e:
            logger.error(f"Failed to load embedding model {model_name}: {e}")
            raise
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding vector for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
            
        Raises:
            Exception: If embedding generation fails
        """
        try:
            if self.is_gemini:
                result = self.client.models.embed_content(
                    model=self.model_name,
                    contents=text
                )
                return result.embeddings[0].values
            else:
                # Generate embedding and convert to list
                embedding = self.model.encode(text, convert_to_numpy=True)
                return embedding.tolist()
        except Exception as e:
            logger.error(f"Failed to generate embedding for text: {e}")
            raise
    
    def generate_batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts efficiently.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
            
        Raises:
            Exception: If batch embedding generation fails
        """
        if not texts:
            return []
        
        try:
            if self.is_gemini:
                # Gemini batch support
                # Note: google-genai SDK might handle lists in embed_content differently or limits might apply
                # Doing sequential for updated SDK or standard loop if batch not directly supported as expected list
                # For safety and memory, simple loop or batching logic
                
                # Check SDK documentation for batch support. genai.Client.models.embed_content documentation suggests 'contents' can be list?
                # Actually, safest is to use batch loop to avoid limits
                batch_size = 100
                all_embeddings = []
                
                for i in range(0, len(texts), batch_size):
                    batch_texts = texts[i:i + batch_size]
                    result = self.client.models.embed_content(
                        model=self.model_name,
                        contents=batch_texts
                    )
                    # result.embeddings is a list of ContentEmbedding objects
                    batch_embeddings = [e.values for e in result.embeddings]
                    all_embeddings.extend(batch_embeddings)
                    
                return all_embeddings
            else:
                # Local model batch
                embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
                return [embedding.tolist() for embedding in embeddings]
        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {e}")
            raise
