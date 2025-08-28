import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Data paths
DATA_PATH = BASE_DIR / 'data'
SCRAPED_DATA_PATH = DATA_PATH / 'scraped'
CONFIGS_PATH = DATA_PATH / 'configs'

# Ensure directories exist
SCRAPED_DATA_PATH.mkdir(parents=True, exist_ok=True)
CONFIGS_PATH.mkdir(parents=True, exist_ok=True)

# API Configuration
API_TITLE = "Web Scraper API"
API_DESCRIPTION = "AI-powered web scraping with universal scraping capabilities"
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

# AI Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEFAULT_AI_MODEL = "gemini-pro"

# CORS Configuration
CORS_ORIGINS = ["*"]
CORS_CREDENTIALS = True
CORS_METHODS = ["*"]
CORS_HEADERS = ["*"]

# Background Jobs Configuration
MAX_BACKGROUND_JOBS = 100
JOB_CLEANUP_INTERVAL = 3600  # 1 hour in seconds

# File Upload Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_FILE_TYPES = [".json", ".txt"]

# Logging Configuration
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"
