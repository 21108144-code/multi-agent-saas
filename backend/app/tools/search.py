"""
DuckDuckGo Search Tool - Free web search
No API key required
"""

from typing import List, Dict, Any
from duckduckgo_search import DDGS
import asyncio
import time


class DuckDuckGoSearchTool:
    """
    Web search tool using DuckDuckGo.
    Free, no API key required, respects privacy.
    """
    
    def __init__(self):
        self._ddgs = None
        self._last_search_time = 0
        self._min_interval = 1.0  # Minimum seconds between searches
    
    def _get_ddgs(self):
        """Get or create DDGS instance"""
        if self._ddgs is None:
            self._ddgs = DDGS()
        return self._ddgs
    
    async def search(
        self,
        query: str,
        max_results: int = 5,
        region: str = "wt-wt",  # Worldwide
        retries: int = 2,
    ) -> List[Dict[str, Any]]:
        """
        Search the web using DuckDuckGo.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            region: Region code for results
            retries: Number of retry attempts
            
        Returns:
            List of search results with title, url, snippet
        """
        last_error = None
        
        for attempt in range(retries + 1):
            try:
                # Rate limiting - wait if needed
                current_time = time.time()
                time_since_last = current_time - self._last_search_time
                if time_since_last < self._min_interval:
                    await asyncio.sleep(self._min_interval - time_since_last)
                
                # Run synchronous search in executor
                loop = asyncio.get_event_loop()
                
                def do_search():
                    ddgs = self._get_ddgs()
                    return list(ddgs.text(query, max_results=max_results, region=region))
                
                results = await loop.run_in_executor(None, do_search)
                self._last_search_time = time.time()
                
                # Format results
                formatted = []
                for result in results:
                    formatted.append({
                        "title": result.get("title", "No title"),
                        "url": result.get("href", result.get("link", "")),
                        "snippet": result.get("body", result.get("snippet", "")),
                    })
                
                return formatted
                
            except Exception as e:
                last_error = e
                # Reset DDGS instance on error
                self._ddgs = None
                if attempt < retries:
                    await asyncio.sleep(1.0 * (attempt + 1))  # Exponential backoff
                    continue
        
        # All retries failed - return empty list
        return []
    
    async def news(
        self,
        query: str,
        max_results: int = 5,
    ) -> List[Dict[str, Any]]:
        """Search for news articles"""
        try:
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: list(self.ddgs.news(query, max_results=max_results))
            )
            
            formatted = []
            for result in results:
                formatted.append({
                    "title": result.get("title", "No title"),
                    "url": result.get("url", ""),
                    "snippet": result.get("body", ""),
                    "date": result.get("date", ""),
                    "source": result.get("source", ""),
                })
            
            return formatted
            
        except Exception as e:
            return [{
                "title": "News Search Error",
                "url": "",
                "snippet": f"News search failed: {str(e)}",
            }]
