"""
PDF to Markdown conversion utility
Converts PDF files to markdown format for processing
"""

import PyPDF2
import logging
from typing import List
from pathlib import Path

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Process PDF files and convert to markdown"""

    @staticmethod
    def extract_text_from_pdf(pdf_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text from the PDF
        """
        try:
            pdf_path = Path(pdf_path)
            if not pdf_path.exists():
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")

            text = ""
            with open(pdf_path, "rb") as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                num_pages = len(pdf_reader.pages)
                
                logger.info(f"Processing PDF with {num_pages} pages: {pdf_path.name}")
                
                for page_num in range(num_pages):
                    page = pdf_reader.pages[page_num]
                    text += f"\n--- Page {page_num + 1} ---\n"
                    text += page.extract_text()

            logger.info(f"Successfully extracted {len(text)} characters from PDF")
            return text

        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise

    @staticmethod
    def convert_to_markdown(text: str) -> str:
        """
        Convert extracted text to markdown format
        
        Args:
            text: Raw text from PDF
            
        Returns:
            Markdown formatted text
        """
        try:
            # Basic markdown formatting
            markdown_text = text

            # Convert "Page X" markers to markdown headers
            markdown_text = markdown_text.replace("--- Page ", "## Page ")
            markdown_text = markdown_text.replace(" ---", "")

            # Clean up multiple line breaks
            while "\n\n\n" in markdown_text:
                markdown_text = markdown_text.replace("\n\n\n", "\n\n")

            logger.info("Successfully converted text to markdown format")
            return markdown_text

        except Exception as e:
            logger.error(f"Error converting to markdown: {str(e)}")
            raise

    @staticmethod
    def process_pdf_file(pdf_path: str) -> str:
        """
        Complete pipeline: Extract text and convert to markdown
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Markdown formatted text
        """
        logger.info(f"Starting PDF processing for: {pdf_path}")
        
        # Extract text
        raw_text = PDFProcessor.extract_text_from_pdf(pdf_path)
        
        # Convert to markdown
        markdown_text = PDFProcessor.convert_to_markdown(raw_text)
        
        logger.info("PDF processing completed successfully")
        return markdown_text

    @staticmethod
    def save_markdown(markdown_text: str, output_path: str) -> None:
        """
        Save markdown text to file
        
        Args:
            markdown_text: Markdown formatted text
            output_path: Path where to save the markdown file
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(markdown_text)
            
            logger.info(f"Markdown saved to: {output_path}")

        except Exception as e:
            logger.error(f"Error saving markdown: {str(e)}")
            raise
