#!/usr/bin/env python3
"""
Startup script for Web Scraper FastAPI Server
"""

import uvicorn
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Starting Web Scraper FastAPI Server...")
    print("📖 API Documentation will be available at: http://localhost:11001/docs")
    print("🔍 Alternative docs at: http://localhost:11001/redoc")
    print("🏥 Health check at: http://localhost:11001/health")
    print("=" * 60)
    
    uvicorn.run(
        "src.fastapi_server:app",
        host="0.0.0.0",
        port=11001,
        reload=False,
        log_level="info"
    )
