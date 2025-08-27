#!/usr/bin/env python3
"""
Test script to verify insured name extraction from documents
"""

import requests
import json

def test_insured_extraction():
    """Test the insured name extraction functionality"""
    
    # Test the health endpoint first
    try:
        response = requests.get('http://localhost:5001/api/health')
        if response.status_code == 200:
            print("✅ Scraper server is running")
        else:
            print("❌ Scraper server health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to scraper server. Make sure it's running on localhost:5001")
        return
    
    # Test with the insured document
    try:
        with open('test_insured_document.txt', 'rb') as f:
            files = {'file': ('test_insured_document.txt', f, 'text/plain')}
            response = requests.post('http://localhost:5001/api/process-document', files=files)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Document processed successfully")
            print(f"📄 Company Name: {result.get('company_name', 'Not found')}")
            print(f"🛡️  Insured Name: {result.get('insured_name', 'Not found')}")
            print(f"📊 Extracted Answers: {len(result.get('extracted_answers', {}))}")
            
            # Verify insured name extraction
            if result.get('insured_name') == 'ABC Manufacturing Company':
                print("✅ Insured name correctly extracted!")
            else:
                print(f"❌ Insured name extraction failed. Expected: 'ABC Manufacturing Company', Got: '{result.get('insured_name')}'")
                
        else:
            print(f"❌ Document processing failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error during testing: {e}")

if __name__ == '__main__':
    print("Testing Insured Name Extraction")
    print("=" * 40)
    test_insured_extraction()
