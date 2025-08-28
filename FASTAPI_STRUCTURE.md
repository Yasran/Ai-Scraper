# AI Web Scraper FastAPI Structure

This document outlines the FastAPI structure for the AI web-scraper project, following the portfolio-allocator pattern.

## Overview

The web-scraper has been restructured to use FastAPI with a clean, modular architecture that focuses exclusively on AI-powered scraping capabilities.

## Project Structure

```
web-scraper/
├── src/
│   └── fastapi_server.py      # Main FastAPI application
├── data/
│   ├── scraped/               # Scraped data storage
│   └── configs/               # Configuration files
├── examples/
│   └── sample_config.json     # Sample configuration
├── ai_scraper.py             # AI-powered scraper
├── config.py                 # Configuration settings
├── start_server.py           # Server startup script
├── requirements.txt          # Python dependencies
├── run_example.py            # Example usage script
├── ENDPOINTS.md              # Complete endpoint documentation
└── README.md                # Project documentation
```

## Key Components

### 1. FastAPI Server (`src/fastapi_server.py`)

The main FastAPI application that provides:

- **RESTful API endpoints** for AI scraping operations
- **Pydantic models** for request/response validation
- **Background job processing** for async operations
- **Comprehensive error handling**
- **Automatic API documentation**

#### Key Endpoints:

- `GET /` - API information and available endpoints
- `GET /health` - Health check
- `POST /scrape-ai` - AI-powered scraping with prompt
- `POST /scrape-config` - Config-based scraping
- `POST /upload-config` - Upload configuration file
- `POST /scrape-ai-async` - Async AI scraping
- `GET /jobs/{job_id}` - Get job status
- `GET /jobs` - List all jobs
- `DELETE /jobs/{job_id}` - Delete job

### 2. Configuration (`config.py`)

Centralized configuration management:

```python
# API Configuration
API_TITLE = "AI Web Scraper API"
API_DESCRIPTION = "AI-powered web scraping with intelligent data extraction capabilities"
API_VERSION = "1.0.0"
ROOT_PATH = "/api/v1/planes/agent-plane/web-scraper"

# Server Configuration
HOST = "0.0.0.0"
PORT = 11001
RELOAD = True
LOG_LEVEL = "info"

# Scraping Configuration
DEFAULT_TIMEOUT = 20000
DEFAULT_WAIT_UNTIL = "networkidle"
DEFAULT_HEADLESS = True
```

### 3. Server Startup (`start_server.py`)

Simple startup script following the portfolio-allocator pattern:

```python
#!/usr/bin/env python3
"""
Startup script for AI Web Scraper FastAPI Server
"""

import uvicorn
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Starting AI Web Scraper FastAPI Server...")
    print("📖 API Documentation will be available at: http://localhost:11001/docs")
    print("🔍 Alternative docs at: http://localhost:11001/redoc")
    print("🏥 Health check at: http://localhost:11001/health")
    print("=" * 60)
    
    uvicorn.run(
        "src.fastapi_server:app",
        host="0.0.0.0",
        port=11001,
        reload=True,
        log_level="info"
    )
```

## Pydantic Models

### Request Models

```python
class AIScrapingRequest(BaseModel):
    url: HttpUrl = Field(..., description="URL to scrape")
    prompt: str = Field(..., description="AI prompt for data extraction")
    output_format: Dict[str, Any] = Field(..., description="Expected output format")
    what_to_scrape: str = Field(..., description="Description of what to scrape")
    use_playwright: bool = Field(True, description="Use Playwright for dynamic content")
    headless: bool = Field(True, description="Run browser in headless mode")

class ConfigScrapingRequest(BaseModel):
    config: Dict[str, Any] = Field(..., description="Scraping configuration object")
```

### Response Models

```python
class APIResponse(BaseModel):
    status: str = Field(..., description="Response status")
    result: Dict[str, Any] = Field(..., description="Response result")

class JobStatus(BaseModel):
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status (pending, running, completed, failed)")
    progress: Optional[float] = Field(None, ge=0, le=100, description="Progress percentage")
    result: Optional[Dict[str, Any]] = Field(None, description="Job result")
    error: Optional[str] = Field(None, description="Error message if failed")
    created_at: str = Field(..., description="Job creation timestamp")
    completed_at: Optional[str] = Field(None, description="Job completion timestamp")
```

## Usage Examples

### AI-Powered Scraping

```python
import requests

url = "http://localhost:11001/scrape-ai"
data = {
    "url": "https://example.com",
    "prompt": "Extract all product information including name, price, and description",
    "output_format": {
        "products": [
            {
                "name": "string",
                "price": "string",
                "description": "string"
            }
        ]
    },
    "what_to_scrape": "Product information from e-commerce page",
    "use_playwright": True,
    "headless": True
}

response = requests.post(url, json=data)
result = response.json()
```

### Config-Based Scraping

```python
import requests

url = "http://localhost:11001/scrape-config"
data = {
    "config": {
        "url": "https://example.com",
        "prompt": "Extract article content and metadata",
        "output_format": {
            "title": "string",
            "content": "string",
            "author": "string",
            "date": "string"
        },
        "what_to_scrape": "Article content and metadata"
    }
}

response = requests.post(url, json=data)
result = response.json()
```

## Background Jobs

The API supports background job processing for long-running scraping tasks:

1. **Job Creation**: Submit async scraping requests
2. **Job Tracking**: Monitor job progress and status
3. **Job Management**: List, view, and delete jobs
4. **Job Cleanup**: Automatic cleanup of completed jobs

### Example Async Job

```python
# Start async job
response = requests.post("http://localhost:11001/scrape-ai-async", json=scraping_data)
job_id = response.json()["result"]["job_id"]

# Check job status
status_response = requests.get(f"http://localhost:11001/jobs/{job_id}")
job_status = status_response.json()
```

## Error Handling

The API includes comprehensive error handling:

- **Validation Errors**: Pydantic model validation
- **Scraping Errors**: Network, parsing, and extraction errors
- **Job Errors**: Background job failures
- **File Errors**: Upload and configuration file errors

## Development

### Running the Server

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python start_server.py
```

### Testing

```bash
# Test the structure
python run_example.py
```

### API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:11001/docs
- **ReDoc**: http://localhost:11001/redoc

## Migration from Old Structure

The new structure maintains backward compatibility while providing:

1. **Cleaner Architecture**: Separation of concerns with dedicated modules
2. **Better Error Handling**: Comprehensive error responses
3. **Improved Documentation**: Automatic API documentation
4. **Enhanced Testing**: Built-in test scripts
5. **Background Processing**: Async job support
6. **Configuration Management**: Centralized configuration
7. **AI-Focused**: Exclusive focus on AI-powered scraping

## Next Steps

1. **Install Dependencies**: `pip install -r requirements.txt`
2. **Set Environment Variables**: Create `.env` file with `GEMINI_API_KEY`
3. **Start Server**: `python start_server.py`
4. **Test API**: Use the provided test scripts
5. **Explore Documentation**: Visit http://localhost:11001/docs

## Contributing

When adding new features:

1. **Add Models**: Update Pydantic models in `fastapi_server.py`
2. **Add Endpoints**: Create new endpoint functions
3. **Update Tests**: Add corresponding test cases
4. **Update Documentation**: Update this document and README
5. **Test Thoroughly**: Use the provided test scripts
