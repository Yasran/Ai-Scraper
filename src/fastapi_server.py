from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, List, Union
import uvicorn
import json
import os
from datetime import datetime
import uuid

# Import our scrapers
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_scraper import AIScraper, ScrapingConfig

app = FastAPI(
    title="AI Web Scraper API",
    description="AI-powered web scraping with intelligent data extraction capabilities",
    version="1.0.0",
    # root_path="/api/v1/planes/agent-plane/web-scraper"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI scraper
ai_scraper = AIScraper(headless=True)

# Global storage for background jobs
background_jobs = {}

# Pydantic models for request/response
class AIScrapingRequest(BaseModel):
    url: HttpUrl = Field(..., description="URL to scrape")
    prompt: str = Field(..., description="AI prompt for data extraction")
    output_format: Dict[str, Any] = Field(..., description="Expected output format")
    what_to_scrape: str = Field(..., description="Description of what to scrape")
    use_playwright: Optional[bool] = Field(default=True, description="Use Playwright for dynamic content")
    headless: bool = Field(True, description="Run browser in headless mode")

class ConfigScrapingRequest(BaseModel):
    config: Dict[str, Any] = Field(..., description="Scraping configuration object")

class ScrapingResponse(BaseModel):
    success: bool = Field(..., description="Whether scraping was successful")
    data: Dict[str, Any] = Field(..., description="Scraped data")
    metadata: Dict[str, Any] = Field(..., description="Scraping metadata")
    timestamp: str = Field(..., description="Timestamp of scraping")
    job_id: Optional[str] = Field(None, description="Job ID for async operations")

class JobStatus(BaseModel):
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status (pending, running, completed, failed)")
    progress: Optional[float] = Field(None, ge=0, le=100, description="Progress percentage")
    result: Optional[Dict[str, Any]] = Field(None, description="Job result")
    error: Optional[str] = Field(None, description="Error message if failed")
    created_at: str = Field(..., description="Job creation timestamp")
    completed_at: Optional[str] = Field(None, description="Job completion timestamp")

class APIResponse(BaseModel):
    status: str = Field(..., description="Response status")
    result: Dict[str, Any] = Field(..., description="Response result")

def load_config_from_json(config_data: Union[str, Dict[str, Any]]) -> ScrapingConfig:
    """
    Load scraping configuration from JSON file or dictionary
    
    Args:
        config_data: Either a file path (str) or configuration dictionary
        
    Returns:
        ScrapingConfig object
    """
    if isinstance(config_data, str):
        # Handle file path
        with open(config_data, 'r', encoding='utf-8') as f:
            config_dict = json.load(f)
    else:
        # Handle dictionary
        config_dict = config_data
    
    return ScrapingConfig(
        prompt=config_dict.get("prompt", ""),
        output_format=config_dict.get("output_format", {}),
        what_to_scrape=config_dict.get("what_to_scrape", ""),
        url=config_dict.get("url", "")
    )



@app.get("/api/v1/planes/agent-plane/web-scraper/")
async def root():
    return {"message": "AI Web Scraper API", "version": "1.0.0", "base_path": "/api/v1/planes/agent-plane/web-scraper/"}

@app.get("/api/v1/planes/agent-plane/web-scraper/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/v1/planes/agent-plane/web-scraper/scrape-ai", response_model=APIResponse)
async def scrape_with_ai(request: AIScrapingRequest):
    """
    Scrape website using AI-powered extraction
    """
    try:
        # Create scraping config
        config = ScrapingConfig(
            url=str(request.url),
            prompt=request.prompt,
            output_format=request.output_format,
            what_to_scrape=request.what_to_scrape
        )
        
        # Perform AI scraping
        result = await ai_scraper.scrape_with_config(
            config=config,
            use_playwright=request.use_playwright
        )
        
        return APIResponse(
            status="success",
            result={
                "success": True,
                "data": result.get("data", {}),
                "metadata": {
                    "url": str(request.url),
                    "prompt": request.prompt,
                    "method": "ai_scraper"
                },
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/planes/agent-plane/web-scraper/scrape-config", response_model=APIResponse)
async def scrape_with_config(request: ConfigScrapingRequest):
    """
    Scrape using a configuration object sent in the request body
    """
    try:
        # Load config from request
        config = load_config_from_json(request.config)
        
        # Perform scraping
        result = await ai_scraper.scrape_with_config(config)
        
        return APIResponse(
            status="success",
            result={
                "success": True,
                "data": result.get("data", {}),
                "metadata": {
                    "url": config.url,
                    "method": "config_scraper"
                },
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/planes/agent-plane/web-scraper/upload-config", response_model=APIResponse)
async def upload_config_file(file: UploadFile = File(...)):
    """
    Upload a JSON configuration file and scrape based on it
    """
    try:
        # Read and parse config file
        content = await file.read()
        config_data = json.loads(content.decode())
        
        # Load config
        config = load_config_from_json(config_data)
        
        # Perform scraping
        result = await ai_scraper.scrape_with_config(config)
        
        return APIResponse(
            status="success",
            result={
                "success": True,
                "data": result.get("data", {}),
                "metadata": {
                    "url": config.url,
                    "filename": file.filename,
                    "method": "upload_config"
                },
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/planes/agent-plane/web-scraper/scrape-ai-async", response_model=APIResponse)
async def scrape_ai_async(request: AIScrapingRequest, background_tasks: BackgroundTasks):
    """
    Start an asynchronous AI scraping job
    """
    try:
        job_id = str(uuid.uuid4())
        
        # Initialize job status
        background_jobs[job_id] = {
            "job_id": job_id,
            "status": "pending",
            "progress": 0.0,
            "result": None,
            "error": None,
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        
        # Add background task
        background_tasks.add_task(run_async_ai_scraping, job_id, request)
        
        return APIResponse(
            status="success",
            result={
                "job_id": job_id,
                "status": "pending",
                "message": "AI scraping job started"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/planes/agent-plane/web-scraper/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get the status of a background job
    """
    if job_id not in background_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatus(**background_jobs[job_id])

@app.get("/api/v1/planes/agent-plane/web-scraper/jobs")
async def list_jobs():
    """
    List all background jobs
    """
    return {
        "jobs": list(background_jobs.values()),
        "total": len(background_jobs)
    }

@app.delete("/api/v1/planes/agent-plane/web-scraper/jobs/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a background job
    """
    if job_id not in background_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del background_jobs[job_id]
    return {"message": "Job deleted successfully"}

@app.get("/api/v1/planes/agent-plane/web-scraper/docs")
async def get_docs():
    """
    Redirect to FastAPI automatic documentation
    """
    return {"docs_url": "/docs", "redoc_url": "/redoc"}

# Background task functions
async def run_async_ai_scraping(job_id: str, request: AIScrapingRequest):
    """Background task for async AI scraping"""
    try:
        background_jobs[job_id]["status"] = "running"
        background_jobs[job_id]["progress"] = 25.0
        
        # Create scraping config
        config = ScrapingConfig(
            url=str(request.url),
            prompt=request.prompt,
            output_format=request.output_format,
            what_to_scrape=request.what_to_scrape
        )
        
        # Perform AI scraping
        result = await ai_scraper.scrape_with_config(
            config=config,
            use_playwright=request.use_playwright
        )
        
        background_jobs[job_id]["progress"] = 100.0
        background_jobs[job_id]["status"] = "completed"
        background_jobs[job_id]["result"] = result
        background_jobs[job_id]["completed_at"] = datetime.now().isoformat()
        
    except Exception as e:
        background_jobs[job_id]["status"] = "failed"
        background_jobs[job_id]["error"] = str(e)
        background_jobs[job_id]["completed_at"] = datetime.now().isoformat()

# Server startup is handled by start_server.py
# This file is designed to be imported as a module
