#!/usr/bin/env python3
"""
Web Scraper AI - SuperAI with Advanced Web Scraping Capabilities
Combines AI intelligence with powerful web scraping for comprehensive research.
"""

import asyncio
import time
import json
from typing import Dict, List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.core.ai_manager import AIManager
from src.core.types import AIRequest
from src.utils.web_scraper import WebScraper

console = Console()

class WebScraperAI:
    """AI with advanced web scraping capabilities."""
    
    def __init__(self):
        # Initialize AI Manager
        try:
            import yaml
            with open('config.yaml', 'r') as f:
                config = yaml.safe_load(f)
        except:
            config = {
                'ollama': {
                    'host': 'http://localhost:11434',
                    'timeout': 30,
                    'models': {'general': 'tinyllama:latest'}
                }
            }
        
        self.ai_manager = AIManager(config)
        self.web_scraper = WebScraper()
        
        # Cache for scraped content
        self.scrape_cache = {}
    
    async def process_request(self, user_input: str) -> str:
        """Process user request with web scraping capabilities."""
        
        # Detect if web scraping is needed
        scraping_keywords = [
            'scrape', 'extract', 'get content from', 'analyze website',
            'what does this site say', 'content of', 'information from url'
        ]
        
        needs_scraping = any(keyword in user_input.lower() for keyword in scraping_keywords)
        
        if needs_scraping:
            return await self._handle_scraping_request(user_input)
        else:
            # Regular AI response
            request = AIRequest(
                message=user_input,
                session_id="web_scraper_session"
            )
            response = await self.ai_manager.process_request(request)
            return response.content
    
    async def _handle_scraping_request(self, user_input: str) -> str:
        """Handle requests that require web scraping."""
        
        # Extract URLs from user input
        urls = self._extract_urls(user_input)
        
        if not urls:
            return "❌ No URLs found in your request. Please provide a URL to scrape."
        
        scraped_data = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            for url in urls:
                task = progress.add_task(f"Scraping {url}...", total=None)
                
                # Try different scraping methods
                result = None

                # First try requests (fastest)
                try:
                    result = self.web_scraper.scrape_url(url, method="requests")
                    if result.get('success'):
                        scraped_data.append(result)
                    else:
                        raise Exception("Requests method failed")
                except Exception:
                    # Fallback to Selenium for JavaScript-heavy sites
                    try:
                        result = self.web_scraper.scrape_url(url, method="selenium")
                        if result.get('success'):
                            scraped_data.append(result)
                        else:
                            raise Exception("Selenium method failed")
                    except Exception:
                        # Final fallback to Playwright
                        try:
                            result = self.web_scraper.scrape_url(url, method="playwright")
                            if result.get('success'):
                                scraped_data.append(result)
                            else:
                                scraped_data.append({
                                    "url": url,
                                    "error": "All scraping methods failed",
                                    "success": False
                                })
                        except Exception as e:
                            scraped_data.append({
                                "url": url,
                                "error": str(e),
                                "success": False
                            })

                progress.remove_task(task)
        
        # Analyze scraped content with AI
        return await self._analyze_scraped_content(scraped_data, user_input)
    
    async def _analyze_scraped_content(self, scraped_data: List[Dict], original_query: str) -> str:
        """Analyze scraped content using AI."""
        
        if not scraped_data:
            return "❌ No content could be scraped from the provided URLs."
        
        # Prepare content for AI analysis
        content_summary = "SCRAPED WEB CONTENT:\n\n"
        
        for i, data in enumerate(scraped_data, 1):
            if data.get('success'):
                content_summary += f"=== WEBSITE {i}: {data['url']} ===\n"
                content_summary += f"TITLE: {data.get('title', 'No title')}\n"
                content_summary += f"CONTENT: {data.get('content', 'No content')[:2000]}...\n\n"
            else:
                content_summary += f"=== WEBSITE {i}: {data['url']} ===\n"
                content_summary += f"ERROR: {data.get('error', 'Unknown error')}\n\n"
        
        # Create AI prompt
        ai_prompt = f"""
Based on the following scraped web content, please answer this question: {original_query}

{content_summary}

Please provide a comprehensive analysis based on the scraped content. If there were any errors scraping certain sites, mention that as well.
"""
        
        # Get AI response
        request = AIRequest(
            message=ai_prompt,
            session_id="web_scraper_session"
        )
        
        response = await self.ai_manager.process_request(request)
        
        # Format the response
        formatted_response = f"""
🔍 **WEB SCRAPING ANALYSIS**

📊 **Scraped {len(scraped_data)} website(s)**
✅ **Successful:** {sum(1 for d in scraped_data if d.get('success'))}
❌ **Failed:** {sum(1 for d in scraped_data if not d.get('success'))}

🤖 **AI Analysis:**
{response.content}

📋 **Scraped Sources:**
"""
        
        for i, data in enumerate(scraped_data, 1):
            status = "✅" if data.get('success') else "❌"
            title = data.get('title', 'No title')[:50]
            formatted_response += f"{i}. {status} {data['url']} - {title}\n"
        
        return formatted_response
    
    def _extract_urls(self, text: str) -> List[str]:
        """Extract URLs from text."""
        import re
        
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)
        
        return list(set(urls))  # Remove duplicates
    
    def scrape_url_command(self, url: str, method: str = "auto") -> str:
        """Direct URL scraping command."""
        
        console.print(f"🔍 Scraping: {url}")
        
        try:
            if method == "auto":
                # Try methods in order of preference
                methods = ["requests", "selenium", "playwright"]
                result = None
                
                for m in methods:
                    try:
                        result = self.web_scraper.scrape_url(url, method=m)
                        if result.get('success'):
                            console.print(f"✅ Successfully scraped using {m}")
                            break
                    except Exception as e:
                        console.print(f"❌ {m} failed: {e}")
                        continue
            else:
                result = self.web_scraper.scrape_url(url, method=method)
            
            if result and result.get('success'):
                return self._format_scrape_result(result)
            else:
                return f"❌ Failed to scrape {url}: {result.get('error', 'Unknown error')}"
                
        except Exception as e:
            return f"❌ Error scraping {url}: {e}"
    
    def _format_scrape_result(self, result: Dict) -> str:
        """Format scraping result for display."""
        
        output = f"""
🌐 **SCRAPED CONTENT**

📍 **URL:** {result['url']}
📝 **Title:** {result.get('title', 'No title')}
🔧 **Method:** {result.get('method', 'Unknown')}

📄 **Content Preview:**
{result.get('content', 'No content')[:1000]}...

🔗 **Links Found:** {len(result.get('links', []))}
🖼️ **Images Found:** {len(result.get('images', []))}
"""
        
        return output
    
    def search_and_scrape_command(self, query: str, max_results: int = 3) -> str:
        """Search web and scrape results."""
        
        console.print(f"🔍 Searching and scraping: {query}")
        
        try:
            results = self.web_scraper.search_and_scrape(query, max_results=max_results)
            
            if not results:
                return f"❌ No results found for: {query}"
            
            output = f"🔍 **SEARCH & SCRAPE RESULTS FOR:** {query}\n\n"
            
            for i, result in enumerate(results, 1):
                if result.get('success'):
                    output += f"=== RESULT {i} ===\n"
                    output += f"📍 URL: {result['url']}\n"
                    output += f"📝 Title: {result.get('title', 'No title')}\n"
                    output += f"📄 Content: {result.get('content', 'No content')[:500]}...\n\n"
                else:
                    output += f"=== RESULT {i} (FAILED) ===\n"
                    output += f"📍 URL: {result['url']}\n"
                    output += f"❌ Error: {result.get('error', 'Unknown error')}\n\n"
            
            return output
            
        except Exception as e:
            return f"❌ Search and scrape failed: {e}"

