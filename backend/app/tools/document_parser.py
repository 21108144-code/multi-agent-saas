"""
Document Parser Tool - Parse PDFs, HTML, CSV files
Free local processing
"""

from typing import Dict, Any, List, Optional
from bs4 import BeautifulSoup
import pandas as pd
from PyPDF2 import PdfReader
import io
import asyncio


class DocumentParserTool:
    """
    Document parsing tool for extracting text from various formats.
    Supports PDF, HTML, CSV files.
    """
    
    async def parse_pdf(
        self,
        content: bytes,
        max_pages: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Parse PDF file and extract text.
        
        Args:
            content: PDF file bytes
            max_pages: Maximum pages to parse
            
        Returns:
            Extracted text and metadata
        """
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._parse_pdf_sync(content, max_pages)
            )
            return result
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "error": str(e),
                "pages": 0,
            }
    
    def _parse_pdf_sync(
        self,
        content: bytes,
        max_pages: Optional[int],
    ) -> Dict[str, Any]:
        """Synchronous PDF parsing"""
        reader = PdfReader(io.BytesIO(content))
        
        pages_to_read = len(reader.pages)
        if max_pages:
            pages_to_read = min(pages_to_read, max_pages)
        
        text_parts = []
        for i in range(pages_to_read):
            page = reader.pages[i]
            text = page.extract_text()
            if text:
                text_parts.append(f"--- Page {i + 1} ---\n{text}")
        
        return {
            "success": True,
            "text": "\n\n".join(text_parts),
            "pages": pages_to_read,
            "total_pages": len(reader.pages),
        }
    
    async def parse_html(
        self,
        content: str,
        extract_links: bool = False,
    ) -> Dict[str, Any]:
        """
        Parse HTML and extract text content.
        
        Args:
            content: HTML string
            extract_links: Whether to extract links
            
        Returns:
            Extracted text and metadata
        """
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._parse_html_sync(content, extract_links)
            )
            return result
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "error": str(e),
            }
    
    def _parse_html_sync(
        self,
        content: str,
        extract_links: bool,
    ) -> Dict[str, Any]:
        """Synchronous HTML parsing"""
        soup = BeautifulSoup(content, "html.parser")
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text
        text = soup.get_text(separator="\n", strip=True)
        
        # Get title
        title = soup.title.string if soup.title else ""
        
        # Get links if requested
        links = []
        if extract_links:
            for link in soup.find_all("a", href=True):
                links.append({
                    "text": link.get_text(strip=True),
                    "href": link["href"],
                })
        
        return {
            "success": True,
            "text": text,
            "title": title,
            "links": links if extract_links else None,
        }
    
    async def parse_csv(
        self,
        content: bytes,
        max_rows: Optional[int] = 1000,
    ) -> Dict[str, Any]:
        """
        Parse CSV file and extract data.
        
        Args:
            content: CSV file bytes
            max_rows: Maximum rows to read
            
        Returns:
            Parsed data and summary
        """
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._parse_csv_sync(content, max_rows)
            )
            return result
        except Exception as e:
            return {
                "success": False,
                "data": [],
                "error": str(e),
            }
    
    def _parse_csv_sync(
        self,
        content: bytes,
        max_rows: Optional[int],
    ) -> Dict[str, Any]:
        """Synchronous CSV parsing"""
        df = pd.read_csv(io.BytesIO(content), nrows=max_rows)
        
        return {
            "success": True,
            "data": df.to_dict(orient="records"),
            "columns": list(df.columns),
            "rows": len(df),
            "summary": {
                "shape": df.shape,
                "dtypes": df.dtypes.astype(str).to_dict(),
                "null_counts": df.isnull().sum().to_dict(),
            },
        }
    
    async def summarize_document(
        self,
        text: str,
        max_length: int = 500,
    ) -> str:
        """
        Create a simple extractive summary of text.
        
        Args:
            text: Text to summarize
            max_length: Maximum summary length
            
        Returns:
            Summary text
        """
        # Simple extractive summary - take first sentences up to max_length
        sentences = text.replace("\n", " ").split(". ")
        summary_parts = []
        current_length = 0
        
        for sentence in sentences:
            if current_length + len(sentence) > max_length:
                break
            summary_parts.append(sentence.strip())
            current_length += len(sentence) + 2
        
        return ". ".join(summary_parts) + "." if summary_parts else text[:max_length]
