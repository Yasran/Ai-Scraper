# AI Web Scraper API

AI-powered web scraping API with intelligent data extraction capabilities, built with FastAPI following the portfolio-allocator structure.

## Features

- **AI-Powered Extraction**: LLM-based intelligent data extraction using Gemini
- **Async Operations**: Background job processing for long-running tasks
- **Config-Based Scraping**: JSON configuration file support
- **File Upload**: Direct configuration file upload support
- **Job Management**: Track and manage background scraping jobs
- **Comprehensive API**: RESTful API with automatic documentation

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
└── README.md                # This file
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Start the Server

```bash
python start_server.py
```

The server will start on `http://localhost:11001`

## API Endpoints

### Core Endpoints

- `GET /` - API information and available endpoints
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation (ReDoc)

### AI Scraping Endpoints

- `POST /scrape-ai` - AI-powered scraping with prompt
- `POST /scrape-config` - Config-based scraping
- `POST /upload-config` - Upload configuration file and scrape
- `POST /scrape-ai-async` - Start async AI scraping job

### Job Management Endpoints

- `GET /jobs/{job_id}` - Get job status
- `GET /jobs` - List all jobs
- `DELETE /jobs/{job_id}` - Delete job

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

### Async AI Scraping

```python
import requests
import time

# Start async job
url = "http://localhost:11001/scrape-ai-async"
data = {
    "url": "https://example.com",
    "prompt": "Extract all product information",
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
job_id = response.json()["result"]["job_id"]

# Check job status
time.sleep(2)
status_response = requests.get(f"http://localhost:11001/jobs/{job_id}")
job_status = status_response.json()
print(f"Job Status: {job_status['status']}")
```

## Configuration

The application uses `config.py` for centralized configuration management:

- **API Settings**: Title, description, version, root path
- **Server Settings**: Host, port, reload, log level
- **Scraping Settings**: Default timeouts, wait conditions
- **AI Settings**: Model configuration, API keys
- **CORS Settings**: Cross-origin resource sharing
- **File Upload**: Size limits, allowed file types

## Background Jobs

The API supports background job processing for long-running scraping tasks:

1. **Job Creation**: Submit async scraping requests
2. **Job Tracking**: Monitor job progress and status
3. **Job Management**: List, view, and delete jobs
4. **Job Cleanup**: Automatic cleanup of completed jobs

## Error Handling

The API includes comprehensive error handling:

- **Validation Errors**: Pydantic model validation
- **Scraping Errors**: Network, parsing, and extraction errors
- **Job Errors**: Background job failures
- **File Errors**: Upload and configuration file errors

## Development

### Running Tests

```bash
# Test the API structure
python run_example.py
```

### Code Formatting

```bash
black .
```

### Linting

```bash
flake8 .
```

## Deployment

### Using Gunicorn

```bash
gunicorn src.fastapi_server:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:11001
```

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 11001

CMD ["python", "start_server.py"]
```

## API Documentation

For complete endpoint documentation, see [ENDPOINTS.md](ENDPOINTS.md).

### Interactive Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:11001/docs
- **ReDoc**: http://localhost:11001/redoc

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License. 