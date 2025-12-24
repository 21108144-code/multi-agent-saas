"""
Wikipedia Tool - Free knowledge base access
No API key required
"""

from typing import List, Dict, Any, Optional
import wikipedia
import asyncio


class WikipediaTool:
    """
    Wikipedia access tool for knowledge retrieval.
    Free, no API key required.
    """
    
    def __init__(self, language: str = "en"):
        """Initialize with specified language"""
        wikipedia.set_lang(language)
    
    async def search(
        self,
        query: str,
        max_results: int = 3,
    ) -> List[Dict[str, Any]]:
        """
        Search Wikipedia for articles matching the query.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of article summaries
        """
        try:
            loop = asyncio.get_event_loop()
            
            # Search for matching pages
            titles = await loop.run_in_executor(
                None,
                lambda: wikipedia.search(query, results=max_results)
            )
            
            results = []
            for title in titles:
                try:
                    # Get page summary
                    summary = await loop.run_in_executor(
                        None,
                        lambda t=title: wikipedia.summary(t, sentences=3)
                    )
                    
                    # Get page URL
                    page = await loop.run_in_executor(
                        None,
                        lambda t=title: wikipedia.page(t, auto_suggest=False)
                    )
                    
                    results.append({
                        "title": title,
                        "summary": summary,
                        "url": page.url,
                        "type": "wikipedia",
                    })
                except (wikipedia.DisambiguationError, wikipedia.PageError):
                    # Skip ambiguous or missing pages
                    continue
            
            return results
            
        except Exception as e:
            return [{
                "title": "Wikipedia Error",
                "summary": f"Wikipedia search failed: {str(e)}",
                "url": "",
                "type": "wikipedia",
            }]
    
    async def get_page(
        self,
        title: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Get full Wikipedia page content.
        
        Args:
            title: Page title
            
        Returns:
            Page content or None if not found
        """
        try:
            loop = asyncio.get_event_loop()
            
            page = await loop.run_in_executor(
                None,
                lambda: wikipedia.page(title, auto_suggest=True)
            )
            
            return {
                "title": page.title,
                "content": page.content,
                "summary": page.summary,
                "url": page.url,
                "categories": page.categories,
                "links": page.links[:20],  # Limit links
            }
            
        except wikipedia.DisambiguationError as e:
            return {
                "title": title,
                "content": "",
                "summary": f"Disambiguation page. Options: {', '.join(e.options[:5])}",
                "url": "",
                "categories": [],
                "links": [],
            }
        except wikipedia.PageError:
            return None
        except Exception as e:
            return {
                "title": title,
                "content": "",
                "summary": f"Error: {str(e)}",
                "url": "",
                "categories": [],
                "links": [],
            }
