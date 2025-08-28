#!/usr/bin/env python3
"""
Test enhanced anti-bot measures
"""

import asyncio
from ai_scraper import AIScraper, ScrapingConfig

async def test_enhanced_scraper():
    """Test the enhanced scraper with Myntra"""
    
    config = ScrapingConfig(
        prompt="Extract product information from this page",
        output_format={"products": "array", "total": "number"},
        what_to_scrape="Product listings",
        url="https://www.myntra.com/men-shop"
    )
    
    print("🧪 Testing Enhanced Anti-Bot Scraper...")
    print(f"URL: {config.url}")
    
    try:
        # Use headless=False to see what's happening
        scraper = AIScraper(headless=False)
        
        print("🔍 Starting enhanced scraping...")
        result = await scraper.scrape_with_config(config, use_playwright=True)
        
        print("✅ Success!")
        print(f"Method: {result['metadata']['scraping_method']}")
        
        # Save result
        saved_file = scraper.save_to_json(result, "myntra_result.json")
        print(f"💾 Saved to: {saved_file}")
        
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        print(f"Error type: {type(e).__name__}")

if __name__ == "__main__":
    asyncio.run(test_enhanced_scraper())
