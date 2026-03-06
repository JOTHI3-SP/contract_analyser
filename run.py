#!/usr/bin/env python3
"""
Contract Guardian AI - Startup Script
Run this to start the application
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        return False

def run_app():
    """Run the Streamlit app"""
    print("Starting Contract Guardian AI...")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error running app: {e}")

if __name__ == "__main__":
    print("🤖 Contract Guardian AI Setup")
    print("=" * 40)
    
    # Check if requirements are installed
    try:
        import streamlit
        print("✅ Streamlit found")
    except ImportError:
        print("📦 Installing requirements...")
        if not install_requirements():
            sys.exit(1)
    
    print("\n🚀 Starting application...")
    print("Note: First run will download AI models (~1-2GB)")
    print("This may take several minutes...")
    print("\nPress Ctrl+C to stop the application")
    print("=" * 40)
    
    run_app()