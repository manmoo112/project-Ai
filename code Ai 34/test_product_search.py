#!/usr/bin/env python3
"""
Test Product Search - Test the integrated product search functionality
"""

import asyncio
import time
from rich.console import Console
from rich.panel import Panel

from src.core.ai_manager import AIManager
from src.core.types import AIRequest

console = Console()

async def test_product_search():
    """Test the product search functionality."""
    
    console.print(Panel.fit(
        "🛒 Testing Product Search Integration",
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
    
    # Test queries
    test_queries = [
        "search for power bank under 1000 rs",
        "find me headphones below 2000 rupees",
        "show me mobile phones within 15000",
        "I want to buy a laptop under 50000",
        "get me wireless earphones under 3000"
    ]
    
    console.print("\n🧪 Testing Product Search Queries:")
    
    for i, query in enumerate(test_queries, 1):
        console.print(f"\n📱 Test {i}: [cyan]{query}[/cyan]")
        
        try:
            start_time = time.time()
            
            # Create request
            request = AIRequest(
                message=query,
                session_id="test_session"
            )
            
            # Process request
            response = await ai_manager.process_request(request)
            
            end_time = time.time()
            
            # Display result
            console.print(f"✅ Response ({end_time-start_time:.1f}s):")
            console.print(Panel(response.content[:500] + "...", border_style="green"))
            
        except Exception as e:
            console.print(f"❌ Error: {e}")
    
    # Test non-product queries (should not trigger product search)
    console.print("\n🧪 Testing Non-Product Queries (should use regular AI):")
    
    non_product_queries = [
        "Hello, how are you?",
        "What is artificial intelligence?",
        "Write a Python function"
    ]
    
    for query in non_product_queries:
        console.print(f"\n💬 Test: [cyan]{query}[/cyan]")
        
        try:
            request = AIRequest(message=query, session_id="test_session")
            response = await ai_manager.process_request(request)
            
            if response.provider == "product_search":
                console.print("❌ Incorrectly triggered product search")
            else:
                console.print(f"✅ Correctly used {response.provider}")
                
        except Exception as e:
            console.print(f"❌ Error: {e}")

def test_product_searcher_directly():
    """Test the product searcher directly."""
    
    console.print("\n🛍️ Testing Product Searcher Directly:")
    
    from src.utils.product_search import ProductSearcher
    
    searcher = ProductSearcher()
    
    # Test query
    query = "power bank under 1000"
    console.print(f"🔍 Searching: [cyan]{query}[/cyan]")
    
    try:
        result = searcher.search_with_price_filter(query)
        console.print("✅ Direct search result:")
        console.print(Panel(result[:500] + "...", border_style="blue"))
    except Exception as e:
        console.print(f"❌ Direct search failed: {e}")

async def main():
    """Run all tests."""
    
    console.print("🚀 SuperAI Product Search Test Suite")
    console.print("=" * 60)
    
    # Test direct product searcher
    test_product_searcher_directly()
    
    # Test integrated product search
    await test_product_search()
    
    console.print("\n" + "=" * 60)
    console.print("🎉 Testing complete!")
    
    console.print("\n💡 To use product search in your AI:")
    console.print("   python ultimate_ai.py")
    console.print("   > search for power bank under 1000 rs")

if __name__ == "__main__":
    asyncio.run(main())
