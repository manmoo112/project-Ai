#!/usr/bin/env python3
"""
Test Web Scraper - Quick test of web scraping capabilities
"""

import asyncio
from src.utils.web_scraper import WebScraper

def test_basic_scraping():
    """Test basic web scraping functionality."""
    
    print("🧪 Testing Web Scraper...")
    
    scraper = WebScraper()
    
    # Test URLs
    test_urls = [
        "https://httpbin.org/html",  # Simple test page
        "https://example.com",       # Basic example site
    ]
    
    for url in test_urls:
        print(f"\n🔍 Testing: {url}")
        
        try:
            result = scraper.scrape_url(url, method="requests")
            
            if result.get('success'):
                print(f"✅ Success!")
                print(f"📝 Title: {result.get('title', 'No title')}")
                print(f"📄 Content length: {len(result.get('content', ''))}")
                print(f"🔗 Links found: {len(result.get('links', []))}")
                print(f"🖼️ Images found: {len(result.get('images', []))}")
            else:
                print(f"❌ Failed: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

async def test_web_scraper_ai():
    """Test the Web Scraper AI."""
    
    print("\n🤖 Testing Web Scraper AI...")
    
    try:
        from web_scraper_ai import WebScraperAI
        
        ai = WebScraperAI()
        
        # Test basic AI functionality
        response = await ai.process_request("Hello, how are you?")
        print(f"✅ Basic AI test: {response[:100]}...")
        
        # Test URL extraction
        urls = ai._extract_urls("Please scrape https://example.com for me")
        print(f"✅ URL extraction test: {urls}")
        
        print("✅ Web Scraper AI initialized successfully!")
        
    except Exception as e:
        print(f"❌ Web Scraper AI test failed: {e}")

def main():
    """Run all tests."""
    
    print("🚀 SuperAI Web Scraping Test Suite")
    print("=" * 50)
    
    # Test basic scraping
    test_basic_scraping()
    
    # Test AI integration
    asyncio.run(test_web_scraper_ai())
    
    print("\n" + "=" * 50)
    print("🎉 Testing complete!")
    print("\n💡 To use web scraping:")
    print("   python web_scraper_ai.py")

if __name__ == "__main__":
    main()
