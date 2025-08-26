#!/usr/bin/env python3
"""
Product Search AI - Your AI with integrated e-commerce search
Search for products on Flipkart and Amazon with prices and buy links!
"""

import asyncio
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from src.core.ai_manager import AIManager
from src.core.types import AIRequest

console = Console()

class ProductSearchAI:
    """AI with integrated product search capabilities."""
    
    def __init__(self):
        # Initialize AI Manager with product search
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
    
    async def process_request(self, user_input: str) -> str:
        """Process user request with integrated product search."""
        
        request = AIRequest(
            message=user_input,
            session_id="product_search_session"
        )
        
        response = await self.ai_manager.process_request(request)
        return response.content

async def main():
    """Main interactive loop."""
    
    ai = ProductSearchAI()
    
    # Display welcome message
    console.print(Panel.fit(
        Text("🛒 PRODUCT SEARCH AI 🛒\n\nYour AI with E-commerce Superpowers!", 
             style="bold cyan", justify="center"),
        border_style="cyan"
    ))
    
    console.print("\n🎯 **WHAT I CAN DO:**")
    console.print("• 🔍 Search for products on Flipkart & Amazon")
    console.print("• 💰 Find products within your budget")
    console.print("• ⭐ Show ratings and reviews")
    console.print("• 🔗 Provide direct buy links")
    console.print("• 🤖 Answer any other questions too!")
    
    console.print("\n💡 **EXAMPLE SEARCHES:**")
    console.print("• 'search for power bank under 1000 rs'")
    console.print("• 'find me headphones below 2000 rupees'")
    console.print("• 'show me laptops within 50000'")
    console.print("• 'I want to buy wireless earphones under 3000'")
    
    console.print("\n🛍️ **SUPPORTED SITES:**")
    console.print("• 📦 Amazon India")
    console.print("• 🛍️ Flipkart")
    
    while True:
        try:
            console.print("\n" + "="*60)
            user_input = console.input("\n🤔 [bold cyan]What are you looking for?[/bold cyan] ").strip()
            
            if user_input.lower() in ['q', 'quit', 'exit']:
                console.print("👋 Happy shopping!")
                break
            
            if not user_input:
                continue
            
            # Show processing
            with console.status("[bold green]Searching for products..."):
                start_time = time.time()
                response = await ai.process_request(user_input)
                end_time = time.time()
            
            # Display response
            console.print(f"\n🤖 [bold green]Results:[/bold green] [dim]({end_time-start_time:.1f}s)[/dim]")
            console.print(Panel(response, border_style="green"))
            
        except KeyboardInterrupt:
            console.print("\n👋 Happy shopping!")
            break
        except Exception as e:
            console.print(f"\n❌ [bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    asyncio.run(main())
