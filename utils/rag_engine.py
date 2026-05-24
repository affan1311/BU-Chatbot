"""
RAG Engine utility
Orchestrates the RAG pipeline: embedding, vector DB, and retrieval
"""

import logging
from typing import List, Dict, Tuple, Optional
from utils.embeddings import EmbeddingGenerator
from utils.vector_db import ChromaVectorDB
from utils.text_chunker import TextChunker, TextChunk
from utils.pdf_processor import PDFProcessor

logger = logging.getLogger(__name__)


class RAGEngine:
    """Complete RAG pipeline engine"""

    def __init__(
        self,
        collection_name: str = "bahria_university_docs",
        persist_directory: str = "./chroma_data",
        embedding_model: str = "BAAI/bge-small-en-v1.5",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """
        Initialize RAG Engine
        
        Args:
            collection_name: Chroma collection name
            persist_directory: Directory for persistent storage
            embedding_model: Model for embeddings
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        try:
            logger.info("Initializing RAG Engine")
            
            # Initialize components
            self.embedding_gen = EmbeddingGenerator(model_name=embedding_model)
            self.vector_db = ChromaVectorDB(
                collection_name=collection_name,
                persist_directory=persist_directory
            )
            self.chunker = TextChunker(
                chunk_size=chunk_size,
                overlap=chunk_overlap
            )
            self.pdf_processor = PDFProcessor()
            
            logger.info("RAG Engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing RAG Engine: {str(e)}")
            raise

    def ingest_pdf(self, pdf_path: str) -> Dict:
        """
        Complete PDF ingestion pipeline
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with ingestion stats
        """
        try:
            logger.info(f"Starting PDF ingestion: {pdf_path}")
            
            # Step 1: Convert PDF to markdown
            markdown_text = self.pdf_processor.process_pdf_file(pdf_path)
            logger.info(f"PDF converted to markdown: {len(markdown_text)} characters")

            # Persist the markdown to disk for inspection
            try:
                from pathlib import Path
                pdf_name = Path(pdf_path).stem
                md_dir = Path("data/markdowns")
                md_dir.mkdir(parents=True, exist_ok=True)
                md_path = md_dir / f"{pdf_name}.md"
                self.pdf_processor.save_markdown(markdown_text, str(md_path))
                logger.info(f"Saved markdown to: {md_path}")
            except Exception as e:
                logger.warning(f"Failed to save markdown file: {e}")
            
            # Step 2: Chunk the text
            chunks = self.chunker.chunk_markdown_aware(markdown_text, source=pdf_path)
            logger.info(f"Text chunked into {len(chunks)} chunks")
            
            # Step 3: Generate embeddings
            chunk_texts = [chunk.content for chunk in chunks]
            embeddings = self.embedding_gen.embed_batch(chunk_texts)
            logger.info(f"Generated {len(embeddings)} embeddings")
            
            # Step 4: Store in vector DB
            chunk_ids = [f"{pdf_path.split('/')[-1]}_{chunk.chunk_id}" for chunk in chunks]
            metadatas = [
                {
                    "chunk_id": chunk.chunk_id,
                    "source": pdf_path,
                    "start_char": chunk.start_char,
                    "end_char": chunk.end_char
                }
                for chunk in chunks
            ]
            
            self.vector_db.add_documents(
                documents=chunk_texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            stats = {
                "pdf_path": pdf_path,
                "total_text_length": len(markdown_text),
                "total_chunks": len(chunks),
                "chunk_stats": TextChunker.get_chunk_stats(chunks),
                "stored_embeddings": len(embeddings)
            }
            
            logger.info(f"PDF ingestion completed: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error ingesting PDF: {str(e)}")
            raise

    def ingest_text(self, text: str, source: str = "document") -> Dict:
        """
        Ingest raw text into the RAG system
        
        Args:
            text: Text to ingest
            source: Source identifier
            
        Returns:
            Dictionary with ingestion stats
        """
        try:
            logger.info(f"Starting text ingestion from: {source}")
            
            # Step 1: Chunk the text
            chunks = self.chunker.chunk_markdown_aware(text, source=source)
            logger.info(f"Text chunked into {len(chunks)} chunks")
            
            # Step 2: Generate embeddings
            chunk_texts = [chunk.content for chunk in chunks]
            embeddings = self.embedding_gen.embed_batch(chunk_texts)
            
            # Step 3: Store in vector DB
            chunk_ids = [f"{source}_{chunk.chunk_id}" for chunk in chunks]
            metadatas = [
                {
                    "chunk_id": chunk.chunk_id,
                    "source": source,
                    "start_char": chunk.start_char,
                    "end_char": chunk.end_char
                }
                for chunk in chunks
            ]
            
            self.vector_db.add_documents(
                documents=chunk_texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            stats = {
                "source": source,
                "total_text_length": len(text),
                "total_chunks": len(chunks),
                "stored_embeddings": len(embeddings)
            }
            
            logger.info(f"Text ingestion completed: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error ingesting text: {str(e)}")
            raise

    def retrieve(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Retrieve relevant documents for a query
        
        Args:
            query: Query text
            n_results: Number of results to return
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            logger.info(f"Retrieving documents for query: {query[:50]}...")
            
            # Generate query embedding
            query_embedding = self.embedding_gen.embed_text(query)
            
            # Search in vector DB
            documents, distances, metadatas = self.vector_db.search(
                query_embedding=query_embedding,
                n_results=n_results
            )
            
            # Format results
            results = []
            for doc, distance, metadata in zip(documents, distances, metadatas):
                results.append({
                    "content": doc,
                    "similarity_score": 1 - distance,  # Convert distance to similarity
                    "metadata": metadata
                })
            
            logger.info(f"Retrieved {len(results)} documents")
            return results

        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            raise

    def get_stats(self) -> Dict:
        """Get statistics about the RAG system"""
        try:
            db_stats = self.vector_db.get_collection_stats()
            model_info = self.embedding_gen.get_model_info()
            
            stats = {
                "database": db_stats,
                "embedding_model": model_info,
                "chunker_config": {
                    "chunk_size": self.chunker.chunk_size,
                    "overlap": self.chunker.overlap
                }
            }
            
            return stats

        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {}

    def clear(self) -> None:
        """Clear all data from the system"""
        try:
            logger.warning("Clearing RAG system")
            self.vector_db.clear_collection()
            logger.info("RAG system cleared")

        except Exception as e:
            logger.error(f"Error clearing system: {str(e)}")
            raise
