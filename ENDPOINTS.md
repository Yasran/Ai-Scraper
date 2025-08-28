# AI Web Scraper API Endpoints

This document provides a comprehensive overview of all available endpoints in the AI Web Scraper API.

## Base URL
```
http://localhost:11001
```

## API Information
- **Title**: AI Web Scraper API
- **Description**: AI-powered web scraping with intelligent data extraction capabilities
- **Version**: 1.0.0
- **Root Path**: `/api/v1/planes/agent-plane/web-scraper`

## Endpoints Overview

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API information and available endpoints |
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Interactive API documentation (Swagger UI) |
| `GET` | `/redoc` | Alternative API documentation (ReDoc) |

### AI Scraping Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/scrape-ai` | AI-powered scraping with prompt |
| `POST` | `/scrape-config` | Config-based scraping |
| `POST` | `/upload-config` | Upload configuration file and scrape |
| `POST` | `/scrape-ai-async` | Start async AI scraping job |

### Job Management Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/jobs/{job_id}` | Get job status |
| `GET` | `/jobs` | List all jobs |
| `DELETE` | `/jobs/{job_id}` | Delete job |

## Detailed Endpoint Documentation

### 1. Root Endpoint

**GET** `/`

Returns API information and available endpoints.

**Response:**
```json
{
  "message": "AI Web Scraper API",
  "version": "1.0.0",
  "root_path": "/api/v1/planes/agent-plane/web-scraper",
  "endpoints": {
    "ai_scraper": "/scrape-ai",
    "config_scraper": "/scrape-config",
    "upload_config": "/upload-config",
    "health": "/health",
    "jobs": "/jobs/{job_id}"
  }
}
```

### 2. Health Check

**GET** `/health`

Returns the health status of the API.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

### 3. AI Scraping

**POST** `/scrape-ai`

Scrape website using AI-powered extraction.

**Request Body:**
```json
{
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
  "use_playwright": true,
  "headless": true
}
```

**Response:**
```json
{
  "status": "success",
  "result": {
    "success": true,
    "data": {
      "products": [
        {
          "name": "Sample Product",
          "price": "$99.99",
          "description": "A sample product description"
        }
      ]
    },
    "metadata": {
      "url": "https://example.com",
      "prompt": "Extract all product information...",
      "method": "ai_scraper"
    },
    "timestamp": "2024-01-15T10:30:00.000Z"
  }
}
```

### 4. Config-Based Scraping

**POST** `/scrape-config`

Scrape using a configuration object sent in the request body.

**Request Body:**
```json
{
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
```

**Response:**
```json
{
  "status": "success",
  "result": {
    "success": true,
    "data": {
      "title": "Sample Article",
      "content": "Article content here...",
      "author": "John Doe",
      "date": "2024-01-15"
    },
    "metadata": {
      "url": "https://example.com",
      "method": "config_scraper"
    },
    "timestamp": "2024-01-15T10:30:00.000Z"
  }
}
```

### 5. Upload Configuration File

**POST** `/upload-config`

Upload a JSON configuration file and scrape based on it.

**Request:** Multipart form data with file upload

**Response:**
```json
{
  "status": "success",
  "result": {
    "success": true,
    "data": {
      "extracted_data": "..."
    },
    "metadata": {
      "url": "https://example.com",
      "filename": "config.json",
      "method": "upload_config"
    },
    "timestamp": "2024-01-15T10:30:00.000Z"
  }
}
```

### 6. Async AI Scraping

**POST** `/scrape-ai-async`

Start an asynchronous AI scraping job.

**Request Body:** Same as `/scrape-ai`

**Response:**
```json
{
  "status": "success",
  "result": {
    "job_id": "123e4567-e89b-12d3-a456-426614174000",
    "status": "pending",
    "message": "AI scraping job started"
  }
}
```

### 7. Get Job Status

**GET** `/jobs/{job_id}`

Get the status of a background job.

**Response:**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "progress": 100.0,
  "result": {
    "data": {
      "extracted_data": "..."
    }
  },
  "error": null,
  "created_at": "2024-01-15T10:30:00.000Z",
  "completed_at": "2024-01-15T10:32:00.000Z"
}
```

### 8. List All Jobs

**GET** `/jobs`

List all background jobs.

**Response:**
```json
{
  "jobs": [
    {
      "job_id": "123e4567-e89b-12d3-a456-426614174000",
      "status": "completed",
      "progress": 100.0,
      "result": {...},
      "error": null,
      "created_at": "2024-01-15T10:30:00.000Z",
      "completed_at": "2024-01-15T10:32:00.000Z"
    }
  ],
  "total": 1
}
```

### 9. Delete Job

**DELETE** `/jobs/{job_id}`

Delete a background job.

**Response:**
```json
{
  "message": "Job deleted successfully"
}
```

## Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

Common HTTP status codes:
- `200` - Success
- `400` - Bad Request (validation errors, scraping errors)
- `404` - Not Found (job not found)
- `422` - Validation Error (invalid request body)
- `500` - Internal Server Error

## Usage Examples

### Python Example

```python
import requests

# AI Scraping
url = "http://localhost:11001/scrape-ai"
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
result = response.json()
print(result)
```

### cURL Example

```bash
# AI Scraping
curl -X POST "http://localhost:11001/scrape-ai" \
  -H "Content-Type: application/json" \
  -d '{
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
    "use_playwright": true,
    "headless": true
  }'
```

## Configuration Files

The API supports JSON configuration files for complex scraping tasks. Example configuration:

```json
{
  "url": "https://quotes.toscrape.com/",
  "prompt": "Extract all quotes and their authors from this quotes website.",
  "output_format": {
    "quotes": [
      {
        "text": "string",
        "author": "string",
        "tags": ["string"]
      }
    ]
  },
  "what_to_scrape": "Quote text from .quote elements, author names from .author elements"
}
```

## Notes

- All timestamps are in ISO 8601 format
- The API uses UTC timezone
- File uploads are limited to 10MB
- Background jobs are stored in memory and will be lost on server restart
- The API automatically handles retries and error recovery for scraping operations