async def main():
    """Main interactive loop."""
    
    scraper_ai = WebScraperAI()
    
    # Display welcome message
    console.print(Panel.fit(
        Text("🕷️ WEB SCRAPER AI 🕷️\n\nAdvanced AI with Web Scraping Superpowers!", 
             style="bold cyan", justify="center"),
        border_style="cyan"
    ))
    
    console.print("\n🎯 **CAPABILITIES:**")
    console.print("• 🔍 Scrape any website content")
    console.print("• 🧠 AI analysis of scraped data")
    console.print("• 🔗 Extract links and images")
    console.print("• 🚀 Multiple scraping methods (requests, selenium, playwright)")
    console.print("• 🔎 Search web and scrape results")
    
    console.print("\n💡 **COMMANDS:**")
    console.print("• Just ask naturally: 'scrape https://example.com'")
    console.print("• 'search and scrape: your query'")
    console.print("• 'q' to quit")
    
    while True:
        try:
            console.print("\n" + "="*60)
            user_input = console.input("\n🤔 [bold cyan]Your request:[/bold cyan] ").strip()
            
            if user_input.lower() in ['q', 'quit', 'exit']:
                console.print("👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            # Show processing
            with console.status("[bold green]Processing your request..."):
                start_time = time.time()
                
                # Handle special commands
                if user_input.lower().startswith('search and scrape:'):
                    query = user_input[18:].strip()
                    response = scraper_ai.search_and_scrape_command(query)
                else:
                    response = await scraper_ai.process_request(user_input)
                
                end_time = time.time()
            
            # Display response
            console.print(f"\n🤖 [bold green]Response:[/bold green] [dim]({end_time-start_time:.1f}s)[/dim]")
            console.print(Panel(response, border_style="green"))
            
        except KeyboardInterrupt:
            console.print("\n👋 Goodbye!")
            break
        except Exception as e:
            console.print(f"\n❌ [bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    asyncio.run(main())
