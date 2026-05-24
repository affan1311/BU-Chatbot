"""
Text chunking utility
Splits long text into manageable chunks with overlap
"""

import logging
import re
from typing import List, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TextChunk:
    """Represents a chunk of text with metadata"""
    content: str
    chunk_id: int
    start_char: int
    end_char: int
    source: str = "document"


class TextChunker:
    """Split text into chunks with configurable overlap"""

    def __init__(
        self,
        chunk_size: int = 1000,
        overlap: int = 200,
        separator: str = "\n\n"
    ):
        """
        Initialize the text chunker
        
        Args:
            chunk_size: Size of each chunk in characters
            overlap: Number of overlapping characters between chunks
            separator: Separator to use for splitting (prefer sentence/paragraph boundaries)
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.separator = separator
        
        if overlap >= chunk_size:
            raise ValueError("Overlap cannot be greater than or equal to chunk_size")

    @staticmethod
    def _is_markdown_heading(line: str) -> bool:
        return bool(re.match(r"^#{1,6}\s+\S", line.strip()))

    @staticmethod
    def _heading_info(line: str) -> Optional[tuple[int, str]]:
        match = re.match(r"^(#{1,6})\s+(\S.*)$", line.strip())
        if not match:
            return None
        return len(match.group(1)), match.group(2).strip()

    @staticmethod
    def _heading_path(headings: List[tuple[int, str]]) -> str:
        return " > ".join(title for _, title in headings)

    def _build_chunk(
        self,
        content_lines: List[str],
        chunk_id: int,
        source: str,
        start_char: int,
        end_char: int,
        headings: List[tuple[int, str]],
    ) -> Optional[TextChunk]:
        content = "\n".join(content_lines).strip()
        if not content:
            return None

        if headings:
            heading_path = self._heading_path(headings)
            content = f"{content}\n\n[Section: {heading_path}]"

        return TextChunk(
            content=content,
            chunk_id=chunk_id,
            start_char=start_char,
            end_char=end_char,
            source=source,
        )

    def chunk_by_markdown_headings(self, text: str, source: str = "document") -> List[TextChunk]:
        """
        Split markdown text into chunks using heading boundaries.

        Each chunk starts at a markdown heading like #, ##, or ### and includes
        the content until the next heading of the same or higher level.
        """
        try:
            logger.info(f"Chunking markdown text of {len(text)} characters by headings")

            lines = text.splitlines()
            chunks: List[TextChunk] = []
            current_lines: List[str] = []
            current_headings: List[tuple[int, str]] = []
            chunk_id = 0
            start_char = 0
            char_cursor = 0

            for line in lines:
                heading_info = self._heading_info(line)

                if heading_info is not None:
                    if current_lines:
                        chunk = self._build_chunk(
                            current_lines,
                            chunk_id,
                            source,
                            start_char,
                            char_cursor,
                            current_headings,
                        )
                        if chunk:
                            chunks.append(chunk)
                            chunk_id += 1

                    level, title = heading_info
                    while current_headings and current_headings[-1][0] >= level:
                        current_headings.pop()
                    current_headings.append((level, title))
                    current_lines = [line]
                    start_char = char_cursor
                else:
                    if not current_lines:
                        start_char = char_cursor
                    current_lines.append(line)

                char_cursor += len(line) + 1

            if current_lines:
                chunk = self._build_chunk(
                    current_lines,
                    chunk_id,
                    source,
                    start_char,
                    len(text),
                    current_headings,
                )
                if chunk:
                    chunks.append(chunk)

            logger.info(f"Created {len(chunks)} markdown heading chunks")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking markdown headings: {str(e)}")
            raise

    def chunk_markdown_aware(self, text: str, source: str = "document") -> List[TextChunk]:
        """
        Prefer markdown heading chunking when headings are present.

        Falls back to sentence-based chunking for plain text.
        """
        if any(self._is_markdown_heading(line) for line in text.splitlines()):
            return self.chunk_by_markdown_headings(text, source=source)

        return self.chunk_by_sentences(text, source=source)

    def chunk_text(self, text: str, source: str = "document") -> List[TextChunk]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to chunk
            source: Source identifier for the text
            
        Returns:
            List of TextChunk objects
        """
        try:
            logger.info(f"Chunking text of {len(text)} characters with size={self.chunk_size}, overlap={self.overlap}")
            
            chunks = []
            start_pos = 0
            chunk_id = 0

            while start_pos < len(text):
                # Calculate end position
                end_pos = min(start_pos + self.chunk_size, len(text))

                # If not at the end, try to break at separator
                if end_pos < len(text):
                    # Look for the last separator before end_pos
                    last_sep = text.rfind(self.separator, start_pos, end_pos)
                    if last_sep > start_pos:
                        end_pos = last_sep + len(self.separator)

                # Extract chunk
                chunk_text = text[start_pos:end_pos].strip()
                
                if chunk_text:  # Only add non-empty chunks
                    chunk = TextChunk(
                        content=chunk_text,
                        chunk_id=chunk_id,
                        start_char=start_pos,
                        end_char=end_pos,
                        source=source
                    )
                    chunks.append(chunk)
                    chunk_id += 1

                # Move start position for next chunk
                start_pos = end_pos - self.overlap

            logger.info(f"Created {len(chunks)} chunks from text")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            raise

    def chunk_by_sentences(self, text: str, source: str = "document") -> List[TextChunk]:
        """
        Split text into chunks by sentences (better for semantic chunking)
        
        Args:
            text: Text to chunk
            source: Source identifier for the text
            
        Returns:
            List of TextChunk objects
        """
        try:
            # Simple sentence splitting on . ! ?
            import re
            
            sentences = re.split(r'(?<=[.!?])\s+', text)
            logger.info(f"Found {len(sentences)} sentences in text")
            
            chunks = []
            current_chunk = ""
            start_pos = 0
            chunk_id = 0

            for sentence in sentences:
                if len(current_chunk) + len(sentence) < self.chunk_size:
                    current_chunk += " " + sentence
                else:
                    if current_chunk.strip():
                        chunk = TextChunk(
                            content=current_chunk.strip(),
                            chunk_id=chunk_id,
                            start_char=start_pos,
                            end_char=start_pos + len(current_chunk),
                            source=source
                        )
                        chunks.append(chunk)
                        chunk_id += 1
                    
                    start_pos += len(current_chunk)
                    current_chunk = sentence

            # Add last chunk
            if current_chunk.strip():
                chunk = TextChunk(
                    content=current_chunk.strip(),
                    chunk_id=chunk_id,
                    start_char=start_pos,
                    end_char=start_pos + len(current_chunk),
                    source=source
                )
                chunks.append(chunk)

            logger.info(f"Created {len(chunks)} chunks from text (sentence-based)")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking by sentences: {str(e)}")
            raise

    @staticmethod
    def get_chunk_stats(chunks: List[TextChunk]) -> dict:
        """
        Get statistics about the chunks
        
        Args:
            chunks: List of chunks
            
        Returns:
            Dictionary with statistics
        """
        if not chunks:
            return {}

        total_chars = sum(len(chunk.content) for chunk in chunks)
        avg_length = total_chars / len(chunks)

        return {
            "total_chunks": len(chunks),
            "total_characters": total_chars,
            "average_chunk_size": avg_length,
            "min_chunk_size": min(len(chunk.content) for chunk in chunks),
            "max_chunk_size": max(len(chunk.content) for chunk in chunks),
        }
