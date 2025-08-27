# ScoreCard Safety Assessment System

A comprehensive safety assessment tool that automatically analyzes uploaded documents and populates safety questionnaires using AI/ML document processing.

## Features

- **Document Upload & Processing**: Upload PDF, Word, text, and image files
- **AI/ML Analysis**: Advanced text analysis to extract safety-related information
- **Automatic Question Population**: Automatically answers safety assessment questions based on document content
- **Real-time Scoring**: Dynamic scoring system with experience points and levels
- **Interactive Dashboard**: Modern, responsive interface with progress tracking

## Quick Start

### Option 1: Automated Startup (Recommended)

1. **Install Dependencies**:
   ```bash
   pip install flask flask-cors PyPDF2 python-docx Pillow pytesseract pandas openpyxl
   ```

2. **Run the Demo**:
   ```bash
   python start_demo.py
   ```

3. **Access the Application**:
   - Main application: http://localhost:3000/demo.html
   - Scraper API: http://localhost:5001

### Option 2: Manual Startup

1. **Start the Scraper Server**:
   ```bash
   python scraper_server.py
   ```

2. **Start the HTML Server** (in a new terminal):
   ```bash
   python -m http.server 3000
   ```

3. **Open the Application**:
   Navigate to http://localhost:3000/demo.html

## How It Works

### 1. Document Upload
- Users can upload multiple document types (PDF, DOCX, TXT, images)
- Documents are sent to the Python scraper for analysis

### 2. AI/ML Processing
The scraper analyzes documents using:
- **Text Extraction**: Extracts text from various document formats
- **Pattern Matching**: Identifies safety-related keywords and phrases
- **Question Mapping**: Maps document content to specific assessment questions
- **Confidence Scoring**: Provides confidence levels for extracted answers

### 3. Automatic Population
- Extracted information automatically populates the safety assessment
- Questions are answered based on document evidence
- Confidence levels are displayed for transparency

### 4. Interactive Assessment
- Users can review and modify auto-populated answers
- Add notes and additional context
- Track progress with XP and leveling system

## Safety Assessment Categories

The system covers 6 comprehensive safety categories:

1. **Safety Management & Oversight** (8 questions)
   - Safety director, committees, accountability, training

2. **Safety Programs & Controls** (8 questions)
   - Incentive programs, PPE, equipment safeguards, investigations

3. **Injury & Return-to-Work Policies** (6 questions)
   - Return-to-work programs, modified duty, recommendations

4. **Workplace Conditions** (5 questions)
   - Housekeeping, equipment condition, maintenance

5. **Risk Management & Top Loss Drivers** (10 questions)
   - Loss drivers, slips/falls, vehicle accidents, ergonomics

6. **Driving & Vehicle Safety** (4 questions)
   - Driver safety, MVR, vehicle maintenance

## File Structure

```
ScoreCard/
├── demo.html                 # Main application interface
├── scraper_server.py         # Python scraper API server
├── supplemental_form_scraper.py  # Document processing engine
├── config.json              # Configuration and patterns
├── start_demo.py            # Automated startup script
├── web_scraper_interface.py # Full web interface (optional)
└── README.md               # This file
```

## Configuration

The `config.json` file contains:
- **Safety Patterns**: Keywords and phrases for each question
- **Processing Settings**: Confidence thresholds, supported formats
- **AI Model Settings**: NLP and transformer configurations

## API Endpoints

### Scraper Server (Port 5001)
- `POST /api/process-document` - Process uploaded documents
- `GET /api/health` - Health check

### Response Format
```json
{
  "company_name": "Extracted Company Name",
  "document_type": "safety_manual",
  "confidence_score": 0.85,
  "categories": {
    "safety_management": {
      "found": true,
      "evidence": ["Safety director mentioned"],
      "confidence": 0.8
    }
  },
  "extracted_answers": {
    "1": "Yes - Full-time safety director appointed",
    "2": "Yes - Safety committee meets monthly"
  }
}
```

## Demo Account

**Login Credentials**:
- Email: `JD@Safety.com`
- Password: `password`

## Troubleshooting

### Common Issues

1. **Port Already in Use**:
   - Change ports in `scraper_server.py` (line 95) and `demo.html` (line with fetch URL)

2. **Missing Dependencies**:
   - Install required packages: `pip install -r requirements.txt`

3. **CORS Errors**:
   - Ensure scraper server is running on port 5001
   - Check browser console for connection errors

4. **Document Processing Fails**:
   - Check file format is supported
   - Verify file is not corrupted
   - Check scraper server logs

### Logs
- Scraper logs: `scraper.log`
- Browser console: F12 → Console tab

## Development

### Adding New Questions
1. Update `safetyCriteria` in `demo.html`
2. Add patterns to `config.json`
3. Update mapping functions

### Customizing Patterns
Edit `config.json` to add custom keywords and patterns for your specific safety requirements.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review browser console logs
3. Check scraper server logs
4. Verify all dependencies are installed

## License

This project is for demonstration purposes. Modify and use according to your needs.
