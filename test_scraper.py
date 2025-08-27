#!/usr/bin/env python3
"""
Test script for the document processor
"""

import requests
import json

def test_scraper():
    """Test the scraper with the sample document"""
    
    # Test the health endpoint first
    try:
        response = requests.get('http://localhost:5001/api/health')
        print("Health check response:", response.json())
    except Exception as e:
        print(f"Health check failed: {e}")
        return
    
    # Test document processing
    try:
        with open('sample_safety_manual.txt', 'rb') as f:
            files = {'file': ('sample_safety_manual.txt', f, 'text/plain')}
            response = requests.post('http://localhost:5001/api/process-document', files=files)
            
            if response.status_code == 200:
                result = response.json()
                print("Document processing successful!")
                print("Company name:", result.get('company_name'))
                print("Document type:", result.get('document_type'))
                print("Confidence score:", result.get('confidence_score'))
                print("Extracted answers:", result.get('extracted_answers'))
                print(f"Number of answers extracted: {len(result.get('extracted_answers', {}))}")
                
                # Print first few answers
                answers = result.get('extracted_answers', {})
                for i in range(1, min(6, len(answers) + 1)):
                    if str(i) in answers:
                        print(f"Question {i}: {answers[str(i)]}")
                        
            else:
                print(f"Document processing failed: {response.status_code}")
                print("Response:", response.text)
                
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    test_scraper()
