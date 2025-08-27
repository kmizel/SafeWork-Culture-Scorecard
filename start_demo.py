#!/usr/bin/env python3
"""
Startup script for ScoreCard Demo
Runs both the HTML demo server and the Python scraper server
"""

import subprocess
import sys
import time
import threading
import webbrowser
from pathlib import Path

def start_scraper_server():
    """Start the Python scraper server"""
    print("Starting Python Scraper Server...")
    try:
        subprocess.run([sys.executable, "scraper_server.py"], check=True)
    except KeyboardInterrupt:
        print("\nScraper server stopped.")
    except Exception as e:
        print(f"Error starting scraper server: {e}")

def start_html_server():
    """Start the HTML demo server"""
    print("Starting HTML Demo Server...")
    try:
        # Use Python's built-in HTTP server
        subprocess.run([sys.executable, "-m", "http.server", "3000"], check=True)
    except KeyboardInterrupt:
        print("\nHTML server stopped.")
    except Exception as e:
        print(f"Error starting HTML server: {e}")

def main():
    print("ScoreCard Demo Startup")
    print("=" * 50)
    
    # Check if required files exist
    if not Path("demo.html").exists():
        print("Error: demo.html not found!")
        return
    
    if not Path("scraper_server.py").exists():
        print("Error: scraper_server.py not found!")
        return
    
    print("Starting servers...")
    print("- HTML Demo: http://localhost:3000")
    print("- Scraper API: http://localhost:5001")
    print("=" * 50)
    
    # Start scraper server in a separate thread
    scraper_thread = threading.Thread(target=start_scraper_server, daemon=True)
    scraper_thread.start()
    
    # Wait a moment for scraper server to start
    time.sleep(2)
    
    # Open browser
    print("Opening browser...")
    webbrowser.open("http://localhost:3000/demo.html")
    
    # Start HTML server in main thread
    start_html_server()

if __name__ == "__main__":
    main()
