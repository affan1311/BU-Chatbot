"""
Chroma Vector Database utility
Store and retrieve embeddings using Chroma
"""

import logging
import os
from typing import List, Dict, Optional, Tuple
import chromadb

logger = logging.getLogger(__name__)


class ChromaVectorDB:
    """Manage vector embeddings with Chroma DB"""

    def __init__(
        self,
        collection_name: str = "bahria_university_docs",
        persist_directory: str = "./chroma_data"
    ):
        """
        Initialize Chroma Vector DB
        
        Args:
            collection_name: Name of the collection
            persist_directory: Directory to persist the data
        """
        try:
            logger.info(f"Initializing Chroma DB with collection: {collection_name}")
            
            # Create persist directory if it doesn't exist
            os.makedirs(persist_directory, exist_ok=True)
            
            # Initialize Chroma client with the current persistence API
            self.client = chromadb.PersistentClient(path=persist_directory)
            self.collection_name = collection_name
            self.persist_directory = persist_directory
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.info(f"Chroma DB initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Chroma DB: {str(e)}")
            raise

    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict] = None,
        ids: List[str] = None
    ) -> None:
        """
        Add documents with embeddings to the collection
        
        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries (optional)
            ids: List of document IDs (optional, auto-generated if not provided)
        """
        try:
            if len(documents) != len(embeddings):
                raise ValueError("Number of documents and embeddings must match")

            # Auto-generate IDs if not provided
            if ids is None:
                ids = [f"doc_{i}" for i in range(len(documents))]

            # Default metadata
            if metadatas is None:
                metadatas = [{"source": "document"} for _ in documents]

            logger.info(f"Adding {len(documents)} documents to Chroma collection")
            
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Successfully added {len(documents)} documents")

        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise

    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Dict = None
    ) -> Tuple[List[str], List[float], List[Dict]]:
        """
        Search for similar documents using embedding
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            where: Optional filter conditions
            
        Returns:
            Tuple of (documents, distances, metadatas)
        """
        try:
            logger.debug(f"Searching with n_results={n_results}")
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )
            
            documents = results["documents"][0] if results["documents"] else []
            distances = results["distances"][0] if results["distances"] else []
            metadatas = results["metadatas"][0] if results["metadatas"] else []
            
            logger.info(f"Found {len(documents)} similar documents")
            return documents, distances, metadatas

        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            raise

    def delete_document(self, doc_id: str) -> None:
        """
        Delete a document from the collection
        
        Args:
            doc_id: ID of the document to delete
        """
        try:
            logger.info(f"Deleting document: {doc_id}")
            self.collection.delete(ids=[doc_id])
            logger.info(f"Successfully deleted document")

        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            raise

    def clear_collection(self) -> None:
        """Clear all documents from the collection"""
        try:
            logger.warning("Clearing all documents from collection")
            
            # Get all IDs and delete them
            results = self.collection.get()
            if results["ids"]:
                self.collection.delete(ids=results["ids"])
            
            logger.info("Collection cleared successfully")

        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            raise

    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection"""
        try:
            results = self.collection.get()
            count = len(results["ids"]) if results["ids"] else 0
            
            stats = {
                "collection_name": self.collection_name,
                "document_count": count,
                "persist_directory": self.persist_directory
            }
            
            logger.info(f"Collection stats: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            return {}

    def persist(self) -> None:
        """Persist the collection to disk"""
        try:
            # PersistentClient writes changes to disk automatically.
            logger.info("Chroma persistence handled by PersistentClient")

        except Exception as e:
            logger.error(f"Error persisting collection: {str(e)}")
            raise

    def update_document(
        self,
        doc_id: str,
        document: str,
        embedding: List[float],
        metadata: Dict = None
    ) -> None:
        """
        Update a document in the collection
        
        Args:
            doc_id: ID of the document to update
            document: New document text
            embedding: New embedding vector
            metadata: New metadata (optional)
        """
        try:
            logger.info(f"Updating document: {doc_id}")
            
            if metadata is None:
                metadata = {"source": "document"}
            
            self.collection.update(
                ids=[doc_id],
                documents=[document],
                embeddings=[embedding],
                metadatas=[metadata]
            )
            
            logger.info("Document updated successfully")

        except Exception as e:
            logger.error(f"Error updating document: {str(e)}")
            raise

    def get_document(self, doc_id: str) -> Optional[Dict]:
        """
        Get a specific document by ID
        
        Args:
            doc_id: ID of the document
            
        Returns:
            Document data or None if not found
        """
        try:
            results = self.collection.get(ids=[doc_id])
            
            if results["ids"]:
                return {
                    "id": results["ids"][0],
                    "document": results["documents"][0],
                    "metadata": results["metadatas"][0]
                }
            return None

        except Exception as e:
            logger.error(f"Error getting document: {str(e)}")
            return None
