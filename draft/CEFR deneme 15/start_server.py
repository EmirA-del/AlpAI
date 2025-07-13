#!/usr/bin/env python3
"""
Start script for CEFR API Server
Ensures all dependencies are installed and starts the Flask server
"""

import os
import sys
import subprocess
import importlib

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 6):
        print("❌ Python 3.6 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version_info.major}.{sys.version_info.minor}")
    return True

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'flask', 'flask_cors', 'nltk', 'sklearn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} (missing)")
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install'
            ] + missing_packages)
            print("✅ Dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            print("   Try manually running: pip install flask flask-cors nltk scikit-learn")
            return False
    
    return True

def download_nltk_data():
    """Download required NLTK data"""
    print("📥 Downloading NLTK data...")
    try:
        import nltk
        nltk.download('punkt', quiet=True)
        nltk.download('averaged_perceptron_tagger', quiet=True)
        print("✅ NLTK data downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to download NLTK data: {e}")
        return False

def start_api_server():
    """Start the CEFR API server"""
    print("\n🚀 Starting CEFR API Server...")
    print("   Server will run on: http://localhost:5000")
    print("   Press Ctrl+C to stop the server")
    print("   Open input.html in your browser to test the integration")
    print("=" * 60)
    
    try:
        # Import and run the API server
        from cefr_api import app
        app.run(host='0.0.0.0', port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Failed to start server: {e}")
        print("   Try running directly: python cefr_api.py")

def main():
    """Main function to start the server with all checks"""
    print("🔧 CEFR API Server Startup\n")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check and install dependencies
    print("\n📋 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    # Download NLTK data
    if not download_nltk_data():
        print("⚠️  NLTK data download failed, but continuing...")
    
    # Start the server
    start_api_server()

if __name__ == "__main__":
    main() 