#!/usr/bin/env python3
"""
Web Interface for Supplemental Form Scraper
A Flask-based web application for uploading and processing documents
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename
import zipfile
import tempfile
import shutil

# Import our scraper and user management
from supplemental_form_scraper import DocumentProcessor, ExtractedData
from user_management import UserManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'output'
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx', 'doc', 'txt', 'jpg', 'jpeg', 'png', 'xlsx', 'csv'}

CORS(app)

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
os.makedirs('temp', exist_ok=True)

# Initialize the document processor and user manager
processor = DocumentProcessor('config.json')
user_manager = UserManager()

# Session management
def get_current_user():
    """Get current user from session"""
    session_id = request.cookies.get('session_id')
    if session_id:
        user_id = user_manager.validate_session(session_id)
        if user_id:
            return user_manager.get_user(user_id)
    return None

def require_auth(f):
    """Decorator to require authentication"""
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """Main page with upload interface"""
    user = get_current_user()
    if not user:
        # Show a landing page with login/register options instead of redirecting
        return render_template('landing.html')
    return render_template('index.html', user=user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        try:
            data = request.get_json()
            username = data.get('username')
            password = data.get('password')
            
            if not username or not password:
                return jsonify({'error': 'Username and password required'}), 400
            
            # Authenticate user
            user_id = user_manager.authenticate_user(username, password)
            if user_id:
                # Create session
                session_id = user_manager.create_session(user_id)
                if session_id:
                    response = jsonify({'success': True, 'message': 'Login successful'})
                    response.set_cookie('session_id', session_id, max_age=86400, httponly=True)
                    return response
                else:
                    return jsonify({'error': 'Failed to create session'}), 500
            else:
                return jsonify({'error': 'Invalid username or password'}), 401
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        try:
            data = request.get_json()
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            
            if not username or not email or not password:
                return jsonify({'error': 'Username, email, and password required'}), 400
            
            # Create user
            user_id = user_manager.create_user(username, email, password)
            if user_id:
                return jsonify({'success': True, 'message': 'Registration successful'})
            else:
                return jsonify({'error': 'Username or email already exists'}), 400
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """User logout"""
    session_id = request.cookies.get('session_id')
    if session_id:
        # Invalidate session (you could add this to UserManager)
        pass
    
    response = jsonify({'success': True, 'message': 'Logout successful'})
    response.delete_cookie('session_id')
    return response

@app.route('/profile')
@require_auth
def profile():
    """User profile page"""
    user = get_current_user()
    stats = user_manager.get_user_statistics(user.user_id)
    documents = user_manager.get_user_documents(user.user_id)
    
    return render_template('profile.html', user=user, stats=stats, documents=documents)

@app.route('/api/client-name')
@require_auth
def get_client_name():
    """Get or determine client name for current user"""
    user = get_current_user()
    
    # If user already has a client name, return it
    if user.client_name:
        return jsonify({'client_name': user.client_name})
    
    # Try to determine client name from documents
    client_name = user_manager.determine_client_name_from_documents(user.user_id)
    if client_name:
        return jsonify({'client_name': client_name})
    
    return jsonify({'client_name': None, 'message': 'No client name found in documents'})

@app.route('/api/set-client-name', methods=['POST'])
@require_auth
def set_client_name():
    """Set client name manually for current user"""
    try:
        user = get_current_user()
        data = request.get_json()
        
        if not data or 'client_name' not in data:
            return jsonify({'error': 'Client name is required'}), 400
        
        client_name = data['client_name'].strip()
        if not client_name:
            return jsonify({'error': 'Client name cannot be empty'}), 400
        
        # Update client name
        success = user_manager.update_client_name(user.user_id, client_name)
        if success:
            return jsonify({'success': True, 'message': f'Client name set to: {client_name}'})
        else:
            return jsonify({'error': 'Failed to update client name'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload', methods=['POST'])
@require_auth
def upload_file():
    """Handle file upload and processing"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        files = request.files.getlist('file')
        if not files or files[0].filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        results = []
        processed_files = []
        
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                safe_filename = f"{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
                
                # Save uploaded file
                file.save(filepath)
                processed_files.append(filepath)
                
                # Add document to user's database
                document_id = user_manager.add_document(user.user_id, filename, filepath)
                
                # Process the document
                try:
                    extracted_data = processor.process_document(filepath)
                    
                    # Update document processing results
                    if document_id:
                        user_manager.update_document_processing(
                            document_id,
                            extracted_data.company_name,
                            extracted_data.confidence_score,
                            "completed"
                        )
                    
                    # Save results
                    output_filename = f"{timestamp}_{filename}_results"
                    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
                    processor.save_results(extracted_data, output_path)
                    
                    # Prepare result summary
                    result_summary = {
                        'filename': filename,
                        'company_name': extracted_data.company_name,
                        'document_type': extracted_data.document_type,
                        'confidence_score': round(extracted_data.confidence_score * 100, 2),
                        'categories_found': len([cat for cat in extracted_data.categories.values() if cat.get('found', False)]) if extracted_data.categories else 0,
                        'total_categories': len(extracted_data.categories) if extracted_data.categories else 0,
                        'output_file': f"{output_filename}.json",
                        'processing_time': datetime.now().isoformat(),
                        'document_id': document_id
                    }
                    
                    results.append(result_summary)
                    
                except Exception as e:
                    # Update document processing status to failed
                    if document_id:
                        user_manager.update_document_processing(document_id, status="failed")
                    
                    results.append({
                        'filename': filename,
                        'error': str(e),
                        'processing_time': datetime.now().isoformat(),
                        'document_id': document_id
                    })
        
        # Try to determine client name from processed documents
        client_name = user_manager.determine_client_name_from_documents(user.user_id)
        
        return jsonify({
            'success': True,
            'results': results,
            'processed_count': len(processed_files),
            'client_name': client_name
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Download processed results"""
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/batch-download')
def batch_download():
    """Download all results as a zip file"""
    try:
        # Create temporary zip file
        temp_zip = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
        
        with zipfile.ZipFile(temp_zip.name, 'w') as zipf:
            for filename in os.listdir(app.config['OUTPUT_FOLDER']):
                if filename.endswith('.json') or filename.endswith('.csv'):
                    file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
                    zipf.write(file_path, filename)
        
        return send_file(
            temp_zip.name,
            as_attachment=True,
            download_name=f"scraper_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
            mimetype='application/zip'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/process', methods=['POST'])
def api_process():
    """API endpoint for processing documents"""
    try:
        data = request.get_json()
        
        if not data or 'file_path' not in data:
            return jsonify({'error': 'No file path provided'}), 400
        
        file_path = data['file_path']
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Process the document
        extracted_data = processor.process_document(file_path)
        
        # Convert to dictionary for JSON response
        result = {
            'company_name': extracted_data.company_name,
            'document_type': extracted_data.document_type,
            'confidence_score': extracted_data.confidence_score,
            'metadata': extracted_data.metadata,
            'extraction_date': extracted_data.extraction_date
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status')
def api_status():
    """API endpoint for checking processing status"""
    try:
        # Get processing statistics
        upload_count = len(os.listdir(app.config['UPLOAD_FOLDER']))
        output_count = len([f for f in os.listdir(app.config['OUTPUT_FOLDER']) 
                          if f.endswith(('.json', '.csv'))])
        
        return jsonify({
            'status': 'running',
            'uploaded_files': upload_count,
            'processed_files': output_count,
            'processor_ready': processor is not None
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/clear', methods=['POST'])
def clear_files():
    """Clear uploaded and processed files"""
    try:
        # Clear upload folder
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if os.path.isfile(file_path):
                os.unlink(file_path)
        
        # Clear output folder
        for filename in os.listdir(app.config['OUTPUT_FOLDER']):
            file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
            if os.path.isfile(file_path):
                os.unlink(file_path)
        
        return jsonify({'success': True, 'message': 'All files cleared'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/config', methods=['GET', 'POST'])
def config():
    """View and update configuration"""
    if request.method == 'POST':
        try:
            new_config = request.get_json()
            
            # Update configuration
            with open('config.json', 'w') as f:
                json.dump(new_config, f, indent=2)
            
            # Reinitialize processor with new config
            global processor
            processor = DocumentProcessor('config.json')
            
            return jsonify({'success': True, 'message': 'Configuration updated'})
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    else:
        # Return current configuration
        try:
            with open('config.json', 'r') as f:
                config_data = json.load(f)
            return jsonify(config_data)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Maximum size is 100MB.'}), 413

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server error"""
    return jsonify({'error': 'Internal server error occurred'}), 500

if __name__ == '__main__':
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("Starting Supplemental Form Scraper Web Interface...")
    print("Access the application at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
