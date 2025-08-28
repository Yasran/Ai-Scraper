#!/usr/bin/env python3
"""
Test script for the improved AI Scraper
This script helps test the scraper and verify that browser context issues are resolved.
"""

import asyncio
import json
import os
from ai_scraper import AIScraper, ScrapingConfig

async def test_scraper():
    """Test the scraper with a simple configuration"""
    
    # Create a simple test configuration
    test_config = ScrapingConfig(
        prompt="Extract the main heading (h1) and the first paragraph text from this page",
        output_format={
            "title": "string",
            "first_paragraph": "string"
        },
        what_to_scrape="Page heading and first paragraph content",
        url="https://httpbin.org/html"  # Simple test page
    )
    
    print("🧪 Testing AI Scraper...")
    print(f"URL: {test_config.url}")
    
    try:
        # Initialize scraper
        scraper = AIScraper(headless=True)
        
        # Test with Playwright first
        print("\n🔍 Testing with Playwright...")
        result = await scraper.scrape_with_config(test_config, use_playwright=True)
        
        print("✅ Test successful!")
        print(f"📊 Scraping method used: {result['metadata']['scraping_method']}")
        print(f"📄 Data extracted: {json.dumps(result['data'], indent=2)}")
        
        # Save result
        saved_file = scraper.save_to_json(result, "test_result.json")
        print(f"💾 Result saved to: {saved_file}")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        print("🔄 Attempting fallback test...")
        
        try:
            # Try with requests fallback
            scraper = AIScraper(headless=True)
            result = await scraper.scrape_with_config(test_config, use_playwright=False)
            
            print("✅ Fallback test successful!")
            print(f"📊 Scraping method used: {result['metadata']['scraping_method']}")
            print(f"📄 Data extracted: {json.dumps(result['data'], indent=2)}")
            
            # Save result
            saved_file = scraper.save_to_json(result, "test_result_fallback.json")
            print(f"💾 Result saved to: {saved_file}")
            
        except Exception as fallback_error:
            print(f"❌ Both methods failed:")
            print(f"   Playwright error: {str(e)}")
            print(f"   Requests error: {str(fallback_error)}")

async def test_error_handling():
    """Test error handling with an invalid URL"""
    
    print("\n🧪 Testing error handling...")
    
    invalid_config = ScrapingConfig(
        prompt="This should fail",
        output_format={"test": "string"},
        what_to_scrape="Nothing",
        url="https://invalid-url-that-does-not-exist.com"
    )
    
    try:
        scraper = AIScraper(headless=True)
        result = await scraper.scrape_with_config(invalid_config, use_playwright=True)
        print("❌ Expected failure but got success")
    except Exception as e:
        print(f"✅ Error handling test passed: {str(e)}")

if __name__ == "__main__":
    print("🚀 AI Scraper Test Suite")
    print("=" * 50)
    
    # Run tests
    asyncio.run(test_scraper())
    asyncio.run(test_error_handling())
    
    print("\n🏁 Test suite completed!")
