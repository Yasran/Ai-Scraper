#!/usr/bin/env python3
"""
Setup script for AI Web Scraper
Helps users configure their Gemini API key and install dependencies
"""

import os
import sys
import subprocess
import shutil

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_env_file():
    """Set up the .env file"""
    print("\n🔧 Setting up environment configuration...")
    
    if os.path.exists(".env"):
        print("⚠️  .env file already exists")
        response = input("Do you want to overwrite it? (y/N): ").lower()
        if response != 'y':
            print("Skipping .env setup")
            return True
    
    if not os.path.exists("env_template.txt"):
        print("❌ env_template.txt not found")
        return False
    
    try:
        shutil.copy("env_template.txt", ".env")
        print("✅ .env file created from template")
        
        # Ask for API key
        print("\n🔑 Gemini API Key Setup:")
        print("You need to add your Gemini API key to the .env file.")
        print("Get your API key from: https://makersuite.google.com/app/apikey")
        
        api_key = input("Enter your Gemini API key (or press Enter to skip): ").strip()
        
        if api_key:
            # Update .env file with the API key
            with open(".env", "r") as f:
                content = f.read()
            
            content = content.replace("your_gemini_api_key_here", api_key)
            
            with open(".env", "w") as f:
                f.write(content)
            
            print("✅ API key added to .env file")
        else:
            print("⚠️  Please edit .env file manually and add your API key")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def install_playwright_browsers():
    """Install Playwright browsers"""
    print("\n🌐 Installing Playwright browsers...")
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install"])
        print("✅ Playwright browsers installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Playwright browsers: {e}")
        return False

def run_tests():
    """Run basic tests"""
    print("\n🧪 Running basic tests...")
    try:
        subprocess.check_call([sys.executable, "run_example.py"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Tests failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 AI Web Scraper Setup")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Setup environment file
    if not setup_env_file():
        print("❌ Setup failed during environment configuration")
        sys.exit(1)
    
    # Install Playwright browsers
    if not install_playwright_browsers():
        print("⚠️  Playwright browsers installation failed, but setup can continue")
    
    # Run tests
    print("\n🧪 Running basic tests...")
    print("Note: Tests will fail if API key is not configured")
    try:
        run_tests()
    except:
        print("⚠️  Tests skipped or failed")
    
    print("\n🎉 Setup completed!")
    print("\n📝 Next steps:")
    print("1. Start the server: python start_server.py")
    print("2. Access API docs: http://localhost:11001/docs")
    print("3. Run examples: python run_example.py")
    print("\n📚 Documentation:")
    print("- README.md: Project overview and usage")
    print("- ENDPOINTS.md: Complete API documentation")
    print("- FASTAPI_STRUCTURE.md: Architecture details")

if __name__ == "__main__":
    main() 