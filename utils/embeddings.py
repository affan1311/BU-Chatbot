"""
Embeddings utility
Generate embeddings for text using fastembed
"""

import logging
from typing import List
import numpy as np
from fastembed import TextEmbedding

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Generate embeddings using FastEmbed"""

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        """
        Initialize embedding generator
        
        Args:
            model_name: Model to use for embeddings (default: lightweight BGE model)
        """
        try:
            logger.info(f"Loading embedding model: {model_name}")
            self.embedding_model = TextEmbedding(model_name=model_name)
            self.model_name = model_name
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading embedding model: {str(e)}")
            raise

    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list
        """
        try:
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")

            # Generate embedding
            embeddings = list(self.embedding_model.embed(text))
            
            # Return first (and only) embedding
            embedding = embeddings[0].tolist() if len(embeddings) > 0 else None
            
            if embedding is None:
                raise ValueError("Failed to generate embedding")
            
            logger.debug(f"Generated embedding of dimension {len(embedding)}")
            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        try:
            if not texts:
                raise ValueError("Texts list cannot be empty")

            logger.info(f"Generating embeddings for {len(texts)} texts")
            
            # Filter out empty texts
            valid_texts = [t for t in texts if t and t.strip()]
            
            if not valid_texts:
                raise ValueError("All texts are empty")

            # Generate embeddings
            embeddings = list(self.embedding_model.embed(valid_texts))
            
            # Convert to list format
            embedding_vectors = [emb.tolist() for emb in embeddings]
            
            logger.info(f"Successfully generated {len(embedding_vectors)} embeddings")
            return embedding_vectors

        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise

    def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 32
    ) -> List[List[float]]:
        """
        Generate embeddings for texts in batches
        
        Args:
            texts: List of texts to embed
            batch_size: Size of each batch
            
        Returns:
            List of embedding vectors
        """
        try:
            logger.info(f"Generating embeddings in batches of {batch_size}")
            
            all_embeddings = []
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                batch_embeddings = self.embed_texts(batch)
                all_embeddings.extend(batch_embeddings)
                
                logger.debug(f"Processed batch {i // batch_size + 1}")

            logger.info(f"Successfully generated {len(all_embeddings)} embeddings in batches")
            return all_embeddings

        except Exception as e:
            logger.error(f"Error in batch embedding: {str(e)}")
            raise

    @staticmethod
    def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Cosine similarity score (0-1)
        """
        try:
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            
            dot_product = np.dot(vec1, vec2)
            magnitude1 = np.linalg.norm(vec1)
            magnitude2 = np.linalg.norm(vec2)
            
            if magnitude1 == 0 or magnitude2 == 0:
                return 0.0
            
            similarity = dot_product / (magnitude1 * magnitude2)
            return float(similarity)

        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {str(e)}")
            return 0.0

    def get_model_info(self) -> dict:
        """Get information about the embedding model"""
        try:
            return {
                "model_name": self.model_name,
                "model_class": self.__class__.__name__,
                "status": "loaded"
            }
        except Exception as e:
            logger.error(f"Error getting model info: {str(e)}")
            return {}
