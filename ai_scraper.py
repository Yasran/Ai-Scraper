import json
import os
import sys
import time
import random
import re
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
import requests
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
import google.generativeai as genai
from dataclasses import dataclass
from dotenv import load_dotenv
from urllib.parse import urljoin, urlparse

@dataclass
class ScrapingConfig:
    """Configuration for AI scraping task"""
    prompt: str
    output_format: Dict[str, Any]
    what_to_scrape: str
    url: str

class AIScraper:
    """
    AI-powered web scraper that combines browser automation with LLM-based data extraction.
    
    Features:
    - Anti-bot protection with user agent rotation
    - Retry mechanism with exponential backoff
    - Direct HTML parsing fallback
    - LLM-based intelligent extraction
    - JSON error recovery
    """
    
    def __init__(self, api_key: str = None, headless: bool = True, data_folder: str = "data"):
        """
        Initialize AI Scraper
        
        Args:
            api_key: Gemini API key (if None, will try to get from .env file)
            headless: Whether to run browser in headless mode
            data_folder: Folder to save scraped data
        """
        self.headless = headless
        self.data_folder = data_folder
        os.makedirs(self.data_folder, exist_ok=True)
        
        # Load environment variables
        load_dotenv()
        
        # Setup Gemini API
        self._setup_gemini_api(api_key)
        
        # User agents for rotation
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0'
        ]
    
    def _setup_gemini_api(self, api_key: str = None):
        """Setup Gemini API configuration"""
        if api_key:
            genai.configure(api_key=api_key)
        else:
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                genai.configure(api_key=api_key)
        
        if not api_key:
            raise ValueError("Gemini API key is required. Create a .env file with GEMINI_API_KEY=your_key_here or pass api_key parameter.")

    async def scrape_with_config(self, config: ScrapingConfig, use_playwright: bool = True) -> Dict[str, Any]:
        """
        Main method to scrape data using AI based on configuration
        
        Args:
            config: Scraping configuration
            use_playwright: Whether to use Playwright for dynamic content
            
        Returns:
            Scraped data with metadata
        """
        # print(f"Scraping: {config.url}")
        # print(f"Prompt: {config.prompt}")


        
        # Get page content
        try:
            content = await self._get_page_content(config.url, use_playwright)
        except Exception as e:
            print(f"Error getting page content: {str(e)}")
            raise e
        
        # Extract data using AI
        extracted_data = self._extract_data_with_ai(content, config)
        
        # Add metadata
        result = {
            "metadata": {
                "url": config.url,
                "prompt": config.prompt,
                "what_to_scrape": config.what_to_scrape,
                "scraped_at": datetime.now().isoformat(),
                "output_format": config.output_format
            },
            "data": extracted_data
        }
        
        return result

    async def _get_page_content(self, url: str, use_playwright: bool = True, max_retries: int = 3) -> str:
        """
        Get page content with retry mechanism
        
        Args:
            url: URL to scrape
            use_playwright: Whether to use Playwright for dynamic content
            max_retries: Maximum number of retry attempts
            
        Returns:
            Page content as string
        """
        for attempt in range(max_retries):
            try:
                if use_playwright:
                    return await self._get_content_with_playwright(url)
                else:
                    return self._get_content_with_requests(url)
            except Exception as e:
                # print(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    delay = random.uniform(2, 5) * (attempt + 1)
                    # print(f"Retrying in {delay:.1f} seconds...")
                    await asyncio.sleep(delay)
                else:
                    raise e
    
    async def _get_content_with_playwright(self, url: str) -> str:
        """Get page content using Playwright with anti-bot protection"""
        # Try Chromium first, fallback to Firefox on Mac if it fails
        browsers_to_try = ['chromium']
        if sys.platform == 'darwin':
            browsers_to_try.append('firefox')
        
        for browser_type in browsers_to_try:
            browser = None
            context = None
            page = None
            
            try:
                async with async_playwright() as p:
                    # print(f"Trying {browser_type} browser...")
                    
                    if browser_type == 'chromium':
                        # Mac-specific browser arguments with better stability
                        mac_args = [
                            '--no-sandbox',
                            '--disable-blink-features=AutomationControlled',
                            '--disable-dev-shm-usage',
                            '--disable-web-security',
                            '--disable-features=VizDisplayCompositor',
                            '--disable-gpu',
                            '--disable-software-rasterizer',
                            '--disable-extensions',
                            '--disable-background-timer-throttling',
                            '--disable-backgrounding-occluded-windows',
                            '--disable-renderer-backgrounding',
                            '--disable-features=TranslateUI',
                            '--disable-ipc-flooding-protection',
                            '--memory-pressure-off',
                            '--max_old_space_size=4096'
                        ]
                        
                        browser = await p.chromium.launch(
                            headless=self.headless,
                            args=mac_args
                        )
                    else:
                        # Firefox fallback for Mac
                        browser = await p.firefox.launch(
                            headless=self.headless
                        )
                    
                    context = await browser.new_context(
                        viewport={'width': 1920, 'height': 1080},
                        user_agent=random.choice(self.user_agents),
                        locale='en-IN',
                        timezone_id='Asia/Kolkata',
                        ignore_https_errors=True
                    )
                    
                    page = await context.new_page()
                    await page.set_extra_http_headers(self._get_browser_headers())
                    
                    # Navigate with delays
                    await asyncio.sleep(random.uniform(1, 3))
                    await page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    await asyncio.sleep(random.uniform(3, 7))
                    
                    # Simulate human-like scrolling
                    await self._simulate_human_scrolling(page)
                    
                    content = await page.content()
                    
                    # Check for bot detection
                    if self._is_blocked(content):
                        # print("Warning: Possible bot detection detected, trying alternative approach...")
                        await page.set_extra_http_headers({'User-Agent': random.choice(self.user_agents)})
                        await page.reload()
                        await asyncio.sleep(random.uniform(2, 4))
                        content = await page.content()
                    
                    # print(f"Successfully scraped with {browser_type}")
                    return content
                    
            except Exception as e:
                # print(f"{browser_type.capitalize()} error: {str(e)}")
                if browser_type == browsers_to_try[-1]:  # Last browser to try
                    raise e
                # print(f"Trying next browser...")
                continue
            finally:
                # Cleanup with proper error handling
                if page:
                    try:
                        await page.close()
                    except:
                        pass
                if context:
                    try:
                        await context.close()
                    except:
                        pass
                if browser:
                    try:
                        await browser.close()
                    except Exception as close_error:
                        # print(f"Warning: Error closing {browser_type} browser: {close_error}")
                        # Force close on Mac if normal close fails
                        if sys.platform == 'darwin':
                            try:
                                await browser.close(force=True)
                            except:
                                pass
    
    def _get_content_with_requests(self, url: str) -> str:
        """Get page content using requests with enhanced headers"""
        headers = self._get_browser_headers()
        headers['User-Agent'] = random.choice(self.user_agents)
        
        time.sleep(random.uniform(1, 3))
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        content = response.text
        if self._is_blocked(content):
            # print("Warning: Possible bot detection detected in requests method")
            pass
            
        return content
    
    def _get_browser_headers(self) -> Dict[str, str]:
        """Get realistic browser headers"""
        return {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"macOS"' if sys.platform == 'darwin' else '"Windows"'
        }
    
    async def _simulate_human_scrolling(self, page):
        """Simulate human-like scrolling behavior with enhanced coverage"""
        # Initial scroll to middle
        for i in range(3):
            await page.evaluate(f"window.scrollTo(0, {random.randint(500, 1500)})")
            await asyncio.sleep(random.uniform(0.5, 2))
        
        # Scroll to bottom to load all content
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(random.uniform(2, 4))
        
        # Scroll back to top
        await page.evaluate("window.scrollTo(0, 0)")
        await asyncio.sleep(1)
        
        # Scroll to bottom again to ensure all dynamic content is loaded
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(2)
        
        # Additional scroll to middle sections to capture any missed content
        page_height = await page.evaluate("document.body.scrollHeight")
        for i in range(1, 4):
            scroll_position = (page_height * i) // 4
            await page.evaluate(f"window.scrollTo(0, {scroll_position})")
            await asyncio.sleep(random.uniform(0.5, 1))
    
    def _is_blocked(self, content: str) -> bool:
        """Check if the response indicates bot detection"""
        blocked_indicators = [
            'captcha', 'robot', 'bot', 'blocked', 'access denied', 'forbidden',
            'cloudflare', 'security check', 'please verify', 'unusual traffic',
            'automated access', 'rate limit'
        ]
        
        content_lower = content.lower()
        return any(indicator in content_lower for indicator in blocked_indicators)

    def _extract_data_with_ai(self, content: str, config: ScrapingConfig) -> Dict[str, Any]:
        """
        Extract data using AI with cleaned HTML content
        
        Args:
            content: HTML content of the page
            config: Scraping configuration
            
        Returns:
            Extracted data in the specified format
        """
        # Clean and prepare content for LLM
        cleaned_content = self._clean_html_content(content)
        
        # Debug: Log content length
        print(f"Original HTML content length: {len(content)} characters")
        print(f"Cleaned content length: {len(cleaned_content)} characters")
        
        # Check if content might be too long for the model
        estimated_tokens = len(cleaned_content) // 4  # Rough estimate: 1 token ≈ 4 characters
        print(f"Estimated tokens: {estimated_tokens}")
        
        # Extract data using LLM
        print("Using LLM extraction...")
        result = self._extract_with_llm(cleaned_content, config)
        
        # Debug: Log extraction result
        if isinstance(result, dict):
            for key, value in result.items():
                if isinstance(value, list):
                    # print(f"Extracted {len(value)} items for key: {key}")
                    # Show first few items to verify content
                    if len(value) > 0:
                        # print(f"First item in {key}: {value[0]}")
                        if len(value) > 1:
                            # print(f"Last item in {key}: {value[-1]}")
                            pass
                else:
                    # print(f"Extracted value for key: {key}: {value}")
                    pass
        
        # Auto-correct the total field if it exists and doesn't match array lengths
        # print("🔧 Running auto-correction for total fields...")
        result = self._auto_correct_totals(result)
        
        # Final verification of corrected totals
        if isinstance(result, dict):
            # print("\n📊 FINAL EXTRACTION SUMMARY:")
            for key, value in result.items():
                if isinstance(value, list):
                    # print(f"   {key}: {len(value)} items")
                    pass
                elif key == 'total' and isinstance(value, (int, float)):
                    # print(f"   🔢 {key}: {value}")
                    pass
            
            # Show the main data count prominently
            if 'products' in result and isinstance(result['products'], list):
                # print(f"\n🎯 EXTRACTED: {len(result['products'])} products")
                # print(f"📋 TOTAL FIELD SET TO: {len(result['products'])}")
                pass
            elif 'Banks' in result and isinstance(result['Banks'], list):
                # print(f"\n🎯 EXTRACTED: {len(result['Banks'])} banks")
                # print(f"📋 TOTAL FIELD SET TO: {len(result['Banks'])}")
                pass
        
        return result
    
    def _clean_html_content(self, content: str) -> str:
        """Clean HTML content by removing noise and extracting relevant text"""
        soup = BeautifulSoup(content, 'html.parser')
        
        # Remove script, style, and other non-content elements
        for element in soup(['script', 'style', 'noscript']):
            element.decompose()
        
        # Remove common ad and navigation elements (but preserve financial data)
        ad_selectors = [
            '.ad', '.advertisement', '.ads', '.banner', '.cookie-banner', '.popup', '.modal'
        ]
        
        # Be more selective about removing elements - preserve content that might contain financial data
        for selector in ad_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Remove navigation but be careful not to remove content sections
        nav_elements = soup.find_all(['nav', 'header', 'footer'])
        for element in nav_elements:
            # Only remove if it doesn't contain important financial information
            if not any(keyword in element.get_text().lower() for keyword in ['interest rate', 'loan amount', 'processing fee', 'bank', 'loan', 'emi', 'processing']):
                element.decompose()
        
        # IMPORTANT: Preserve image elements and their attributes for any website
        # Get clean text content first
        text_content = soup.get_text(separator=' ', strip=True)
        
        # Extract all images with context for any type of content
        all_images = []
        contextual_images = {}
        
        for img in soup.find_all('img'):
            src = img.get('src', '')
            alt = img.get('alt', '')
            title = img.get('title', '')
            
            if src:
                # Convert relative URLs to absolute URLs if needed
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    # Try to construct absolute URL from the original URL
                    try:
                        from urllib.parse import urlparse, urljoin
                        # Extract domain from the original content if possible
                        parsed = urlparse(content[:1000])  # Look at first 1000 chars for URL
                        if parsed.scheme and parsed.netloc:
                            src = urljoin(f"{parsed.scheme}://{parsed.netloc}", src)
                    except:
                        pass  # Keep relative URL if we can't parse it
                
                # Create image text
                image_text = f"IMAGE: {src}"
                if alt:
                    image_text += f" (alt: {alt})"
                all_images.append(image_text)
                
                # Try to extract context from nearby text
                context = self._extract_context_from_element(img, soup)
                if context:
                    contextual_images[context] = src
                elif alt:
                    contextual_images[alt] = src
                elif title:
                    contextual_images[title] = src
                else:
                    # Use filename as fallback
                    filename = src.split('/')[-1].split('?')[0]
                    contextual_images[filename] = src
        
        # Add contextual images to the text content in a structured way
        if contextual_images:
            text_content += "\n\nCONTEXTUAL IMAGES:\n"
            for context, image_url in contextual_images.items():
                text_content += f"CONTEXT: {context} | IMAGE: {image_url}\n"
        
        # Add all images to the text content
        if all_images:
            text_content += "\n\nALL IMAGE LINKS:\n" + "\n".join(all_images)
        
        # Clean up whitespace
        lines = (line.strip() for line in text_content.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text_content = ' '.join(chunk for chunk in chunks if chunk)
        
        # Don't truncate content - let the LLM handle it with its token limit
        # The LLM can process much more content than we think
        # print(f"Cleaned content length: {len(text_content)} characters")
        # print(f"Found {len(contextual_images)} contextual images and {len(all_images)} total images")
        
        return text_content
    
    def _extract_with_llm(self, content: str, config: ScrapingConfig) -> Dict[str, Any]:
        """Extract data using LLM from cleaned content"""
        # Create prompts
        system_prompt = self._create_system_prompt(config)
        user_prompt = self._create_user_prompt(content, config.url)
        
        try:
            # Get LLM response
            ai_response = self._call_llm(system_prompt, user_prompt)
            
            # Parse and fix JSON response
            return self._parse_llm_response(ai_response)
            
        except Exception as e:
            # print(f"Error calling Gemini API: {e}")
            return {"error": f"API Error: {str(e)}"}
    
    def _create_system_prompt(self, config: ScrapingConfig) -> str:
        """Create system prompt for LLM"""
        return f"""
You are an expert web scraping assistant. Your task is to extract specific information from web page content and format it exactly as requested.

OUTPUT FORMAT (structure only): {json.dumps(config.output_format, indent=2)}

EXTRACTION PARAMETERS: {config.what_to_scrape}

USER PROMPT: {config.prompt}

CRITICAL INSTRUCTIONS:
1. Use the extraction parameters to identify what specific data to look for
2. Follow the user prompt for guidance on how to extract the data
3. Return EXACTLY the JSON structure shown in the output format
4. If a field is not found, use null instead of empty string
5. Do not include any explanations, comments, or additional text
6. Ensure all strings are properly escaped
7. For arrays, return empty array [] if no items found
8. Focus on the main content, ignore navigation, ads, and irrelevant elements
9. Extract ALL instances of the requested data type - DO NOT LIMIT the number of items
10. Maintain the exact field names and structure from the output format
11. If the content doesn't match the expected format, return an empty array for that data type
12. IMPORTANT: Extract every single product/item found on the page, not just a subset
13. Do not truncate or limit the response - include all available data
14. If you see multiple similar items (like products), extract ALL of them
15. If you see images on the page then analyse the image and look for any asked data (like discounts/sales)
16. CRITICAL: Process the ENTIRE content from start to finish - do not stop early
17. If you find 51 banks, return 51 banks. If you find 100 products, return 100 products
18. Do not use any artificial limits - extract everything you can find
19. Look for patterns and repeat the extraction for each instance found
20. Pay special attention to tables, lists, and structured data that might contain multiple items
21. IMPORTANT: Do not truncate your response - ensure you complete the full JSON output
22. If you reach the end of content, make sure to close all JSON brackets properly
23. Count the items as you extract them to ensure you don't miss any
24. The response should contain ALL items found, not a partial list
25. For product lists: Extract EVERY product, do not stop at any arbitrary limit
26. If you see a product grid or list, process ALL items in that grid/list
27. Pay special attention to pagination indicators or "load more" buttons
28. For e-commerce pages: Look for product cards, product containers, and item listings
29. Ensure you process the entire page content before finalizing the response
30. If the content is very long, take your time to extract everything completely
31. CRITICAL: Always extract image links (src attributes) when available
32. Look for IMAGE: sections in the content that contain image URLs
33. For each item, try to match it with the corresponding image link
34. If no specific image is found for an item, use null for the images field
35. Pay attention to alt text and context to match images with content

Example: If output_format shows {{"quotes": [{{"text": "string", "author": "string"}}]}} and what_to_scrape says "Quote text and author names", 
return {{"quotes": [{{"text": "actual quote", "author": "actual author"}}]}}
"""
    
    def _create_user_prompt(self, text_content: str, url: str) -> str:
        """Create user prompt for LLM"""
        return f"""
Web page content from {url}:

{text_content}

Extract the requested information and return it in the exact JSON format specified.
"""
    
    def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """Call the LLM API"""
        # Use gemini-1.5-pro for better handling of large outputs
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
        max_tokens = int(os.getenv("GEMINI_MAX_TOKENS", "100000"))  # Increased to 100k tokens
        temperature = float(os.getenv("GEMINI_TEMPERATURE", "0.1"))
        
        model = genai.GenerativeModel(model_name)
        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=temperature
        )
        
        full_prompt = f"{system_prompt}\n\n{user_prompt}"
        
        # Debug: Log prompt lengths
        print(f"System prompt length: {len(system_prompt)} characters")
        print(f"User prompt length: {len(user_prompt)} characters")
        print(f"Total prompt length: {len(full_prompt)} characters")
        print(f"Max output tokens: {max_tokens}")
        
        try:
            response = model.generate_content(full_prompt, generation_config=generation_config)
            response_text = response.text.strip()
            
            # Debug: Log response length
            print(f"LLM response length: {len(response_text)} characters")
            # print(f"LLM response preview: {response_text[:200]}...")
            

            
            return response_text
        except Exception as e:
            # print(f"LLM API error: {e}")
            # If content is too long, try with a shorter version
            if "content too long" in str(e).lower() or "token limit" in str(e).lower():
                # print("Content too long, trying with truncated version...")
                # Truncate user prompt to fit within limits
                max_user_content = 100000  # Conservative limit
                if len(user_prompt) > max_user_content:
                    truncated_prompt = user_prompt[:max_user_content] + "\n\n[Content truncated due to length]"
                    full_prompt = f"{system_prompt}\n\n{truncated_prompt}"
                    response = model.generate_content(full_prompt, generation_config=generation_config)
                    return response.text.strip()
            raise e
    
    def _parse_llm_response(self, ai_response: str) -> Dict[str, Any]:
        """Parse and fix LLM response"""
        # print(f"Raw LLM response length: {len(ai_response)} characters")
        
        # Remove markdown formatting
        if ai_response.startswith("```json"):
            ai_response = ai_response[7:]
        if ai_response.endswith("```"):
            ai_response = ai_response[:-3]
        
        ai_response = ai_response.strip()
        # print(f"Cleaned response length: {len(ai_response)} characters")
        
        try:
            # Try to parse directly
            parsed_result = json.loads(ai_response)
            #print(f"Successfully parsed JSON with keys: {list(parsed_result.keys())}")
            return parsed_result
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}")
            
            # Try to fix common issues
            try:
                # Fix missing braces
                if ai_response.count('{') > ai_response.count('}'):
                    missing_braces = ai_response.count('{') - ai_response.count('}')
                    completed_response = ai_response + '}' * missing_braces
                    return json.loads(completed_response)
                
                # Fix escaped quotes
                fixed_response = ai_response.replace('\\"', '"')
                return json.loads(fixed_response)
                
            except:
                # Try to extract partial data
                try:
                    objects = re.findall(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', ai_response)
                    if objects:
                        # Try to determine the correct key based on the first object
                        first_obj = objects[0]
                        if '"title"' in first_obj or '"headline"' in first_obj:
                            valid_json = '{"articles": [' + ','.join(objects) + ']}'
                        elif '"text"' in first_obj:
                            valid_json = '{"quotes": [' + ','.join(objects) + ']}'
                        else:
                            valid_json = '{"jobs": [' + ','.join(objects) + ']}'
                        return json.loads(valid_json)
                except:
                    pass
                
                return {"error": "Failed to parse JSON", "raw_response": ai_response}

    def save_to_json(self, data: Dict[str, Any], filename: str = None) -> str:
        """
        Save scraped data to a JSON file
        
        Args:
            data: Data to save
            filename: Optional filename (will generate one if not provided)
            
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ai_scraped_data_{timestamp}.json"
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        filepath = os.path.join(self.data_folder, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath

    def _auto_correct_totals(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Auto-correct total fields to match actual array lengths
        This fixes issues where the LLM sets incorrect total values
        """
        if not isinstance(result, dict):
            return result
        
        corrected_result = result.copy()
        
        # Find all array fields and their lengths
        array_lengths = {}
        for key, value in corrected_result.items():
            if isinstance(value, list):
                array_lengths[key] = len(value)
        
        # Always set the total field to the largest array length for consistency
        if array_lengths:
            largest_array_key = max(array_lengths.keys(), key=lambda k: array_lengths[k])
            largest_length = array_lengths[largest_array_key]
            
            # If there's already a total field, check if it needs correction
            if 'total' in corrected_result:
                current_total = corrected_result['total']
                if current_total != largest_length:
                    print(f"🔄 Auto-correcting total field: {current_total} -> {largest_length} (from {largest_array_key} array)")
                    corrected_result['total'] = largest_length
                else:
                    # print(f"✅ Total field {current_total} correctly matches {largest_array_key} array length")
                    pass
            else:
                # If no total field exists, create one
                # print(f"➕ Adding total field: {largest_length} (from {largest_array_key} array)")
                corrected_result['total'] = largest_length
            
            # Also update any other count-related fields
            for key, length in array_lengths.items():
                if key.lower().endswith('_count') or key.lower().endswith('_total'):
                    if key in corrected_result and corrected_result[key] != length:
                        # print(f"🔄 Auto-correcting {key}: {corrected_result[key]} -> {length}")
                        corrected_result[key] = length
                    elif key not in corrected_result:
                        # print(f"➕ Adding {key} field: {length}")
                        corrected_result[key] = length
        
        # Also check for any other count fields that might be incorrect
        for key, value in corrected_result.items():
            if isinstance(value, (int, float)) and key.lower().endswith(('_count', '_total')):
                # Try to find a matching array
                for array_key, array_length in array_lengths.items():
                    if array_key.lower().replace('_', '') in key.lower() or key.lower().replace('_', '') in array_key.lower():
                        if value != array_length:
                            # print(f"Auto-correcting {key}: {value} -> {array_length}")
                            corrected_result[key] = array_length
                            break
        
        return corrected_result



    def _extract_context_from_element(self, img_element, soup) -> str:
        """
        Extract context from around an image element for any type of content
        """
        # Look for context in nearby elements
        parent = img_element.parent
        for _ in range(3):  # Go up 3 levels in the DOM
            if parent:
                # Look for meaningful text in parent or siblings
                context_text = parent.get_text(strip=True)
                if len(context_text) > 5 and len(context_text) < 300:  # Reasonable context length
                    return context_text
                parent = parent.parent
        
        return ""

def load_config_from_json(config_file: str) -> ScrapingConfig:
    """
    Load scraping configuration from JSON file
    
    Args:
        config_file: Path to JSON configuration file
        
    Returns:
        ScrapingConfig object
    """
    with open(config_file, 'r', encoding='utf-8') as f:
        config_data = json.load(f)
    
    return ScrapingConfig(
        prompt=config_data.get("prompt", ""),
        output_format=config_data.get("output_format", {}),
        what_to_scrape=config_data.get("what_to_scrape", ""),
        url=config_data.get("url", "")
    )

# Example usage
if __name__ == "__main__":
    import sys
    
    # Check if config file is provided as command line argument
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    else:
        # Default to a sample config if none provided
        config_file = "examples/real_news_config.json"
        print(f"No config file specified, using default: {config_file}")
    
    try:
        # Load configuration from JSON file
        config = load_config_from_json(config_file)
        
        # Initialize scraper
        scraper = AIScraper(headless=True)
        
        # Scrape data
        result = scraper.scrape_with_config(config)
        
        # Generate filename based on config
        base_name = os.path.splitext(os.path.basename(config_file))[0]
        saved_file = scraper.save_to_json(result, f"ai_scraped_{base_name}.json")
        
        print(f"\n✅ Scraping completed successfully!")
        print(f"📁 Data saved to: {saved_file}")
        
        # Show preview of extracted data
        if 'data' in result and result['data']:
            data_key = list(result['data'].keys())[0]  # Get first key (jobs, articles, quotes, etc.)
            items = result['data'][data_key]
            print(f"\n📊 Extracted data preview:")
            print(f"Found {len(items)} {data_key}")
            
            if items:
                # print(json.dumps(result['data'], indent=2))
                pass
            else:
                print(f"{{ \"{data_key}\": [] }}")
                pass
        else:
            print(f"\n📊 Extracted data preview:")
            print(json.dumps(result['data'], indent=2))
        
    except FileNotFoundError:
        print(f"❌ Error: Config file '{config_file}' not found!")
        print("Usage: python ai_scraper.py <config_file.json>")
        print("Example: python ai_scraper.py examples/real_news_config.json")
        
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please create a .env file with GEMINI_API_KEY=your_key_here or pass api_key parameter.")
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("Please check your configuration file and try again.") 