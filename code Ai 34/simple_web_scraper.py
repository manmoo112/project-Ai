#!/usr/bin/env python3
"""
Simple Web Scraper - Standalone web scraping tool
No AI required - just pure web scraping power!
"""

import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.utils.web_scraper import WebScraper

console = Console()

class SimpleWebScraper:
    """Simple web scraper without AI dependencies."""
    
    def __init__(self):
        self.scraper = WebScraper()
    
    def scrape_url(self, url: str, method: str = "auto") -> str:
        """Scrape a single URL."""
        
        console.print(f"🔍 Scraping: [cyan]{url}[/cyan]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Extracting content...", total=None)
            
            try:
                if method == "auto":
                    # Try methods in order of preference
                    methods = ["requests", "selenium", "playwright"]
                    result = None
                    
                    for m in methods:
                        try:
                            result = self.scraper.scrape_url(url, method=m)
                            if result.get('success'):
                                console.print(f"✅ Successfully scraped using [green]{m}[/green]")
                                break
                        except Exception as e:
                            console.print(f"❌ {m} failed: {e}")
                            continue
                else:
                    result = self.scraper.scrape_url(url, method=method)
                
                progress.remove_task(task)
                
                if result and result.get('success'):
                    return self._format_result(result)
                else:
                    return f"❌ Failed to scrape {url}: {result.get('error', 'Unknown error')}"
                    
            except Exception as e:
                progress.remove_task(task)
                return f"❌ Error scraping {url}: {e}"
    
    def scrape_multiple_urls(self, urls: list, method: str = "auto") -> str:
        """Scrape multiple URLs."""
        
        console.print(f"🔍 Scraping [cyan]{len(urls)}[/cyan] URLs...")
        
        results = []
        
        for i, url in enumerate(urls, 1):
            console.print(f"\n📍 [{i}/{len(urls)}] Processing: {url}")
            result_text = self.scrape_url(url, method)
            results.append(f"=== RESULT {i} ===\n{result_text}")
            
            # Add delay between requests
            if i < len(urls):
                time.sleep(1)
        
        return "\n\n".join(results)
    
    def search_and_scrape(self, query: str, max_results: int = 3) -> str:
        """Search and scrape results."""
        
        console.print(f"🔍 Searching for: [cyan]{query}[/cyan]")
        
        try:
            results = self.scraper.search_and_scrape(query, max_results=max_results)
            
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
    
    def _format_result(self, result: dict) -> str:
        """Format scraping result."""
        
        # Create a table for better formatting
        table = Table(title=f"Scraped Content from {result['url']}")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("URL", result['url'])
        table.add_row("Title", result.get('title', 'No title'))
        table.add_row("Method", result.get('method', 'Unknown'))
        table.add_row("Content Length", str(len(result.get('content', ''))))
        table.add_row("Links Found", str(len(result.get('links', []))))
        table.add_row("Images Found", str(len(result.get('images', []))))
        
        # Display table
        console.print(table)
        
        # Return formatted text
        content = result.get('content', 'No content')
        preview = content[:1000] + "..." if len(content) > 1000 else content
        
        return f"""
🌐 **SCRAPED CONTENT**

📍 **URL:** {result['url']}
📝 **Title:** {result.get('title', 'No title')}
🔧 **Method:** {result.get('method', 'Unknown')}

📄 **Content Preview:**
{preview}

🔗 **Links Found:** {len(result.get('links', []))}
🖼️ **Images Found:** {len(result.get('images', []))}
"""

def main():
    """Main interactive loop."""
    
    scraper = SimpleWebScraper()
    
    # Display welcome message
    console.print(Panel.fit(
        Text("🕷️ SIMPLE WEB SCRAPER 🕷️\n\nPowerful Web Scraping Without AI!", 
             style="bold cyan", justify="center"),
        border_style="cyan"
    ))
    
    console.print("\n🎯 **CAPABILITIES:**")
    console.print("• 🔍 Scrape any website content")
    console.print("• 🔗 Extract links and images")
    console.print("• 🚀 Multiple scraping methods (requests, selenium, playwright)")
    console.print("• 🔎 Search web and scrape results")
    console.print("• 📊 Beautiful formatted output")
    
    console.print("\n💡 **COMMANDS:**")
    console.print("• scrape <url> - Scrape a single URL")
    console.print("• scrape <url1> <url2> ... - Scrape multiple URLs")
    console.print("• search <query> - Search and scrape results")
    console.print("• 'q' to quit")
    
    while True:
        try:
            console.print("\n" + "="*60)
            user_input = console.input("\n🤔 [bold cyan]Command:[/bold cyan] ").strip()
            
            if user_input.lower() in ['q', 'quit', 'exit']:
                console.print("👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            start_time = time.time()
            
            # Parse command
            parts = user_input.split()
            command = parts[0].lower()
            
            if command == "scrape":
                if len(parts) < 2:
                    console.print("❌ Please provide at least one URL")
                    continue
                
                urls = parts[1:]
                
                if len(urls) == 1:
                    response = scraper.scrape_url(urls[0])
                else:
                    response = scraper.scrape_multiple_urls(urls)
                
            elif command == "search":
                if len(parts) < 2:
                    console.print("❌ Please provide a search query")
                    continue
                
                query = " ".join(parts[1:])
                response = scraper.search_and_scrape(query)
                
            else:
                console.print("❌ Unknown command. Use 'scrape <url>' or 'search <query>'")
                continue
            
            end_time = time.time()
            
            # Display response
            console.print(f"\n🤖 [bold green]Result:[/bold green] [dim]({end_time-start_time:.1f}s)[/dim]")
            console.print(Panel(response, border_style="green"))
            
        except KeyboardInterrupt:
            console.print("\n👋 Goodbye!")
            break
        except Exception as e:
            console.print(f"\n❌ [bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    main()
