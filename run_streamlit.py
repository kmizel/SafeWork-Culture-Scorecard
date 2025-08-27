#!/usr/bin/env python3
"""
Startup script for ScoreCard Streamlit Application
"""

import subprocess
import sys
import os
from pathlib import Path

def check_requirements():
    """Check if required files exist"""
    required_files = [
        'streamlit_app.py',
        'scorecard_questions.csv'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ All required files found")
    return True

def install_requirements():
    """Install Streamlit requirements"""
    print("📦 Installing Streamlit requirements...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements_streamlit.txt"
        ], check=True)
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def start_streamlit():
    """Start the Streamlit application"""
    print("🚀 Starting ScoreCard Streamlit Application...")
    print("=" * 50)
    print("📱 Application will open in your browser")
    print("🔗 URL: http://localhost:8501")
    print("=" * 50)
    print("")
    print("Demo Credentials:")
    print("👤 Admin: admin@scorecard.com / admin123")
    print("👤 Client: john@acme.com / password")
    print("👤 Client: sarah@xyz.com / password")
    print("")
    print("Press Ctrl+C to stop the application")
    print("=" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting Streamlit: {e}")

def main():
    """Main startup function"""
    print("🛡️ ScoreCard Streamlit Application")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("scorecard_questions.csv").exists():
        print("❌ Please run this script from the ScoreCard project directory")
        print("   (The directory containing scorecard_questions.csv)")
        return
    
    # Check requirements
    if not check_requirements():
        return
    
    # Ask if user wants to install requirements
    install_req = input("\n📦 Install Streamlit requirements? (y/n): ").lower().strip()
    if install_req in ['y', 'yes']:
        if not install_requirements():
            return
    
    # Start the application
    start_streamlit()

if __name__ == "__main__":
    main()


