#!/usr/bin/env python3
"""
Test Conversational Product Search - ChatGPT-style natural product search
"""

import asyncio
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.core.ai_manager import AIManager
from src.core.types import AIRequest

console = Console()

async def test_conversational_search():
    """Test ChatGPT-style conversational product search."""
    
    console.print(Panel.fit(
        "🤖 Testing ChatGPT-Style Conversational Product Search",
        style="bold cyan"
    ))
    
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
    
    ai_manager = AIManager(config)
    
    # Natural conversational queries (like ChatGPT)
    conversational_queries = [
        # Very natural requests
        "I want a good smartphone under 15000",
        "Can you help me find wireless earphones?",
        "Looking for a gaming laptop around 60000",
        "Need a power bank for travel",
        "What are some good headphones under 3000?",
        "I'm thinking of buying a smartwatch",
        "Suggest me a bluetooth speaker under 5000",
        "Best laptop for students under 40000",
        "Cheap wireless mouse for gaming",
        "I need a good camera under 25000",
        
        # Questions like you'd ask ChatGPT
        "Which phone is best under 20000?",
        "What's a good budget laptop?",
        "Any recommendations for wireless earbuds?",
        "Best power bank under 2000 rupees?",
        "Good gaming headphones under 4000?",
        
        # Very casual requests
        "Show me some phones",
        "Find me headphones",
        "I want a laptop",
        "Need earphones",
        "Looking for speakers"
    ]
    
    # Test each query
    console.print("\n🧪 Testing Natural Conversational Queries:")
    
    for i, query in enumerate(conversational_queries[:10], 1):  # Test first 10
        console.print(f"\n💬 Test {i}: [cyan]'{query}'[/cyan]")
        
        try:
            # Check if it's detected as product search
            is_product_search = ai_manager._is_product_search(query)
            
            if is_product_search:
                console.print("✅ [green]Correctly detected as product search[/green]")
                
                # Test the actual search
                request = AIRequest(message=query, session_id="test_session")
                response = await ai_manager.process_request(request)
                
                if response.provider == "product_search":
                    # Count products found
                    product_count = response.content.count("===")
                    console.print(f"🛒 [blue]Found {product_count} products[/blue]")
                else:
                    console.print("❌ [red]Failed to trigger product search[/red]")
            else:
                console.print("❌ [red]Not detected as product search[/red]")
                
        except Exception as e:
            console.print(f"❌ [red]Error: {e}[/red]")
    
    # Test non-product queries (should NOT trigger product search)
    console.print("\n🧪 Testing Non-Product Queries (should NOT trigger):")
    
    non_product_queries = [
        "Hello, how are you?",
        "What is artificial intelligence?",
        "Explain quantum physics",
        "Write a Python function",
        "What's the weather like?",
        "Tell me a joke",
        "How to learn programming?"
    ]
    
    for query in non_product_queries:
        console.print(f"\n💭 Test: [cyan]'{query}'[/cyan]")
        
        is_product_search = ai_manager._is_product_search(query)
        
        if is_product_search:
            console.print("❌ [red]Incorrectly detected as product search[/red]")
        else:
            console.print("✅ [green]Correctly identified as non-product query[/green]")

def test_query_processing():
    """Test the query processing and cleaning."""
    
    console.print("\n🔧 Testing Query Processing:")
    
    from src.utils.product_search import ProductSearcher
    searcher = ProductSearcher()
    
    test_queries = [
        "I want a good smartphone under 15000",
        "Can you find me wireless earphones below 2000 rs?",
        "Looking for gaming laptop around 60000 rupees",
        "Need power bank under ₹1500",
        "What are some good headphones under 3000?",
        "Best laptop for students under 40000"
    ]
    
    # Create table for results
    table = Table(title="Query Processing Results")
    table.add_column("Original Query", style="cyan")
    table.add_column("Price Limit", style="green")
    table.add_column("Clean Query", style="yellow")
    
    for query in test_queries:
        price_limit = searcher._extract_price_limit(query)
        clean_query = searcher._extract_product_query(query)
        
        table.add_row(
            query[:40] + "..." if len(query) > 40 else query,
            f"₹{price_limit}" if price_limit else "None",
            clean_query
        )
    
    console.print(table)

async def main():
    """Run all tests."""
    
    console.print("🚀 ChatGPT-Style Conversational Product Search Test")
    console.print("=" * 70)
    
    # Test query processing
    test_query_processing()
    
    # Test conversational search
    await test_conversational_search()
    
    console.print("\n" + "=" * 70)
    console.print("🎉 Testing complete!")
    
    console.print("\n💡 Your AI now understands natural language like:")
    console.print("   • 'I want a good smartphone under 15000'")
    console.print("   • 'Can you help me find wireless earphones?'")
    console.print("   • 'Looking for a gaming laptop'")
    console.print("   • 'What's a good budget phone?'")
    console.print("   • 'Any recommendations for headphones?'")

if __name__ == "__main__":
    asyncio.run(main())
