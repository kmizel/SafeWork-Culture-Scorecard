#!/usr/bin/env python3
"""
Test script for document with repeated answers
"""

import requests
import json
from collections import Counter

def test_repeated_scraper():
    """Test the scraper with the repeated answers document"""
    
    # Test the health endpoint first
    try:
        response = requests.get('http://localhost:5001/api/health')
        print("Health check response:", response.json())
    except Exception as e:
        print(f"Health check failed: {e}")
        return
    
    # Test document processing
    try:
        with open('test_repeated_answers.txt', 'rb') as f:
            files = {'file': ('test_repeated_answers.txt', f, 'text/plain')}
            response = requests.post('http://localhost:5001/api/process-document', files=files)
            
            if response.status_code == 200:
                result = response.json()
                print("Document processing successful!")
                print("Company name:", result.get('company_name'))
                print("Document type:", result.get('document_type'))
                print("Confidence score:", result.get('confidence_score'))
                print("Extracted answers:", result.get('extracted_answers'))
                print(f"Number of answers extracted: {len(result.get('extracted_answers', {}))}")
                
                # Show which questions got answers
                answers = result.get('extracted_answers', {})
                if answers:
                    print("\nQuestions with answers:")
                    for question_id in sorted(answers.keys(), key=int):
                        print(f"Question {question_id}: {answers[question_id]}")
                    
                    # Analyze repetitions
                    print("\nAnswer repetition analysis:")
                    answer_counts = Counter(answers.values())
                    for answer, count in answer_counts.most_common():
                        if count > 1:
                            print(f"  '{answer}' appears {count} times")
                            # Show which questions have this answer
                            question_ids = [qid for qid, ans in answers.items() if ans == answer]
                            print(f"    Questions: {', '.join(question_ids)}")
                else:
                    print("\nNo questions were answered")
                    
            else:
                print(f"Document processing failed: {response.status_code}")
                print("Response:", response.text)
                
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    test_repeated_scraper()
