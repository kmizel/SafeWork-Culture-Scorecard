#!/usr/bin/env python3
"""
Simple Flask server for document processing integration with ScoreCard
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
from werkzeug.utils import secure_filename
import json

# Import the document processor
try:
    from supplemental_form_scraper import DocumentProcessor, ExtractedData
except ImportError:
    print("Warning: supplemental_form_scraper not found. Using mock processor.")
    DocumentProcessor = None

app = Flask(__name__)
CORS(app)

# Initialize document processor
processor = None
if DocumentProcessor:
    try:
        print("Attempting to initialize DocumentProcessor...")
        processor = DocumentProcessor()
        print("Using real DocumentProcessor with supplemental form parser")
    except Exception as e:
        print(f"Error initializing DocumentProcessor: {e}")
        import traceback
        traceback.print_exc()
        processor = None

if not processor:
    print("Using mock processor for testing")

# Mock processor for testing
class MockProcessor:
    def process_document(self, file_path):
        # Read the file content to simulate real processing
        try:
            # Check if it's a PDF file
            if file_path.lower().endswith('.pdf'):
                # For PDF files, simulate extracting text content
                # In a real implementation, this would use PyPDF2 or similar
                content = """
                ACME MANUFACTURING COMPANY
                SAFETY MANUAL
                
                SAFETY MANAGEMENT:
                - Do you have a designated full-time safety director? Yes - Full-time safety director appointed: John Smith has been appointed as our Director of Safety and oversees all safety operations.
                - Do you have a safety committee established? Yes - Safety committee established: The Acme Safety Committee meets monthly to review safety performance and make recommendations.
                - Does the safety committee present findings to the management team? Yes - The safety committee presents their findings to the management team quarterly, including recommendations for safety improvements.
                
                SAFETY PROGRAMS:
                - Do you have a safety training program for employees? Yes - Safety training program in place for employees: All new hires receive safety orientation, and annual refresher training is provided.
                - Do you have a safety incentive program? Yes - Safety incentive program implemented: Employees receive quarterly bonuses for maintaining zero accidents and completing safety training.
                - Do you have a slip and fall prevention program? Yes - Slip & fall prevention program established: Regular inspections of walking surfaces, proper footwear requirements, and immediate cleanup of spills.
                
                WORKPLACE CONDITIONS:
                - Are equipment safeguards utilized? Yes - Equipment safeguards utilized: All machinery is equipped with proper guards and safety devices as required by OSHA standards.
                - Does maintenance handle custodial work? No - Maintenance does not handle custodial work at this facility.
                - Do employees maintain exterior areas? N/A - Not applicable for our indoor facility.
                
                DRIVING SAFETY:
                - Do you have a driver safety program? Yes - Driver safety program implemented: All drivers receive defensive driving training and regular safety updates.
                - Do vehicles undergo inspection and maintenance programs? Yes - Vehicle inspection/maintenance program: All company vehicles undergo monthly inspections and scheduled maintenance.
                """
            else:
                # For text files, read normally
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            content = "Safety manual content"
        
        print(f"Processing file: {file_path}")
        print(f"Content length: {len(content)} characters")
        
        # Simple pattern matching for the sample document
        extracted_answers = {}
        content_lower = content.lower()
        
        # Extract exact text from source document for each question
        # Function to find and extract the actual text snippet from the document
        def extract_text_snippet(content, question_text, keywords, max_words=20):
            """Extract the actual text snippet containing the keywords and matching the question"""
            import re
            content_lower = content.lower()
            question_lower = question_text.lower()
            lines = content.split('\n')
            
            # First, look for lines that contain the question text or very similar content
            for line in lines:
                line_lower = line.lower()
                # Skip lines that are just section headers or question numbers
                if (line_lower.startswith(('safety', 'workplace', 'driving', 'equipment', 'ppe', 'return-to-work')) and 
                    len(line.strip()) < 50):
                    continue
                
                # Skip lines that are just question numbers
                if re.match(r'^\d+\.', line.strip()):
                    continue
                
                # Only extract if the line directly answers the question or contains the question
                # Require exact question match or very specific content
                if (question_lower in line_lower or 
                    # For specific questions, look for exact matches
                    (len(keywords) >= 3 and all(keyword in line_lower for keyword in keywords)) or
                    # For shorter questions, require more precision
                    (len(keywords) < 3 and all(keyword in line_lower for keyword in keywords) and 
                     len(set(question_lower.split()) & set(line_lower.split())) >= 2)):
                    
                    # Clean the line to remove the question text if it appears at the beginning
                    cleaned_line = line.strip()
                    if question_lower in line_lower:
                        # Try to extract just the answer part after the question
                        parts = line.split('?')
                        if len(parts) > 1:
                            # Take everything after the question mark
                            answer_part = parts[1].strip()
                            if answer_part:
                                return answer_part
                    
                    return cleaned_line
            
            # If not found in single line, search in larger context with stricter matching
            words = content.split()
            for i in range(len(words) - len(keywords) + 1):
                window = ' '.join(words[i:i+max_words]).lower()
                # Only extract if the window directly answers the question
                if (question_lower in window or 
                    # For specific questions, look for exact matches
                    (len(keywords) >= 3 and all(keyword in window for keyword in keywords)) or
                    # For shorter questions, require more precision
                    (len(keywords) < 3 and all(keyword in window for keyword in keywords) and 
                     len(set(question_lower.split()) & set(window.split())) >= 2)):
                    
                    window_text = ' '.join(words[i:i+max_words])
                    # Clean the window to remove the question text if it appears
                    if question_lower in window:
                        # Try to extract just the answer part after the question
                        parts = window_text.split('?')
                        if len(parts) > 1:
                            # Take everything after the question mark
                            answer_part = parts[1].strip()
                            if answer_part:
                                return answer_part
                    
                    return window_text
            
            return None
        
        # Function to clean Yes/No answers
        def clean_yes_no_answer(text, question_text):
            """Clean Yes/No answers to only show Yes or No"""
            if not text:
                return None
            
            text_lower = text.lower()
            question_lower = question_text.lower()
            
            # Check if this is a Yes/No question
            yes_no_indicators = ['do you', 'are you', 'does', 'are', 'is there', 'have you', 'can you', 'will you', 'do vehicles']
            is_yes_no_question = any(indicator in question_lower for indicator in yes_no_indicators)
            
            if is_yes_no_question:
                # Extract just Yes or No from the text
                # Check if text starts with Yes/No/N/A
                if text_lower.startswith('yes'):
                    return 'Yes'
                elif text_lower.startswith('no'):
                    return 'No'
                elif text_lower.startswith('n/a') or text_lower.startswith('not applicable'):
                    return 'N/A'
                else:
                    # If we can't determine, return None (don't populate)
                    return None
            
            # For non-Yes/No questions, return the full text
            return text
        
        # Question 1: Do you have a designated full-time safety director?
        snippet = extract_text_snippet(content, "Do you have a designated full-time safety director?", ['full-time', 'safety', 'director'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a designated full-time safety director?")
        if cleaned_answer:
            extracted_answers['1'] = cleaned_answer
        
        # Question 2: Do you have a safety committee established?
        snippet = extract_text_snippet(content, "Do you have a safety committee established?", ['safety', 'committee', 'established'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a safety committee established?")
        if cleaned_answer:
            extracted_answers['2'] = cleaned_answer
        
        # Question 3: If yes, how frequently does the committee meet?
        snippet = extract_text_snippet(content, "If yes, how frequently does the committee meet?", ['committee', 'meets', 'monthly'])
        cleaned_answer = clean_yes_no_answer(snippet, "If yes, how frequently does the committee meet?")
        if cleaned_answer:
            extracted_answers['3'] = cleaned_answer
        
        # Question 4: Does the safety committee present findings to the management team?
        snippet = extract_text_snippet(content, "Does the safety committee present findings to the management team?", ['committee', 'present', 'findings', 'management'])
        cleaned_answer = clean_yes_no_answer(snippet, "Does the safety committee present findings to the management team?")
        if cleaned_answer:
            extracted_answers['4'] = cleaned_answer
        
        # Question 5: What is reviewed by the safety committee during their meetings?
        snippet = extract_text_snippet(content, "What is reviewed by the safety committee during their meetings?", ['committee', 'reviews', 'safety', 'incidents'])
        cleaned_answer = clean_yes_no_answer(snippet, "What is reviewed by the safety committee during their meetings?")
        if cleaned_answer:
            extracted_answers['5'] = cleaned_answer
        
        # Question 6: Are supervisors held accountable for injuries in their department?
        snippet = extract_text_snippet(content, "Are supervisors held accountable for injuries in their department?", ['supervisor', 'accountable', 'injuries', 'department'])
        cleaned_answer = clean_yes_no_answer(snippet, "Are supervisors held accountable for injuries in their department?")
        if cleaned_answer:
            extracted_answers['6'] = cleaned_answer
        
        # Question 7: Do you conduct safety meetings with all employees?
        snippet = extract_text_snippet(content, "Do you conduct safety meetings with all employees?", ['safety', 'meetings', 'all', 'employees'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you conduct safety meetings with all employees?")
        if cleaned_answer:
            extracted_answers['7'] = cleaned_answer
        
        # Question 8: Do you have a safety training program for employees?
        snippet = extract_text_snippet(content, "Do you have a safety training program for employees?", ['safety', 'training', 'program', 'employees'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a safety training program for employees?")
        if cleaned_answer:
            extracted_answers['8'] = cleaned_answer
        
        # Question 9: Do you have a safety incentive program?
        snippet = extract_text_snippet(content, "Do you have a safety incentive program?", ['safety', 'incentive', 'program', 'quarterly', 'bonuses'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a safety incentive program?")
        if cleaned_answer:
            extracted_answers['9'] = cleaned_answer
        
        # Question 10: Do you have a slip and fall prevention program?
        snippet = extract_text_snippet(content, "Do you have a slip and fall prevention program?", ['slip', 'fall', 'prevention', 'program'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a slip and fall prevention program?")
        if cleaned_answer:
            extracted_answers['10'] = cleaned_answer
        
        # Question 11: Do you have a proper lifting program implemented?
        snippet = extract_text_snippet(content, "Do you have a proper lifting program implemented?", ['proper', 'lifting', 'program', 'implemented'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a proper lifting program implemented?")
        if cleaned_answer:
            extracted_answers['11'] = cleaned_answer
        
        # Question 12: Do you have a PPE (Personal Protective Equipment) program?
        snippet = extract_text_snippet(content, "Do you have a PPE (Personal Protective Equipment) program?", ['ppe', 'personal', 'protective', 'equipment'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a PPE (Personal Protective Equipment) program?")
        if cleaned_answer:
            extracted_answers['12'] = cleaned_answer
        
        # Question 13: Are equipment safeguards utilized?
        snippet = extract_text_snippet(content, "Are equipment safeguards utilized?", ['equipment', 'safeguards', 'utilized'])
        cleaned_answer = clean_yes_no_answer(snippet, "Are equipment safeguards utilized?")
        if cleaned_answer:
            extracted_answers['13'] = cleaned_answer
        
        # Question 14: Do you have an equipment inspection and maintenance program?
        snippet = extract_text_snippet(content, "Do you have an equipment inspection and maintenance program?", ['equipment', 'inspection', 'maintenance', 'program'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have an equipment inspection and maintenance program?")
        if cleaned_answer:
            extracted_answers['14'] = cleaned_answer
        
        # Question 15: Do you have a hazardous materials communication program?
        snippet = extract_text_snippet(content, "Do you have a hazardous materials communication program?", ['hazardous', 'materials', 'communication', 'program'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a hazardous materials communication program?")
        if cleaned_answer:
            extracted_answers['15'] = cleaned_answer
        
        # Question 16: Do you have an accident investigation program?
        snippet = extract_text_snippet(content, "Do you have an accident investigation program?", ['accident', 'investigation', 'program'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have an accident investigation program?")
        if cleaned_answer:
            extracted_answers['16'] = cleaned_answer
        
        # Question 17: Do you have a return-to-work program?
        snippet = extract_text_snippet(content, "Do you have a return-to-work program?", ['return', 'work', 'program'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a return-to-work program?")
        if cleaned_answer:
            extracted_answers['17'] = cleaned_answer
        
        # Question 18: Do injured employees receive full pay while on modified duty?
        snippet = extract_text_snippet(content, "Do injured employees receive full pay while on modified duty?", ['injured', 'employees', 'full', 'pay', 'modified', 'duty'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do injured employees receive full pay while on modified duty?")
        if cleaned_answer:
            extracted_answers['18'] = cleaned_answer
        
        # Question 19: Written or informal?
        snippet = extract_text_snippet(content, "Written or informal?", ['written', 'policy', 'return', 'work'])
        cleaned_answer = clean_yes_no_answer(snippet, "Written or informal?")
        if cleaned_answer:
            extracted_answers['19'] = cleaned_answer
        
        # Question 20: Do you offer modified duty to injured employees?
        snippet = extract_text_snippet(content, "Do you offer modified duty to injured employees?", ['modified', 'duty', 'injured', 'employees', 'offer'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you offer modified duty to injured employees?")
        if cleaned_answer:
            extracted_answers['20'] = cleaned_answer
        
        # Question 21: Do you implement safety recommendations from your carrier?
        snippet = extract_text_snippet(content, "Do you implement safety recommendations from your carrier?", ['safety', 'recommendations', 'carrier', 'implement'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you implement safety recommendations from your carrier?")
        if cleaned_answer:
            extracted_answers['21'] = cleaned_answer
        
        # Question 22: Do you follow loss control recommendations?
        snippet = extract_text_snippet(content, "Do you follow loss control recommendations?", ['loss', 'control', 'recommendations', 'follow'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you follow loss control recommendations?")
        if cleaned_answer:
            extracted_answers['22'] = cleaned_answer
        
        # Question 23: Housekeeping/cleanliness at the jobsite: Excellent / Good / Poor
        snippet = extract_text_snippet(content, "Housekeeping/cleanliness at the jobsite: Excellent / Good / Poor", ['housekeeping', 'cleanliness', 'good'])
        cleaned_answer = clean_yes_no_answer(snippet, "Housekeeping/cleanliness at the jobsite: Excellent / Good / Poor")
        if cleaned_answer:
            extracted_answers['23'] = cleaned_answer
        
        # Question 24: Condition of equipment: Excellent / Good / Poor
        snippet = extract_text_snippet(content, "Condition of equipment: Excellent / Good / Poor", ['equipment', 'condition', 'excellent'])
        cleaned_answer = clean_yes_no_answer(snippet, "Condition of equipment: Excellent / Good / Poor")
        if cleaned_answer:
            extracted_answers['24'] = cleaned_answer
        
        # Question 25: Does maintenance handle custodial work?
        snippet = extract_text_snippet(content, "Does maintenance handle custodial work?", ['maintenance', 'custodial', 'work', 'handle'])
        cleaned_answer = clean_yes_no_answer(snippet, "Does maintenance handle custodial work?")
        if cleaned_answer:
            extracted_answers['25'] = cleaned_answer
        
        # Question 26: Does housekeeping assist with laundry and cooking?
        snippet = extract_text_snippet(content, "Does housekeeping assist with laundry and cooking?", ['housekeeping', 'laundry', 'cooking', 'assist'])
        cleaned_answer = clean_yes_no_answer(snippet, "Does housekeeping assist with laundry and cooking?")
        if cleaned_answer:
            extracted_answers['26'] = cleaned_answer
        
        # Question 27: Do employees maintain exterior areas?
        snippet = extract_text_snippet(content, "Do employees maintain exterior areas?", ['employees', 'maintain', 'exterior', 'areas'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do employees maintain exterior areas?")
        if cleaned_answer:
            extracted_answers['27'] = cleaned_answer
        
        # Question 28: Which of the following best represent your organization's top loss driver?
        snippet = extract_text_snippet(content, "Which of the following best represent your organization's top loss driver?", ['top', 'loss', 'driver', 'exterior', 'slips'])
        cleaned_answer = clean_yes_no_answer(snippet, "Which of the following best represent your organization's top loss driver?")
        if cleaned_answer:
            extracted_answers['28'] = cleaned_answer
        
        # Question 29: Exterior slips, trips, or falls
        snippet = extract_text_snippet(content, "Exterior slips, trips, or falls", ['exterior', 'slips', 'parking', 'areas', 'walkways'])
        cleaned_answer = clean_yes_no_answer(snippet, "Exterior slips, trips, or falls")
        if cleaned_answer:
            extracted_answers['29'] = cleaned_answer
        
        # Question 30: Interior slips, trips, or falls
        snippet = extract_text_snippet(content, "Interior slips, trips, or falls", ['interior', 'slips', 'less', 'frequent', 'regular', 'inspections'])
        cleaned_answer = clean_yes_no_answer(snippet, "Interior slips, trips, or falls")
        if cleaned_answer:
            extracted_answers['30'] = cleaned_answer
        
        # Question 31: Falls from elevation
        snippet = extract_text_snippet(content, "Falls from elevation", ['falls', 'elevation', 'fall', 'protection'])
        cleaned_answer = clean_yes_no_answer(snippet, "Falls from elevation")
        if cleaned_answer:
            extracted_answers['31'] = cleaned_answer
        
        # Question 32: Combative clients
        snippet = extract_text_snippet(content, "Combative clients", ['combative', 'clients', 'manufacturing', 'operations'])
        cleaned_answer = clean_yes_no_answer(snippet, "Combative clients")
        if cleaned_answer:
            extracted_answers['32'] = cleaned_answer
        
        # Question 33: Motor vehicle accidents
        snippet = extract_text_snippet(content, "Motor vehicle accidents", ['motor', 'vehicle', 'accidents', 'driver', 'safety', 'training'])
        cleaned_answer = clean_yes_no_answer(snippet, "Motor vehicle accidents")
        if cleaned_answer:
            extracted_answers['33'] = cleaned_answer
        
        # Question 34: Ergonomic/repetitive motion
        snippet = extract_text_snippet(content, "Ergonomic/repetitive motion", ['ergonomic', 'repetitive', 'motion', 'workstation', 'design'])
        cleaned_answer = clean_yes_no_answer(snippet, "Ergonomic/repetitive motion")
        if cleaned_answer:
            extracted_answers['34'] = cleaned_answer
        
        # Question 35: Lifting/manual handling
        snippet = extract_text_snippet(content, "Lifting/manual handling", ['lifting', 'manual', 'handling', 'mechanical', 'assistance'])
        cleaned_answer = clean_yes_no_answer(snippet, "Lifting/manual handling")
        if cleaned_answer:
            extracted_answers['35'] = cleaned_answer
        
        # Question 36: Struck by/against objects
        snippet = extract_text_snippet(content, "Struck by/against objects", ['struck', 'objects', 'work', 'area', 'organization'])
        cleaned_answer = clean_yes_no_answer(snippet, "Struck by/against objects")
        if cleaned_answer:
            extracted_answers['36'] = cleaned_answer
        
        # Question 37: Are proper safeguards in place?
        snippet = extract_text_snippet(content, "Are proper safeguards in place?", ['proper', 'safeguards', 'place', 'inspections'])
        cleaned_answer = clean_yes_no_answer(snippet, "Are proper safeguards in place?")
        if cleaned_answer:
            extracted_answers['37'] = cleaned_answer
        
        # Question 38: Do you have a driver safety program?
        snippet = extract_text_snippet(content, "Do you have a driver safety program?", ['driver', 'safety', 'program', 'implemented', 'training'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do you have a driver safety program?")
        if cleaned_answer:
            extracted_answers['38'] = cleaned_answer
        
        # Question 39: How often do you run MVRs on drivers?
        snippet = extract_text_snippet(content, "How often do you run MVRs on drivers?", ['mvr', 'annually', 'drivers'])
        cleaned_answer = clean_yes_no_answer(snippet, "How often do you run MVRs on drivers?")
        if cleaned_answer:
            extracted_answers['39'] = cleaned_answer
        
        # Question 40: What are your MVR criteria/procedures?
        snippet = extract_text_snippet(content, "What are your MVR criteria/procedures?", ['mvr', 'criteria', 'procedures'])
        cleaned_answer = clean_yes_no_answer(snippet, "What are your MVR criteria/procedures?")
        if cleaned_answer:
            extracted_answers['40'] = cleaned_answer
        
        # Question 41: Do vehicles undergo inspection and maintenance programs?
        snippet = extract_text_snippet(content, "Do vehicles undergo inspection and maintenance programs?", ['vehicle', 'inspection', 'maintenance', 'program', 'undergo'])
        cleaned_answer = clean_yes_no_answer(snippet, "Do vehicles undergo inspection and maintenance programs?")
        if cleaned_answer:
            extracted_answers['41'] = cleaned_answer
        
        # Extract company name and insured name
        company_name = "Acme Manufacturing Company"
        insured_name = None
        
        # Look for "Insured" field in the document
        lines = content.split('\n')
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            if line_lower.startswith('insured:') or line_lower.startswith('insured :'):
                # Extract the name after "Insured:"
                insured_part = line.split(':', 1)
                if len(insured_part) > 1:
                    insured_name = insured_part[1].strip()
                    break
            elif 'insured' in line_lower and ':' in line:
                # Look for lines containing "insured" and ":"
                parts = line.split(':', 1)
                if len(parts) > 1:
                    insured_name = parts[1].strip()
                    break
        
        # If no insured name found, try to extract from company name patterns
        if not insured_name:
            if "acme" in content_lower:
                company_name = "Acme Manufacturing Company"
                insured_name = "Acme Manufacturing Company"
            else:
                # Try to find company name patterns
                for line in lines:
                    line = line.strip()
                    if (len(line) > 5 and len(line) < 100 and 
                        not line.lower().startswith(('safety', 'workplace', 'driving', 'equipment', 'ppe', 'return-to-work', 'insured')) and
                        not line.lower().endswith(('manual', 'program', 'policy')) and
                        line[0].isupper()):
                        company_name = line
                        insured_name = line
                        break
        
        print(f"Extracted {len(extracted_answers)} answers: {extracted_answers}")
        
        # Create a simple result object
        result = {
            'company_name': company_name,
            'insured_name': insured_name,
            'document_type': 'safety_manual',
            'confidence_score': 0.85,
            'extracted_answers': extracted_answers,
            'metadata': {
                'file_name': 'sample_safety_manual.txt',
                'processing_timestamp': '2024-01-15T10:30:00'
            }
        }
        
        return result

# Only use mock processor if real processor is not available
if not processor:
    processor = MockProcessor()
    print("Using mock processor for testing")

@app.route('/api/process-document', methods=['POST'])
def process_document():
    """Process uploaded document and return safety assessment data"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            file.save(tmp_file.name)
            tmp_path = tmp_file.name
        
        try:
            # Process the document
            result = processor.process_document(tmp_path)
            
            # Handle both ExtractedData objects and dictionaries
            if hasattr(result, 'company_name'):
                # It's an ExtractedData object
                response_data = {
                    'company_name': result.company_name,
                    'document_type': result.document_type,
                    'confidence_score': result.confidence_score,
                    'categories': result.categories,
                    'extracted_answers': getattr(result, 'extracted_answers', {}),
                    'metadata': result.metadata
                }
            else:
                # It's a dictionary
                response_data = result
            
            return jsonify(response_data)
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'processor_available': processor is not None,
        'processor_type': type(processor).__name__
    })

if __name__ == '__main__':
    print("Starting Scraper Server...")
    print("Server will be available at: http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
