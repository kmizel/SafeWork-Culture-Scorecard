import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random
from typing import Dict, List, Optional
import tempfile
import requests

# Page configuration
st.set_page_config(
    page_title="ScoreCard - Safety Management Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #3b82f6;
    }
    .score-excellent { color: #10b981; }
    .score-good { color: #3b82f6; }
    .score-warning { color: #f59e0b; }
    .score-danger { color: #ef4444; }
    .achievement-badge {
        background: linear-gradient(135deg, #fbbf24, #f59e0b);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: bold;
        display: inline-block;
        margin: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'clients_data' not in st.session_state:
    st.session_state.clients_data = {}

# Load data functions
@st.cache_data
def load_scorecard_questions():
    """Load safety assessment questions from CSV"""
    try:
        df = pd.read_csv('scorecard_questions.csv')
        return df
    except FileNotFoundError:
        st.error("scorecard_questions.csv not found")
        return pd.DataFrame()

@st.cache_data
def load_clients_data():
    """Load client data from JSON files"""
    clients = {}
    
    # Load from client_data/clients.json
    try:
        with open('client_data/clients.json', 'r') as f:
            data = json.load(f)
            clients.update(data)
    except FileNotFoundError:
        pass
    
    # Load from demo_client_data/clients.json
    try:
        with open('demo_client_data/clients.json', 'r') as f:
            data = json.load(f)
            clients.update(data)
    except FileNotFoundError:
        pass
    
    return clients

def get_client_data_from_files():
    """Load real client data from JSON files"""
    clients = {}
    
    # Load from client_data/clients.json
    try:
        with open('client_data/clients.json', 'r') as f:
            data = json.load(f)
            clients.update(data)
    except FileNotFoundError:
        pass
    
    # Load from demo_client_data/clients.json
    try:
        with open('demo_client_data/clients.json', 'r') as f:
            data = json.load(f)
            clients.update(data)
    except FileNotFoundError:
        pass
    
    return clients

def create_new_client_profile(user_email, user_name, company_name):
    """Create a new client profile with empty data"""
    return {
        "id": user_email.replace('@', '_').replace('.', '_'),
        "name": user_name,
        "company": company_name,
        "email": user_email,
        "risk_score": {
            "overall": 0,
            "safety_management": 0,
            "safety_programs": 0,
            "injury_policies": 0,
            "workplace_conditions": 0,
            "risk_management": 0,
            "driving_safety": 0,
            "last_updated": datetime.now().isoformat()
        },
        "level": 1,
        "total_points": 0,
        "safety_tasks": [
            {"id": "1", "title": "Complete initial safety assessment", "completed": False, "completed_at": None},
            {"id": "2", "title": "Upload safety documents", "completed": False, "completed_at": None},
            {"id": "3", "title": "Review safety policies", "completed": False, "completed_at": None},
            {"id": "4", "title": "Schedule safety training", "completed": False, "completed_at": None},
            {"id": "5", "title": "Conduct workplace inspection", "completed": False, "completed_at": None}
        ],
        "achievements": [
            {"id": "1", "title": "Getting Started", "description": "Complete your first safety assessment", "unlocked": False},
            {"id": "2", "title": "Document Uploader", "description": "Upload your first safety document", "unlocked": False},
            {"id": "3", "title": "Safety Champion", "description": "Complete 10 safety tasks", "unlocked": False},
            {"id": "4", "title": "Risk Manager", "description": "Achieve 80+ risk score", "unlocked": False},
            {"id": "5", "title": "Perfect Score", "description": "Achieve 100% risk score", "unlocked": False}
        ],
        "trend": "new",
        "is_new_client": True,
        "documents": [],
        "scorecards": []
    }

def authenticate_user(email: str, password: str) -> Optional[Dict]:
    """Simple authentication function"""
    # Demo credentials
    demo_users = {
        "admin@scorecard.com": {"password": "admin123", "role": "admin", "name": "Admin User"},
        "john@acme.com": {"password": "password", "role": "client", "name": "John Smith", "company": "ACME Manufacturing Corp"},
        "sarah@xyz.com": {"password": "password", "role": "client", "name": "Sarah Johnson", "company": "XYZ Industries LLC"},
        "jane.boony@company.com": {"password": "jane2024", "role": "client", "name": "Jane Boony", "company": "Boony Safety Solutions"}
    }
    
    if email in demo_users and demo_users[email]["password"] == password:
        return {
            "email": email,
            "name": demo_users[email]["name"],
            "role": demo_users[email]["role"],
            "company": demo_users[email].get("company", "")
        }
    return None

def login_page():
    """Display login page"""
    st.markdown("""
    <div class="main-header">
        <h1>🛡️ ScoreCard</h1>
        <p>Safety Management Dashboard</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("### Sign In")
            
            with st.form("login_form"):
                email = st.text_input("Email address", placeholder="Enter your email")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submit_button = st.form_submit_button("Sign In", use_container_width=True)
                
                if submit_button:
                    user = authenticate_user(email, password)
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error("Invalid email or password")
            
            st.markdown("---")
            st.markdown("**Demo Credentials:**")
            st.markdown("- Admin: `admin@scorecard.com` / `admin123`")
            st.markdown("- Client: `john@acme.com` / `password`")
            st.markdown("- Client: `sarah@xyz.com` / `password`")
            st.markdown("- Client: `jane.boony@company.com` / `jane2024`")

def get_score_color_class(score: int) -> str:
    """Get CSS class for score color"""
    if score >= 90:
        return "score-excellent"
    elif score >= 75:
        return "score-good"
    elif score >= 60:
        return "score-warning"
    else:
        return "score-danger"

def client_dashboard():
    """Display client dashboard"""
    # Load real client data from files
    clients_data = get_client_data_from_files()
    
    # Get current user's client data
    user = st.session_state.user
    user_email = user.get('email', '')
    user_name = user.get('name', '')
    company_name = user.get('company', '')
    
    # Try to find existing client data
    client_id = user_email.replace('@', '_').replace('.', '_')
    current_client = clients_data.get(client_id)
    
    # If no existing data, create new client profile
    if not current_client:
        current_client = create_new_client_profile(user_email, user_name, company_name)
        # Store in session state for this session
        if 'client_data' not in st.session_state:
            st.session_state.client_data = {}
        st.session_state.client_data[client_id] = current_client
    else:
        # Use existing client data from files
        current_client = clients_data[client_id]
    
    # Header
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        # Check if this is a new client
        is_new_client = current_client.get('is_new_client', False)
        
        if is_new_client:
            st.markdown(f"""
            <div class="main-header">
                <h1>Welcome to ScoreCard, {current_client.get('name', 'User')}! 🎉</h1>
                <p>Let's get started with your safety assessment journey</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="main-header">
                <h1>Welcome back, {current_client.get('name', 'User')}! 👋</h1>
                <p>Keep up the great work on your safety initiatives</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.metric("Level", f"{current_client.get('level', 0)}")
    
    with col3:
        if st.button("Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.rerun()
    
    # Show different content for new clients
    if is_new_client:
        st.markdown("## 🚀 Getting Started")
        
        st.info("""
        **Welcome to ScoreCard!** As a new client, you'll start with a clean slate. Here's how to begin:
        
        1. **Upload Safety Documents** - Use the Document Processing section to upload your safety manuals, policies, and procedures
        2. **Complete Safety Assessment** - Answer the safety questions based on your actual practices
        3. **Review Results** - See your risk scores and recommendations
        4. **Track Progress** - Monitor your safety improvements over time
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📋 Next Steps")
            st.markdown("""
            - Complete your first safety assessment
            - Upload relevant safety documents
            - Review your safety policies
            - Schedule safety training
            - Conduct workplace inspection
            """)
        
        with col2:
            st.markdown("### 🎯 Your Progress")
            st.metric("Assessment Status", "Not Started")
            st.metric("Documents Uploaded", "0")
            st.metric("Risk Score", "0")
            st.metric("Level", "1")
    else:
        # Risk Score Overview for existing clients
        st.markdown("## 🎯 Risk Score Overview")
        
        risk_score = current_client.get('risk_score', {})
        overall_score = risk_score.get('overall', 0)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3 class="{get_score_color_class(overall_score)}">{overall_score}</h3>
                <p>Overall Score</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            completed_tasks = len([t for t in current_client.get('safety_tasks', []) if t.get('completed', False)])
            total_tasks = len(current_client.get('safety_tasks', []))
            st.metric("Tasks Completed", f"{completed_tasks}/{total_tasks}")
        
        with col3:
            st.metric("Total Points", current_client.get('total_points', 0))
        
        with col4:
            unlocked_achievements = len([a for a in current_client.get('achievements', []) if a.get('unlocked', False)])
            total_achievements = len(current_client.get('achievements', []))
            st.metric("Achievements", f"{unlocked_achievements}/{total_achievements}")
    
    # Risk Score Breakdown Chart (only for existing clients)
    if not is_new_client:
        st.markdown("## 📊 Risk Score Breakdown")
        
        categories = ['Safety Management', 'Safety Programs', 'Injury Policies', 
                     'Workplace Conditions', 'Risk Management', 'Driving Safety']
        scores = [
            risk_score.get('safety_management', 0),
            risk_score.get('safety_programs', 0),
            risk_score.get('injury_policies', 0),
            risk_score.get('workplace_conditions', 0),
            risk_score.get('risk_management', 0),
            risk_score.get('driving_safety', 0)
        ]
        
        fig = go.Figure(data=go.Bar(
            x=categories,
            y=scores,
            marker_color=['#10b981' if s >= 80 else '#f59e0b' if s >= 60 else '#ef4444' for s in scores]
        ))
        
        fig.update_layout(
            title="Risk Score by Category",
            xaxis_title="Category",
            yaxis_title="Score",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        # Show empty chart for new clients
        st.markdown("## 📊 Risk Score Breakdown")
        st.info("Complete your safety assessment to see your risk score breakdown by category.")
        
        # Show empty chart
        categories = ['Safety Management', 'Safety Programs', 'Injury Policies', 
                     'Workplace Conditions', 'Risk Management', 'Driving Safety']
        scores = [0, 0, 0, 0, 0, 0]
        
        fig = go.Figure(data=go.Bar(
            x=categories,
            y=scores,
            marker_color=['#e5e7eb' for s in scores]
        ))
        
        fig.update_layout(
            title="Risk Score by Category (Complete assessment to see scores)",
            xaxis_title="Category",
            yaxis_title="Score",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Safety Tasks and Achievements
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("## ✅ Safety Tasks")
        tasks = current_client.get('safety_tasks', [])
        
        if is_new_client:
            st.info("Complete these initial tasks to get started with your safety assessment.")
        
        for task in tasks:
            status = "✅" if task.get('completed', False) else "⏳"
            st.markdown(f"{status} **{task.get('title', '')}**")
            if task.get('completed_at'):
                st.caption(f"Completed: {task.get('completed_at')}")
    
    with col2:
        st.markdown("## 🏆 Achievements")
        achievements = current_client.get('achievements', [])
        
        if is_new_client:
            st.info("Unlock achievements by completing safety tasks and assessments.")
        
        for achievement in achievements:
            if achievement.get('unlocked', False):
                st.markdown(f"""
                <div class="achievement-badge">
                    🏆 {achievement.get('title', '')}
                </div>
                """, unsafe_allow_html=True)
                st.caption(achievement.get('description', ''))
            else:
                st.markdown(f"🔒 {achievement.get('title', '')}")
                st.caption(achievement.get('description', ''))

def admin_dashboard():
    """Display admin dashboard"""
    # Header
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("""
        <div class="main-header">
            <h1>🛡️ Admin Dashboard</h1>
            <p>Manage all clients and safety assessments</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if st.button("Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.rerun()
    
    # Load real client data from files
    clients_data = get_client_data_from_files()
    
    # Add any session-based client data
    if 'client_data' in st.session_state:
        clients_data.update(st.session_state.client_data)
    
    # Summary metrics
    st.markdown("## 📈 Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Clients", len(clients_data))
    
    with col2:
        if clients_data:
            # Calculate average score from real data
            total_score = 0
            score_count = 0
            for client_id, client_data in clients_data.items():
                if isinstance(client_data, dict) and 'total_score' in client_data:
                    total_score += client_data.get('total_score', 0)
                    score_count += 1
            avg_score = (total_score / score_count) if score_count > 0 else 0
            st.metric("Average Risk Score", f"{avg_score:.1f}")
        else:
            st.metric("Average Risk Score", "0.0")
    
    with col3:
        if clients_data:
            # Count documents from real data
            total_docs = 0
            for client_id, client_data in clients_data.items():
                if isinstance(client_data, dict) and 'documents' in client_data:
                    total_docs += len(client_data.get('documents', []))
            st.metric("Total Documents", total_docs)
        else:
            st.metric("Total Documents", "0")
    
    with col4:
        st.metric("Active Clients", len(clients_data))
    
    # Client list
    st.markdown("## 👥 Client Management")
    
    if not clients_data:
        st.info("No client data found. Upload documents and complete assessments to see client information.")
    else:
        for client_id, client_data in clients_data.items():
            # Handle both old and new data structures
            if isinstance(client_data, dict):
                company_name = client_data.get('company_name', client_data.get('company', 'Unknown Company'))
                insured_name = client_data.get('insured_name', client_data.get('name', 'Unknown User'))
                
                with st.expander(f"{company_name} - {insured_name}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown(f"**Client ID:** {client_id}")
                        st.markdown(f"**Created:** {client_data.get('created_date', 'N/A')}")
                        st.markdown(f"**Last Updated:** {client_data.get('last_updated', 'N/A')}")
                    
                    with col2:
                        total_score = client_data.get('total_score', 0)
                        st.markdown(f"**Total Score:** <span class='{get_score_color_class(total_score)}'>{total_score}</span>", unsafe_allow_html=True)
                        
                        risk_level = client_data.get('risk_level', 'N/A')
                        st.markdown(f"**Risk Level:** {risk_level}")
                    
                    with col3:
                        doc_count = client_data.get('document_count', len(client_data.get('documents', [])))
                        scorecard_count = client_data.get('scorecard_count', len(client_data.get('scorecards', [])))
                        st.markdown(f"**Documents:** {doc_count}")
                        st.markdown(f"**Scorecards:** {scorecard_count}")
                    
                    # Show recent documents if available
                    if 'documents' in client_data and client_data['documents']:
                        st.markdown("**Recent Documents:**")
                        for doc in client_data['documents'][-3:]:  # Show last 3 documents
                            st.caption(f"• {doc.get('filename', 'Unknown')} - {doc.get('upload_date', 'N/A')}")
                    
                    # Action buttons
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button(f"View Details", key=f"view_{client_id}"):
                            st.info("View details functionality would be implemented here")
                    with col2:
                        if st.button(f"Edit Assessment", key=f"edit_{client_id}"):
                            st.info("Edit assessment functionality would be implemented here")
                    with col3:
                        if st.button(f"Generate Report", key=f"report_{client_id}"):
                            st.info("Generate report functionality would be implemented here")

def extract_document_content(uploaded_file):
    """Extract text content from uploaded file"""
    try:
        if uploaded_file.type == "text/plain":
            content = str(uploaded_file.read(), "utf-8")
        elif uploaded_file.type == "application/pdf":
            # For PDF files, we'd need PyPDF2 or similar
            # For now, return empty content - real processing would be done by scraper_server.py
            content = "PDF content extraction requires integration with scraper_server.py"
        else:
            content = "Document content extraction not yet implemented for this file type."
        
        return content
    except Exception as e:
        return f"Error extracting content: {str(e)}"

def find_exact_question_matches(document_content, questions_df):
    """Find exact matches between scorecard questions and document content"""
    matches = {}
    document_lower = document_content.lower()
    
    for _, question_row in questions_df.iterrows():
        question_id = question_row['ID']
        question_text = question_row['Question']
        
        # Clean the question text for matching
        question_clean = question_text.lower().strip()
        
        # Look for the exact question in the document
        if question_clean in document_lower:
            # Find the answer that follows the question
            lines = document_content.split('\n')
            for i, line in enumerate(lines):
                line_lower = line.lower()
                if question_clean in line_lower:
                    # Extract the answer from the same line or next line
                    answer_text = line.strip()
                    
                    # Try to extract Yes/No/N/A from the line
                    if 'yes' in line_lower:
                        matches[question_id] = {
                            'question': question_text,
                            'answer': 'Yes',
                            'evidence': answer_text,
                            'confidence': 0.9
                        }
                    elif 'no' in line_lower:
                        matches[question_id] = {
                            'question': question_text,
                            'answer': 'No', 
                            'evidence': answer_text,
                            'confidence': 0.9
                        }
                    elif 'n/a' in line_lower or 'not applicable' in line_lower:
                        matches[question_id] = {
                            'question': question_text,
                            'answer': 'N/A',
                            'evidence': answer_text,
                            'confidence': 0.9
                        }
                    break
    
    return matches

def document_processing_page():
    """Document processing and safety assessment page"""
    st.markdown("""
    <div class="main-header">
        <h1>📄 Document Processing</h1>
        <p>Upload and analyze safety documents</p>
    </div>
    """, unsafe_allow_html=True)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload a safety document",
        type=['pdf', 'txt', 'docx'],
        help="Upload PDF, TXT, or DOCX files for safety assessment analysis"
    )
    
    # Initialize session state for document matches
    if 'document_matches' not in st.session_state:
        st.session_state.document_matches = {}
    
    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")
        
        # Display file info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("File Size", f"{uploaded_file.size / 1024:.1f} KB")
        with col2:
            st.metric("File Type", uploaded_file.type)
        with col3:
            st.metric("Status", "Ready for Processing")
        
        # Process button
        if st.button("Process Document", use_container_width=True):
            with st.spinner("Processing document..."):
                try:
                    # Save uploaded file temporarily
                    import tempfile
                    import os
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    # Try to connect to scraper server for real processing
                    try:
                        import requests
                        
                        # Send file to scraper server
                        with open(tmp_path, 'rb') as f:
                            files = {'file': (uploaded_file.name, f, uploaded_file.type)}
                            response = requests.post('http://localhost:5001/api/process-document', files=files)
                        
                        if response.status_code == 200:
                            result = response.json()
                            
                            # Extract company information from real processing
                            company_name = result.get('company_name', 'Unknown Company')
                            document_type = result.get('document_type', 'Unknown Type')
                            confidence_score = result.get('confidence_score', 0)
                            
                            # Load questions and find matches
                            questions_df = load_scorecard_questions()
                            document_content = result.get('raw_text', '')
                            matches = find_exact_question_matches(document_content, questions_df)
                            
                            # Store matches in session state
                            st.session_state.document_matches = matches
                            
                            st.success("Document processed successfully!")
                            
                            # Display results
                            st.markdown("## 📊 Analysis Results")
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.markdown("### Company Information")
                                st.info(f"**Company:** {company_name}")
                                st.info(f"**Document Type:** {document_type}")
                                st.info(f"**Confidence Score:** {confidence_score:.1%}")
                                st.info(f"**Exact Matches Found:** {len(matches)}")
                            
                            with col2:
                                st.markdown("### Document Analysis")
                                if matches:
                                    st.info(f"📄 **Found {len(matches)} questions with matching content in document**")
                                    st.warning("⚠️ **Note:** No answers will be auto-populated. Review the evidence and make your own assessments.")
                                    for q_id, match in matches.items():
                                        st.success(f"✅ Q{q_id}: Evidence found")
                                        with st.expander(f"Evidence for Q{q_id}"):
                                            st.text(match['evidence'])
                                else:
                                    st.warning("⚠️ No exact question matches found in document")
                                    st.info("Questions must appear identically in the document to show evidence")
                        
                        else:
                            st.error(f"Error processing document: {response.status_code}")
                            st.info("Make sure scraper_server.py is running on port 5001")
                    
                    except requests.exceptions.ConnectionError:
                        st.warning("⚠️ Scraper server not available. Using basic text extraction.")
                        
                        # Fallback to basic text extraction
                        document_content = extract_document_content(uploaded_file)
                        questions_df = load_scorecard_questions()
                        matches = find_exact_question_matches(document_content, questions_df)
                        st.session_state.document_matches = matches
                        
                        st.success("Document processed with basic extraction!")
                        st.info("For full processing, start scraper_server.py")
                    
                    finally:
                        # Clean up temporary file
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)
                
                except Exception as e:
                    st.error(f"Error processing document: {str(e)}")
                    st.info("Please try again or check the file format")
    
    # Safety Assessment Form
    st.markdown("---")
    st.markdown("## 📋 Safety Assessment Form")
    
    # Load questions
    questions_df = load_scorecard_questions()
    
    if not questions_df.empty:
        st.markdown("### Complete Safety Assessment")
        
        # Show document match summary
        if st.session_state.document_matches:
            st.info(f"📄 **Document Analysis Results:** {len(st.session_state.document_matches)} questions found with supporting evidence in uploaded document")
            st.warning("⚠️ **Manual Assessment Required:** All questions must be answered manually. Document evidence is provided for reference only.")
        
        # Group by category
        categories = questions_df['Category'].unique()
        
        for category in categories:
            with st.expander(f"📁 {category}"):
                category_questions = questions_df[questions_df['Category'] == category]
                
                for _, question in category_questions.iterrows():
                    question_id = question['ID']
                    question_text = question['Question']
                    points = question['Points']
                    impact = question['Impact']
                    
                    # Check if this question has a document match
                    has_document_match = str(question_id) in st.session_state.document_matches
                    match_info = st.session_state.document_matches.get(str(question_id))
                    
                    # Display question
                    if has_document_match:
                        st.markdown(f"**Q{question_id}:** {question_text} 📄")
                        st.markdown(f"*Points: {points} | Impact: {impact} | Document evidence available*")
                    else:
                        st.markdown(f"**Q{question_id}:** {question_text}")
                        st.markdown(f"*Points: {points} | Impact: {impact}*")
                    
                    # Answer options - never auto-populate, always default to "Not Answered"
                    answer = st.radio(
                        f"Answer for Q{question_id}",
                        ["Yes", "No", "N/A", "Not Answered"],
                        index=3,  # Always default to "Not Answered"
                        key=f"q{question_id}",
                        horizontal=True
                    )
                    
                    # Show document evidence if available, but don't auto-populate
                    if has_document_match:
                        st.info(f"📄 **Document Evidence Found:** {match_info['answer']} - Review the evidence below and make your own assessment")
                        with st.expander("📄 View Document Evidence"):
                            st.text(match_info['evidence'])
                    
                    if answer != "Not Answered":
                        st.success(f"✅ Answered: {answer}")
                    else:
                        st.warning("⚠️ Please provide an answer")
                    
                    st.markdown("---")
        
        # Submit button
        if st.button("Submit Assessment", use_container_width=True):
            # Count answered questions
            total_questions = len(questions_df)
            answered_questions = 0
            questions_with_evidence = 0
            
            for _, question in questions_df.iterrows():
                question_id = question['ID']
                answer = st.session_state.get(f"q{question_id}", "Not Answered")
                if answer != "Not Answered":
                    answered_questions += 1
                if str(question_id) in st.session_state.document_matches:
                    questions_with_evidence += 1
            
            st.success("Assessment submitted successfully!")
            st.info(f"📊 **Summary:** {answered_questions}/{total_questions} questions answered manually")
            if questions_with_evidence > 0:
                st.info(f"📄 **Document Evidence:** {questions_with_evidence} questions had supporting evidence available for review")
            st.balloons()

def main():
    """Main application logic"""
    if not st.session_state.authenticated:
        login_page()
    else:
        user = st.session_state.user
        
        # Sidebar navigation
        with st.sidebar:
            st.markdown(f"**Welcome, {user['name']}!**")
            st.markdown(f"*{user['email']}*")
            
            if user['role'] == 'admin':
                page = st.selectbox(
                    "Navigation",
                    ["Admin Dashboard", "Document Processing", "Safety Assessment"]
                )
            else:
                page = st.selectbox(
                    "Navigation",
                    ["Client Dashboard", "Document Processing", "Safety Assessment"]
                )
        
        # Route to appropriate page
        if page == "Client Dashboard":
            client_dashboard()
        elif page == "Admin Dashboard":
            admin_dashboard()
        elif page == "Document Processing":
            document_processing_page()
        elif page == "Safety Assessment":
            document_processing_page()  # Same page for now

if __name__ == "__main__":
    main()
