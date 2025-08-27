#!/usr/bin/env python3
"""
Installation Script for Supplemental Form Scraper Tool
Automates the setup process for the scraping tool
"""

import os
import sys
import subprocess
import platform
import json
from pathlib import Path

def print_banner():
    """Print installation banner"""
    print("=" * 60)
    print("   Supplemental Form Scraper Tool - Installation")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        sys.exit(1)
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    print()

def install_pip_packages():
    """Install required pip packages"""
    print("Installing Python packages...")
    
    # Read requirements from requirements.txt
    try:
        with open('requirements.txt', 'r') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        print("❌ Error: requirements.txt not found")
        sys.exit(1)
    
    # Install packages
    for package in requirements:
        print(f"   Installing {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"   ✅ {package} installed successfully")
        except subprocess.CalledProcessError:
            print(f"   ❌ Failed to install {package}")
            return False
    
    print("✅ All Python packages installed successfully")
    print()
    return True

def install_spacy_model():
    """Install SpaCy English model"""
    print("Installing SpaCy English model...")
    try:
        subprocess.check_call([sys.executable, '-m', 'spacy', 'download', 'en_core_web_sm'])
        print("✅ SpaCy English model installed successfully")
    except subprocess.CalledProcessError:
        print("⚠️  Warning: Failed to install SpaCy English model")
        print("   You can install it manually later with: python -m spacy download en_core_web_sm")
    print()

def check_tesseract():
    """Check if Tesseract OCR is available"""
    print("Checking Tesseract OCR...")
    
    system = platform.system().lower()
    
    if system == "windows":
        # Check if tesseract is in PATH
        try:
            subprocess.run(['tesseract', '--version'], capture_output=True, check=True)
            print("✅ Tesseract OCR found in PATH")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("⚠️  Tesseract OCR not found")
            print("   Download from: https://github.com/UB-Mannheim/tesseract/wiki")
            print("   Add to PATH after installation")
    
    elif system == "darwin":  # macOS
        try:
            subprocess.run(['tesseract', '--version'], capture_output=True, check=True)
            print("✅ Tesseract OCR found")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("⚠️  Tesseract OCR not found")
            print("   Install with: brew install tesseract")
    
    elif system == "linux":
        try:
            subprocess.run(['tesseract', '--version'], capture_output=True, check=True)
            print("✅ Tesseract OCR found")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("⚠️  Tesseract OCR not found")
            print("   Install with: sudo apt-get install tesseract-ocr")
    
    print()

def create_directories():
    """Create necessary directories"""
    print("Creating directories...")
    
    directories = ['uploads', 'output', 'temp', 'templates']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ Created directory: {directory}")
    
    print()

def create_sample_config():
    """Create sample configuration if it doesn't exist"""
    print("Checking configuration...")
    
    if not os.path.exists('config.json'):
        print("Creating sample configuration file...")
        
        sample_config = {
            "extraction": {
                "min_confidence": 0.7,
                "max_text_length": 10000,
                "supported_formats": [".pdf", ".docx", ".doc", ".txt", ".jpg", ".jpeg", ".png", ".xlsx", ".csv"],
                "batch_size": 10,
                "timeout_seconds": 30
            },
            "ai_models": {
                "use_spacy": True,
                "use_transformers": True,
                "model_name": "en_core_web_sm",
                "confidence_threshold": 0.8,
                "max_tokens": 512
            },
            "output": {
                "format": "json",
                "include_raw_text": False,
                "save_metadata": True,
                "compress_output": False,
                "backup_original": True
            },
            "safety_criteria": {
                "enable_all_categories": True,
                "custom_patterns": {},
                "weight_high_impact": 1.2,
                "weight_critical_impact": 1.5,
                "minimum_evidence_count": 1
            },
            "logging": {
                "level": "INFO",
                "file_output": True,
                "console_output": True,
                "max_file_size": "10MB",
                "backup_count": 5
            },
            "processing": {
                "parallel_processing": True,
                "max_workers": 4,
                "memory_limit_mb": 1024,
                "temp_directory": "./temp"
            }
        }
        
        with open('config.json', 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        print("✅ Sample configuration created: config.json")
    else:
        print("✅ Configuration file already exists: config.json")
    
    print()

def test_installation():
    """Test the installation"""
    print("Testing installation...")
    
    try:
        # Test importing main modules
        import PyPDF2
        import docx
        from PIL import Image
        import pandas as pd
        import openpyxl
        
        print("   ✅ Core document processing libraries imported successfully")
        
        # Test optional AI libraries
        try:
            import spacy
            print("   ✅ SpaCy imported successfully")
        except ImportError:
            print("   ⚠️  SpaCy not available (optional)")
        
        try:
            import transformers
            print("   ✅ Transformers imported successfully")
        except ImportError:
            print("   ⚠️  Transformers not available (optional)")
        
        # Test main scraper
        try:
            from supplemental_form_scraper import DocumentProcessor
            print("   ✅ Main scraper module imported successfully")
        except ImportError as e:
            print(f"   ❌ Failed to import main scraper: {e}")
            return False
        
        print("✅ Installation test completed successfully")
        return True
        
    except ImportError as e:
        print(f"❌ Installation test failed: {e}")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("=" * 60)
    print("   Installation Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print()
    print("1. Command Line Usage:")
    print("   python supplemental_form_scraper.py --help")
    print("   python supplemental_form_scraper.py document.pdf -o ./output")
    print()
    print("2. Web Interface:")
    print("   python web_scraper_interface.py")
    print("   Then open: http://localhost:5000")
    print()
    print("3. Configuration:")
    print("   Edit config.json to customize settings")
    print()
    print("4. Documentation:")
    print("   Read README.md for detailed usage instructions")
    print()
    print("5. Optional Setup:")
    print("   - Install Tesseract OCR for image processing")
    print("   - Configure AI models for enhanced analysis")
    print()
    print("For support, check the README.md file or create an issue in the repository.")
    print()

def main():
    """Main installation function"""
    print_banner()
    
    # Check Python version
    check_python_version()
    
    # Install pip packages
    if not install_pip_packages():
        print("❌ Installation failed during package installation")
        sys.exit(1)
    
    # Install SpaCy model
    install_spacy_model()
    
    # Check Tesseract
    check_tesseract()
    
    # Create directories
    create_directories()
    
    # Create sample config
    create_sample_config()
    
    # Test installation
    if not test_installation():
        print("❌ Installation test failed")
        sys.exit(1)
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()
