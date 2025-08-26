"""
Web Scraper Utility
Advanced web scraping capabilities
"""

import aiohttp
import asyncio
from typing import List, Dict, Optional
from urllib.parse import quote_plus


class WebScraper:
    """Advanced web scraper for SuperAI."""
    
    def __init__(self):
        self.timeout = 10
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    async def search_web(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Search the web for information."""
        try:
            search_url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.get(search_url, headers=self.headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_search_results(html, max_results)
                        
        except Exception as e:
            print(f"Web search error: {e}")
        
        return []
    
    def _parse_search_results(self, html: str, max_results: int) -> List[Dict[str, str]]:
        """Parse search results from HTML."""
        # Simple implementation - in production, use BeautifulSoup
        results = []
        
        try:
            import re
            
            # Extract titles and snippets
            title_pattern = r'class="result__title"><a[^>]*>([^<]+)</a>'
            snippet_pattern = r'class="result__snippet">([^<]+)'
            
            titles = re.findall(title_pattern, html)
            snippets = re.findall(snippet_pattern, html)
            
            for i in range(min(max_results, len(titles))):
                title = titles[i] if i < len(titles) else "No title"
                snippet = snippets[i] if i < len(snippets) else "No description"
                
                results.append({
                    'title': title.strip(),
                    'snippet': snippet.strip()[:200],
                    'source': 'web'
                })
                
        except Exception as e:
            print(f"Search parsing error: {e}")
        
        return results
    
    async def scrape_url(self, url: str) -> Optional[str]:
        """Scrape content from a specific URL."""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.text()
                        
        except Exception as e:
            print(f"URL scraping error: {e}")
        
        return None
