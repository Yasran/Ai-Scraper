#!/usr/bin/env python3
"""
Example script demonstrating the AI Web Scraper FastAPI structure
"""

import requests
import json
import time

def test_ai_scraping():
    """Test AI scraping endpoint"""
    print("🧪 Testing AI Scraping...")
    
    url = "http://localhost:11001/scrape-ai"
    data = {
        "url": "https://httpbin.org/html",
        "prompt": "Extract the title and content from this HTML page",
        "output_format": {
            "title": "string",
            "content": "string"
        },
        "what_to_scrape": "Title and content from HTML page",
        "use_playwright": True,
        "headless": True
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✅ AI scraping successful")
            print(f"   Status: {result['status']}")
            print(f"   Data: {json.dumps(result['result']['data'], indent=2)}")
        else:
            print(f"❌ AI scraping failed: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ AI scraping error: {e}")

def test_config_scraping():
    """Test config-based scraping endpoint"""
    print("\n🧪 Testing Config-Based Scraping...")
    
    url = "http://localhost:11001/scrape-config"
    data = {
        "config": {
            "url": "https://httpbin.org/html",
            "prompt": "Extract the title and content",
            "output_format": {
                "title": "string",
                "content": "string"
            },
            "what_to_scrape": "Title and content from HTML page"
        }
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✅ Config-based scraping successful")
            print(f"   Status: {result['status']}")
            print(f"   Data: {json.dumps(result['result']['data'], indent=2)}")
        else:
            print(f"❌ Config-based scraping failed: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Config-based scraping error: {e}")

def test_async_ai_scraping():
    """Test async AI scraping endpoint"""
    print("\n🧪 Testing Async AI Scraping...")
    
    url = "http://localhost:11001/scrape-ai-async"
    data = {
        "url": "https://httpbin.org/html",
        "prompt": "Extract the title and content from this HTML page",
        "output_format": {
            "title": "string",
            "content": "string"
        },
        "what_to_scrape": "Title and content from HTML page",
        "use_playwright": True,
        "headless": True
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            job_id = result['result']['job_id']
            print("✅ Async AI scraping job started")
            print(f"   Job ID: {job_id}")
            print(f"   Status: {result['result']['status']}")
            
            # Check job status
            time.sleep(2)
            status_url = f"http://localhost:11001/jobs/{job_id}"
            status_response = requests.get(status_url)
            if status_response.status_code == 200:
                job_status = status_response.json()
                print(f"   Job Status: {job_status['status']}")
                print(f"   Progress: {job_status['progress']}%")
            else:
                print(f"   Failed to get job status: {status_response.status_code}")
        else:
            print(f"❌ Async AI scraping failed: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Async AI scraping error: {e}")

def test_health_check():
    """Test health check endpoint"""
    print("\n🧪 Testing Health Check...")
    
    url = "http://localhost:11001/health"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            result = response.json()
            print("✅ Health check successful")
            print(f"   Status: {result['status']}")
            print(f"   Timestamp: {result['timestamp']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")

def test_root_endpoint():
    """Test root endpoint"""
    print("\n🧪 Testing Root Endpoint...")
    
    url = "http://localhost:11001/"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            result = response.json()
            print("✅ Root endpoint successful")
            print(f"   Message: {result['message']}")
            print(f"   Version: {result['version']}")
            print(f"   Root Path: {result['root_path']}")
            print(f"   Available Endpoints: {list(result['endpoints'].keys())}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Root endpoint error: {e}")

def test_jobs_endpoint():
    """Test jobs listing endpoint"""
    print("\n🧪 Testing Jobs Endpoint...")
    
    url = "http://localhost:11001/jobs"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            result = response.json()
            print("✅ Jobs endpoint successful")
            print(f"   Total Jobs: {result['total']}")
            if result['jobs']:
                print(f"   Jobs: {[job['job_id'] for job in result['jobs']]}")
            else:
                print("   No jobs found")
        else:
            print(f"❌ Jobs endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Jobs endpoint error: {e}")

def main():
    """Main function to run all tests"""
    print("🚀 AI Web Scraper FastAPI Structure Test")
    print("=" * 50)
    
    # Test basic endpoints first
    test_health_check()
    test_root_endpoint()
    test_jobs_endpoint()
    
    # Test AI scraping endpoints
    test_ai_scraping()
    test_config_scraping()
    test_async_ai_scraping()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\n📝 Next steps:")
    print("1. Check the API documentation at: http://localhost:11001/docs")
    print("2. Try the interactive Swagger UI")
    print("3. Explore the available endpoints")
    print("4. Check the ENDPOINTS.md file for detailed documentation")

if __name__ == "__main__":
    main()
