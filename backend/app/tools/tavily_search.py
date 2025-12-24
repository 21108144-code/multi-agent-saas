"""
Tavily Search Tool - AI-optimized web search
Designed specifically for AI agents and LLMs
"""

from typing import List, Dict, Any
import aiohttp
import asyncio


class TavilySearchTool:
    """
    Web search tool using Tavily API.
    Optimized for AI agents with better relevance and content extraction.
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.tavily.com"
    
    async def search(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",  # "basic" or "advanced"
        include_answer: bool = True,
        include_raw_content: bool = False,
    ) -> Dict[str, Any]:
        """
        Search the web using Tavily API.
        
        Args:
            query: Search query
            max_results: Maximum number of results (1-10)
            search_depth: "basic" for fast, "advanced" for comprehensive
            include_answer: Include AI-generated answer
            include_raw_content: Include full page content
            
        Returns:
            Dict with answer and search results
        """
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "api_key": self.api_key,
                    "query": query,
                    "max_results": min(max_results, 10),
                    "search_depth": search_depth,
                    "include_answer": include_answer,
                    "include_raw_content": include_raw_content,
                }
                
                async with session.post(
                    f"{self.base_url}/search",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._format_response(data)
                    else:
                        error_text = await response.text()
                        print(f"Tavily API error: {response.status} - {error_text}")
                        return {
                            "answer": None,
                            "results": [],
                            "error": f"API error: {response.status}"
                        }
                        
        except Exception as e:
            print(f"Tavily search error: {e}")
            return {
                "answer": None,
                "results": [],
                "error": str(e)
            }
    
    def _format_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Format Tavily response for use by agents"""
        results = []
        
        for result in data.get("results", []):
            results.append({
                "title": result.get("title", "No title"),
                "url": result.get("url", ""),
                "snippet": result.get("content", ""),
                "score": result.get("score", 0),
            })
        
        return {
            "answer": data.get("answer"),  # AI-generated answer from Tavily
            "results": results,
            "query": data.get("query", ""),
        }
    
    async def get_search_context(
        self,
        query: str,
        max_results: int = 5,
    ) -> str:
        """
        Get search results formatted as context string for LLM.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            Formatted string with search results
        """
        response = await self.search(query, max_results=max_results)
        
        context_parts = []
        
        # Include Tavily's AI answer if available
        if response.get("answer"):
            context_parts.append(f"AI Summary: {response['answer']}\n")
        
        # Include individual results
        for i, result in enumerate(response.get("results", []), 1):
            context_parts.append(
                f"[{i}] {result['title']}\n"
                f"URL: {result['url']}\n"
                f"Content: {result['snippet']}\n"
            )
        
        return "\n".join(context_parts) if context_parts else "No search results found."


# Create singleton instance
_tavily_tool = None

def get_tavily_tool(api_key: str = None) -> TavilySearchTool:
    """Get or create Tavily search tool instance"""
    global _tavily_tool
    if _tavily_tool is None:
        if api_key is None:
            from app.config import settings
            api_key = settings.TAVILY_API_KEY
        _tavily_tool = TavilySearchTool(api_key)
    return _tavily_tool
