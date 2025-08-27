#!/usr/bin/env python3
"""
Supplemental Form Scraper Tool
A comprehensive tool for extracting data from various document formats and populating supplemental forms
based on the ScoreCard safety management template structure.
"""

import os
import re
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import argparse
from datetime import datetime

# Document processing libraries
try:
    import PyPDF2
    import docx
    from PIL import Image
    import pytesseract
    import pandas as pd
    import openpyxl
    PDF_AVAILABLE = True
    DOCX_AVAILABLE = True
    IMAGE_AVAILABLE = True
    PANDAS_AVAILABLE = True
except ImportError as e:
    print(f"Some optional libraries missing: {e}")
    print("Basic text processing will still work")
    PDF_AVAILABLE = False
    DOCX_AVAILABLE = False
    IMAGE_AVAILABLE = False
    PANDAS_AVAILABLE = False

# Import the supplemental form parser
try:
    from pdf_form_parser import PDFSupplementalFormParser, ExtractedFormData
except ImportError as e:
    print(f"Warning: Supplemental form parser not available: {e}")
    PDFSupplementalFormParser = None
    ExtractedFormData = None

# AI/ML libraries for advanced text analysis
try:
    import spacy
    from transformers import pipeline
    import numpy as np
except ImportError:
    print("Optional AI libraries not found. Install with: pip install spacy transformers torch")
    spacy = None
    pipeline = None

@dataclass
class ExtractedData:
    """Data structure for extracted information from documents"""
    company_name: Optional[str] = None
    document_type: Optional[str] = None
    extraction_date: Optional[str] = None
    confidence_score: float = 0.0
    categories: Dict[str, Any] = None
    raw_text: Optional[str] = None
    metadata: Dict[str, Any] = None
    extracted_answers: Dict[str, str] = None
    
    def __post_init__(self):
        if self.categories is None:
            self.categories = {}
        if self.metadata is None:
            self.metadata = {}
        if self.extracted_answers is None:
            self.extracted_answers = {}
        if self.extraction_date is None:
            self.extraction_date = datetime.now().isoformat()

class DocumentProcessor:
    """Main class for processing various document formats"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.logger = self._setup_logging()
        self.config = self._load_config(config_path)
        self.nlp = None
        self.classifier = None
        self._initialize_ai_models()
        
        # Initialize supplemental form parser if available
        self.supplemental_form_parser = None
        if PDFSupplementalFormParser:
            self.supplemental_form_parser = PDFSupplementalFormParser()
        
        # Safety criteria patterns based on the template
        self.safety_patterns = self._load_safety_patterns()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scraper.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        default_config = {
            "extraction": {
                "min_confidence": 0.7,
                "max_text_length": 10000,
                "supported_formats": [".pdf", ".docx", ".doc", ".txt", ".jpg", ".jpeg", ".png", ".xlsx", ".csv"]
            },
            "ai_models": {
                "use_spacy": True,
                "use_transformers": True,
                "model_name": "en_core_web_sm"
            },
            "output": {
                "format": "json",
                "include_raw_text": False,
                "save_metadata": True
            },
            "safety_patterns": self._load_safety_patterns()
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    user_config = json.load(f)
                default_config.update(user_config)
            except Exception as e:
                self.logger.warning(f"Failed to load config file: {e}")
        
        return default_config
    
    def _initialize_ai_models(self):
        """Initialize AI/ML models for advanced text analysis"""
        try:
            if spacy and self.config["ai_models"]["use_spacy"]:
                self.nlp = spacy.load(self.config["ai_models"]["model_name"])
                self.logger.info("SpaCy model loaded successfully")
        except Exception as e:
            self.logger.warning(f"Failed to load SpaCy model: {e}")
        
        try:
            if pipeline and self.config["ai_models"]["use_transformers"]:
                self.classifier = pipeline("text-classification", model="distilbert-base-uncased")
                self.logger.info("Transformer model loaded successfully")
        except Exception as e:
            self.logger.warning(f"Failed to load transformer model: {e}")
    
    def _load_safety_patterns(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load safety criteria patterns based on the template structure"""
        return {
            "safety_management": {
                "questions": {
                    "1": ["safety director", "full-time safety", "designated safety"],
                    "2": ["safety committee", "committee established"],
                    "3": ["committee meets", "meeting frequency", "monthly", "quarterly"],
                    "4": ["committee present", "findings to management"],
                    "5": ["committee reviews", "safety performance"],
                    "6": ["supervisor accountable", "supervisors held accountable"],
                    "7": ["safety meetings", "all employees"],
                    "8": ["safety training program", "employee training"]
                }
            },
            "safety_programs": {
                "questions": {
                    "9": ["safety incentive", "incentive program"],
                    "10": ["slip fall prevention", "slip and fall"],
                    "11": ["lifting program", "proper lifting"],
                    "12": ["ppe provided", "personal protective equipment"],
                    "13": ["equipment safeguards", "safeguards utilized"],
                    "14": ["equipment inspection", "maintenance program"],
                    "15": ["hazardous materials", "communication program"],
                    "16": ["accident investigation", "investigation program"]
                }
            },
            "return_to_work": {
                "questions": {
                    "17": ["return to work", "return-to-work program"],
                    "18": ["full pay", "modified duty"],
                    "19": ["written or informal", "written policy"],
                    "20": ["modified duty offered", "modified duty available"],
                    "21": ["safety recommendations", "implement safety"],
                    "22": ["loss control recommendations", "implement loss control"]
                }
            },
            "workplace_conditions": {
                "questions": {
                    "23": ["housekeeping", "cleanliness", "excellent", "good", "poor"],
                    "24": ["equipment condition", "condition of equipment"],
                    "25": ["maintenance custodial", "custodial work"],
                    "26": ["housekeeping assist", "laundry cooking"],
                    "27": ["employees maintain", "exterior areas"]
                }
            },
            "loss_drivers": {
                "questions": {
                    "28": ["top loss driver", "loss driver"],
                    "29": ["exterior slips", "exterior trips", "exterior falls"],
                    "30": ["interior slips", "interior trips", "interior falls"],
                    "31": ["falls from elevation", "elevation falls"],
                    "32": ["combative clients", "combative"],
                    "33": ["motor vehicle accidents", "vehicle accidents"],
                    "34": ["ergonomic", "repetitive motion"],
                    "35": ["lifting manual handling", "manual handling"],
                    "36": ["struck by", "struck against", "struck objects"]
                }
            },
            "driving_safety": {
                "questions": {
                    "37": ["proper safeguards", "safeguards in place"],
                    "38": ["driver safety program", "driver safety"],
                    "39": ["mvr", "motor vehicle record"],
                    "40": ["mvr criteria", "mvr procedures"],
                    "41": ["vehicle inspection", "vehicle maintenance"]
                }
            }
        }
    
    def process_document(self, file_path: str) -> ExtractedData:
        """Main method to process a document and extract relevant information"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        self.logger.info(f"Processing document: {file_path}")
        
        # Extract text based on file type
        raw_text = self._extract_text(file_path)
        
        # Analyze content and extract structured data
        extracted_data = self._analyze_content(raw_text, file_path.name)
        
        # Add metadata
        extracted_data.metadata = {
            "file_name": file_path.name,
            "file_size": file_path.stat().st_size,
            "file_extension": file_path.suffix,
            "processing_timestamp": datetime.now().isoformat()
        }
        
        return extracted_data
    
    def _extract_text(self, file_path: Path) -> str:
        """Extract text from various document formats"""
        file_extension = file_path.suffix.lower()
        
        try:
            if file_extension == '.pdf':
                return self._extract_from_pdf(file_path)
            elif file_extension in ['.docx', '.doc']:
                return self._extract_from_word(file_path)
            elif file_extension == '.txt':
                return self._extract_from_text(file_path)
            elif file_extension in ['.jpg', '.jpeg', '.png']:
                return self._extract_from_image(file_path)
            elif file_extension in ['.xlsx', '.xls']:
                return self._extract_from_excel(file_path)
            elif file_extension == '.csv':
                return self._extract_from_csv(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        except Exception as e:
            self.logger.error(f"Error extracting text from {file_path}: {e}")
            return ""
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF files using the supplemental form parser for all PDFs"""
        try:
            # Use the supplemental form parser for all PDFs
            if self.supplemental_form_parser:
                extracted_data = self.supplemental_form_parser.parse_supplemental_form(str(file_path))
                
                if extracted_data.confidence_score > 0.0:  # Any form fields detected
                    self.logger.info(f"Form fields detected in {file_path} with confidence {extracted_data.confidence_score:.2%}")
                    # Convert to text format for further processing
                    form_text = self._convert_supplemental_form_data_to_text(extracted_data)
                    return form_text
            
            # If no form fields detected or parser not available, use traditional text extraction
            if PDF_AVAILABLE:
                return self._extract_text_from_pdf(file_path)
            else:
                self.logger.warning(f"PDF processing not available - missing PyPDF2 library")
                return ""
            
        except Exception as e:
            self.logger.error(f"Error extracting from PDF {file_path}: {e}")
            # Fall back to regular text extraction if available
            if PDF_AVAILABLE:
                return self._extract_text_from_pdf(file_path)
            else:
                return ""
    
    def _extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF files using traditional method"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            self.logger.error(f"Error reading PDF {file_path}: {e}")
        return text
    
    def _convert_supplemental_form_data_to_text(self, extracted_data: ExtractedFormData) -> str:
        """Convert extracted supplemental form data to text format"""
        text_lines = []
        
        # Add company information if available
        if extracted_data.company_name:
            text_lines.append(f"COMPANY: {extracted_data.company_name}")
        else:
            text_lines.append("COMPANY: Not specified")
        
        text_lines.append("=" * 50)
        
        # Add extracted answers if available
        if extracted_data.extracted_answers:
            for question, answer in extracted_data.extracted_answers.items():
                text_lines.append(f"{question}: {answer}")
        else:
            text_lines.append("No form fields extracted")
        
        # Add metadata information
        if extracted_data.metadata:
            text_lines.append("")
            text_lines.append("METADATA:")
            for key, value in extracted_data.metadata.items():
                text_lines.append(f"  {key.replace('_', ' ').title()}: {value}")
        
        return "\n".join(text_lines)
    
    def _extract_from_word(self, file_path: Path) -> str:
        """Extract text from Word documents"""
        if not DOCX_AVAILABLE:
            self.logger.warning(f"Word document processing not available - missing python-docx library")
            return ""
        
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            self.logger.error(f"Error reading Word document {file_path}: {e}")
            return ""
    
    def _extract_from_text(self, file_path: Path) -> str:
        """Extract text from plain text files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                self.logger.error(f"Error reading text file {file_path}: {e}")
                return ""
    
    def _extract_from_image(self, file_path: Path) -> str:
        """Extract text from images using OCR"""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            self.logger.error(f"Error extracting text from image {file_path}: {e}")
            return ""
    
    def _extract_from_excel(self, file_path: Path) -> str:
        """Extract text from Excel files"""
        try:
            df = pd.read_excel(file_path)
            return df.to_string()
        except Exception as e:
            self.logger.error(f"Error reading Excel file {file_path}: {e}")
            return ""
    
    def _extract_from_csv(self, file_path: Path) -> str:
        """Extract text from CSV files"""
        try:
            df = pd.read_csv(file_path)
            return df.to_string()
        except Exception as e:
            self.logger.error(f"Error reading CSV file {file_path}: {e}")
            return ""
    
    def _analyze_content(self, text: str, filename: str) -> ExtractedData:
        """Analyze extracted text and identify relevant information"""
        extracted_data = ExtractedData()
        
        # Determine document type first
        extracted_data.document_type = self._classify_document_type(text, filename)
        
        # Extract company/client name based on document type
        if extracted_data.document_type == "supplemental_form":
            extracted_data.company_name = self._extract_client_from_supplemental(text, filename)
        else:
            extracted_data.company_name = self._extract_company_name(text, filename)
        
        # Analyze safety criteria
        categories_result = self._analyze_safety_criteria(text)
        extracted_data.categories = categories_result
        
        # Extract answers from categories
        if "extracted_answers" in categories_result:
            extracted_data.extracted_answers = categories_result["extracted_answers"]
        
        # If this is a supplemental form, try to extract answers from form fields
        if extracted_data.document_type == "supplemental_form":
            # Try to get form field data from the PDF parser
            form_answers = self._extract_answers_from_form_fields(text)
            if form_answers:
                extracted_data.extracted_answers.update(form_answers)
        
        # Calculate overall confidence
        extracted_data.confidence_score = self._calculate_confidence(extracted_data)
        
        # Store raw text if configured
        if self.config["output"]["include_raw_text"]:
            extracted_data.raw_text = text[:self.config["extraction"]["max_text_length"]]
        
        return extracted_data
    
    def _extract_company_name(self, text: str, filename: str) -> Optional[str]:
        """Extract company name from text and filename"""
        # Check for form-based company extraction first (from supplemental parser output)
        form_patterns = [
            r"^COMPANY:\s*([A-Z][a-zA-Z\s&\.'\-]+?)(?:\n|$)",
            r"COMPANY:\s*([A-Z][a-zA-Z\s&\.'\-]+?)(?:\n|$)",
            r"^Company Name:\s*([A-Z][a-zA-Z\s&\.'\-]+?)(?:\n|$)",
            r"Company Name:\s*([A-Z][a-zA-Z\s&\.'\-]+?)(?:\n|$)",
        ]
        
        # Check form patterns first (highest priority for merged parsing)
        for pattern in form_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    potential_name = match.group(1).strip()
                    if self._validate_company_name(potential_name):
                        return potential_name
        
        # ACORD form specific patterns - applicant name is the client name
        acord_patterns = [
            r"applicant\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"insured\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"client\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"policyholder[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"named\s*insured[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"business\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"organization\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"company\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"corporation\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"llc\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"inc\.\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"ltd\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)"
        ]
        
        # General company name patterns (fallback)
        general_patterns = [
            r"(?:company|corporation|inc\.|llc|ltd|co\.)\s+([A-Z][a-zA-Z\s&]+?)(?:\s|$|\.|,)",
            r"(?:safety\s+manual|employee\s+handbook|policy\s+manual)\s+(?:for|of)\s+([A-Z][a-zA-Z\s&]+?)(?:\s|$|\.|,)",
            r"(?:prepared\s+by|issued\s+by|authorized\s+by)\s+([A-Z][a-zA-Z\s&]+?)(?:\s|$|\.|,)",
            r"©\s*\d{4}\s+([A-Z][a-zA-Z\s&]+?)(?:\s|$|\.|,)",
            r"(?:address|location):\s*([A-Z][a-zA-Z\s&]+?)(?:\s|$|\.|,)"
        ]
        
        # Check filename first
        filename_patterns = [
            r"^([A-Z][a-zA-Z\s&]+?)(?:\s+Safety|\s+Manual|\s+Policy|\s+Handbook)",
            r"([A-Z][a-zA-Z\s&]+?)(?:\s+Safety|\s+Manual|\s+Policy|\s+Handbook)"
        ]
        
        for pattern in filename_patterns:
            match = re.search(pattern, filename, re.IGNORECASE)
            if match and match.group(1):
                potential_name = match.group(1).strip()
                if self._validate_company_name(potential_name):
                    return potential_name
        
        # Check ACORD form patterns first (highest priority for supplemental forms)
        for pattern in acord_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    potential_name = match.group(1).strip()
                    if self._validate_company_name(potential_name):
                        return potential_name
        
        # Check general patterns as fallback
        for pattern in general_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    potential_name = match.group(1).strip()
                    if self._validate_company_name(potential_name):
                        return potential_name
        
        return None
    
    def _extract_client_from_supplemental(self, text: str, filename: str) -> Optional[str]:
        """Extract client name specifically from supplemental forms"""
        # ACORD form specific patterns for client/insured name
        supplemental_patterns = [
            # Primary patterns for ACORD forms
            r"applicant\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"insured\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"named\s*insured[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"policyholder[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"client\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            
            # Alternative patterns for different form layouts
            r"name\s*of\s*applicant[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"name\s*of\s*insured[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"business\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"organization\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"company\s*name[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            
            # Form field patterns
            r"applicant[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"insured[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"client[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            
            # Address-based patterns (often contains company name)
            r"mailing\s*address[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"business\s*address[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)",
            r"principal\s*address[:\s]*([A-Z][a-zA-Z\s&\.]+?)(?:\s|$|\.|,|\n)"
        ]
        
        # Check each pattern for the client name
        for pattern in supplemental_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    potential_name = match.group(1).strip()
                    if self._validate_company_name(potential_name):
                        return potential_name
        
        # If no specific supplemental patterns found, fall back to general extraction
        return self._extract_company_name(text, filename)
    
    def _extract_answers_from_form_fields(self, text: str) -> Dict[str, str]:
        """Extract answers from form fields in supplemental forms"""
        answers = {}
        
        # Map form field patterns to question IDs
        # This mapping is based on the form structure and common safety questions
        
        # Safety Director (Group24)
        if re.search(r'Group24.*Yes', text, re.IGNORECASE) or re.search(r'safety_director.*Yes', text, re.IGNORECASE):
            answers['2'] = 'yes'  # Safety director question
        
        # Safety Committee (Group25)
        if re.search(r'Group25.*Yes', text, re.IGNORECASE) or re.search(r'safety_committee_established.*Yes', text, re.IGNORECASE):
            answers['7'] = 'yes'  # Safety committee question
        
        # Safety Committee Presents (Group26)
        if re.search(r'Group26.*Yes', text, re.IGNORECASE) or re.search(r'safety_committee_presents.*Yes', text, re.IGNORECASE):
            answers['9'] = 'yes'  # Safety committee presents findings
        
        # Safety Training Program (Group27)
        if re.search(r'Group27.*Yes', text, re.IGNORECASE) or re.search(r'safety_training_program.*Yes', text, re.IGNORECASE):
            answers['46'] = 'yes'  # Safety training program
        
        # Safety Incentive Program (Group28)
        if re.search(r'Group28.*Yes', text, re.IGNORECASE) or re.search(r'safety_incentive_program.*Yes', text, re.IGNORECASE):
            answers['47'] = 'yes'  # Safety incentive program
        
        # Equipment Safeguards (Group31)
        if re.search(r'Group31.*Yes', text, re.IGNORECASE) or re.search(r'equipment_safeguards.*Yes', text, re.IGNORECASE):
            answers['11'] = 'yes'  # Machine guarding program
            answers['12'] = 'yes'  # Guards inspected regularly
        
        # Maintenance/Custodial (Group32)
        if re.search(r'Group32.*Yes', text, re.IGNORECASE) or re.search(r'maintenance_custodial.*Yes', text, re.IGNORECASE):
            answers['25'] = 'yes'  # Housekeeping inspections
        
        # Written vs Informal
        if re.search(r'Written.*Yes', text, re.IGNORECASE):
            answers['6'] = 'yes'   # Written incident investigation program
            answers['21'] = 'yes'  # Written WWS program
            answers['26'] = 'yes'  # Written emergency action plan
            answers['31'] = 'yes'  # Written HazCom program
            answers['36'] = 'yes'  # Written PPE assessment
            answers['41'] = 'yes'  # Written ergonomics program
        
        # Falls from elevation
        if re.search(r'falls.*elevation.*Yes', text, re.IGNORECASE):
            answers['23'] = 'yes'  # Fixed ladders, stairs, scaffolds
            answers['24'] = 'yes'  # Fall protection equipment
        
        # Motor vehicle accidents
        if re.search(r'motor.*vehicle.*accidents.*Yes', text, re.IGNORECASE):
            answers['16'] = 'yes'  # PIT operator training
            answers['17'] = 'yes'  # Daily pre-use inspections
            answers['19'] = 'yes'  # Lift truck maintenance
        
        # Slips trips falls
        if re.search(r'slips.*trips.*falls.*Yes', text, re.IGNORECASE):
            answers['21'] = 'yes'  # Walking/Working Surfaces program
            answers['22'] = 'yes'  # Aisles, exits, walkways clear
            answers['25'] = 'yes'  # Housekeeping inspections
        
        # Safety incident communication
        if re.search(r'safety.*incident.*communication.*Yes', text, re.IGNORECASE):
            answers['8'] = 'yes'   # Root cause analysis
            answers['9'] = 'yes'   # Incident trends analyzed
        
        # Safety incident training
        if re.search(r'safety.*incident.*training.*Yes', text, re.IGNORECASE):
            answers['46'] = 'yes'  # Safety orientation
            answers['47'] = 'yes'  # Periodic safety meetings
            answers['48'] = 'yes'  # Training matrix
        
        # Safety incident prevention
        if re.search(r'safety.*incident.*prevention.*Yes', text, re.IGNORECASE):
            answers['1'] = 'yes'   # Hazard reporting system
            answers['2'] = 'yes'   # Corrective actions documented
            answers['4'] = 'yes'   # Management support
        
        return answers
    
    def _validate_company_name(self, name: str) -> bool:
        """Validate if a potential company name is reasonable"""
        if len(name) < 3 or len(name) > 100:
            return False
        
        # Filter out common words that aren't company names
        common_words = {
            'safety', 'manual', 'policy', 'handbook', 'procedures', 'guidelines',
            'department', 'division', 'section', 'chapter', 'page', 'document',
            'yes', 'no', 'n/a', 'none', 'unknown'
        }
        
        if name.lower() in common_words:
            return False
        
        # Check if it contains reasonable company name indicators
        company_indicators = [
            'company', 'corporation', 'incorporated', 'inc', 'llc', 'ltd', 'co',
            'enterprises', 'industries', 'manufacturing', 'services', 'group',
            'management', 'waste', 'construction', 'maintenance', 'cleaning',
            'security', 'transportation', 'logistics', 'warehouse', 'storage'
        ]
        
        name_lower = name.lower()
        
        # If it contains company indicators, it's likely valid
        if any(indicator in name_lower for indicator in company_indicators):
            return True
        
        # If it's longer than 5 characters and contains spaces, it might be a company name
        if len(name) > 5 and ' ' in name:
            return True
        
        # If it contains an apostrophe (like "Gambino's"), it might be a company name
        if "'" in name:
            return True
        
        return False
    
    def _classify_document_type(self, text: str, filename: str) -> str:
        """Classify the type of document based on content and filename"""
        text_lower = text.lower()
        filename_lower = filename.lower()
        
        # Check for form-based indicators first (since we're using the supplemental parser for all PDFs)
        form_indicators = [
            "company:", "company name:", "effective date:", "years in business:", "description:",
            "safety director:", "safety committee:", "written:", "yes:", "no:",
            "falls from elevation:", "motor vehicle accidents:", "slips trips falls:"
        ]
        
        # If the text contains form field indicators, classify as supplemental form
        if any(indicator in text_lower for indicator in form_indicators):
            return "supplemental_form"
        
        # Define document type indicators for other document types
        type_indicators = {
            "supplemental_form": ["supplemental", "acord", "insurance application", "policy application", "coverage application"],
            "safety_manual": ["safety manual", "safety handbook", "safety procedures"],
            "employee_handbook": ["employee handbook", "employee manual", "personnel handbook"],
            "policy_document": ["policy", "policies", "policy manual", "policy document"],
            "training_material": ["training", "training program", "training manual", "training guide"],
            "incident_report": ["incident report", "accident report", "near miss", "investigation"],
            "audit_report": ["audit", "audit report", "inspection report", "compliance audit"],
            "procedure_manual": ["procedure", "procedures", "standard operating procedure", "sop"],
            "emergency_plan": ["emergency", "emergency plan", "emergency procedures", "evacuation"]
        }
        
        # Check filename first
        for doc_type, indicators in type_indicators.items():
            if any(indicator in filename_lower for indicator in indicators):
                return doc_type
        
        # Check content
        for doc_type, indicators in type_indicators.items():
            if any(indicator in text_lower for indicator in indicators):
                return doc_type
        
        return "general_document"
    
    def _analyze_safety_criteria(self, text: str) -> Dict[str, Any]:
        """Analyze text against safety criteria patterns and extract specific answers"""
        results = {}
        text_lower = text.lower()
        extracted_answers = {}
        
        # Load safety patterns from config
        safety_patterns = self.config.get("safety_patterns", {})
        
        for category_key, category_data in safety_patterns.items():
            category_results = {
                "found": False,
                "confidence": 0.0,
                "evidence": [],
                "questions": {}
            }
            
            total_confidence = 0.0
            question_count = 0
            
            # Process each question in the category
            for question_id, keywords in category_data.get("questions", {}).items():
                question_result = {
                    "found": False,
                    "confidence": 0.0,
                    "evidence": [],
                    "answer": None
                }
                
                # Check for keyword matches
                keyword_matches = []
                for keyword in keywords:
                    if keyword.lower() in text_lower:
                        keyword_matches.append(keyword)
                
                if keyword_matches:
                    question_result["found"] = True
                    question_result["confidence"] = min(0.3 + (len(keyword_matches) * 0.2), 0.9)
                    question_result["evidence"].extend([f"Found keyword: {kw}" for kw in keyword_matches])
                    
                    # Extract specific answer from context
                    answer = self._extract_answer_from_context(text, question_id, keywords)
                    if answer:
                        question_result["answer"] = answer
                        question_result["confidence"] = min(question_result["confidence"] + 0.1, 0.95)
                        extracted_answers[question_id] = answer
                    
                    total_confidence += question_result["confidence"]
                    question_count += 1
                
                category_results["questions"][question_id] = question_result
            
            # Calculate category-level confidence
            if question_count > 0:
                category_results["confidence"] = total_confidence / question_count
                category_results["found"] = category_results["confidence"] >= self.config["extraction"]["min_confidence"]
            
            results[category_key] = category_results
        
        # Store extracted answers in the results
        results["extracted_answers"] = extracted_answers
        
        return results
    
    def _extract_answer_from_context(self, text: str, question_id: str, keywords: List[str]) -> Optional[str]:
        """Extract specific answer from document context based on question and keywords"""
        text_lower = text.lower()
        
        # Define answer patterns for different question types
        answer_patterns = {
            # Yes/No questions
            "1": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?(?:full[-\s]*time\s+)?safety\s+director", r"safety\s+director\s+(?:is\s+)?(?:appointed|designated|hired|employed)"],
            "2": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?safety\s+committee", r"safety\s+committee\s+(?:is\s+)?(?:established|formed|created)"],
            "3": [r"(?:monthly|quarterly|weekly|annually|bi[-\s]*monthly)", r"committee\s+meets\s+(?:monthly|quarterly|weekly|annually)"],
            "4": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?present\s+findings", r"findings\s+(?:are\s+)?(?:presented|reported)\s+to\s+management"],
            "5": [r"(?:review|discuss|examine)\s+(?:safety|incidents|hazards|training)", r"committee\s+reviews\s+(?:safety|incidents|hazards)"],
            "6": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?supervisor\s+accountable", r"supervisors?\s+(?:are\s+)?(?:held\s+)?accountable"],
            "7": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?safety\s+meetings", r"safety\s+meetings\s+(?:are\s+)?(?:held|conducted)"],
            "8": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?safety\s+training\s+program", r"safety\s+training\s+program\s+(?:is\s+)?(?:in\s+place|established)"],
            
            # Safety programs
            "9": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?safety\s+incentive", r"safety\s+incentive\s+(?:program|bonus|reward)"],
            "10": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?slip\s+fall\s+prevention", r"slip\s+fall\s+prevention\s+(?:program|plan)"],
            "11": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?lifting\s+program", r"proper\s+lifting\s+(?:program|procedure|training)"],
            "12": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?ppe\s+provided", r"ppe\s+(?:is\s+)?(?:provided|supplied|issued)"],
            "13": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?equipment\s+safeguards", r"equipment\s+safeguards\s+(?:are\s+)?(?:utilized|used|installed)"],
            "14": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?equipment\s+inspection", r"equipment\s+inspection\s+(?:program|schedule)"],
            "15": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?hazardous\s+materials", r"hazardous\s+materials\s+(?:communication|program)"],
            "16": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?accident\s+investigation", r"accident\s+investigation\s+(?:program|procedure)"],
            
            # Return to work
            "17": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?return\s+to\s+work", r"return\s+to\s+work\s+(?:program|policy)"],
            "18": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?full\s+pay", r"(?:with\s+)?full\s+pay\s+(?:during|while)"],
            "19": [r"(?:written|informal|documented|verbal)", r"(?:written|informal)\s+(?:policy|program)"],
            "20": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?modified\s+duty", r"modified\s+duty\s+(?:is\s+)?(?:offered|available)"],
            "21": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?implement\s+safety\s+recommendations", r"willing\s+to\s+implement\s+safety\s+recommendations"],
            "22": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?implement\s+loss\s+control", r"willing\s+to\s+implement\s+loss\s+control"],
            
            # Workplace conditions
            "23": [r"(?:excellent|good|poor)\s+(?:housekeeping|cleanliness)", r"housekeeping\s+(?:is\s+)?(?:excellent|good|poor)"],
            "24": [r"(?:excellent|good|poor)\s+(?:equipment\s+)?condition", r"equipment\s+condition\s+(?:is\s+)?(?:excellent|good|poor)"],
            "25": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?maintenance\s+and\s+custodial", r"employees?\s+(?:perform\s+)?(?:maintenance|custodial)"],
            "26": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?(?:housekeeping|laundry|cooking|landscaping)", r"responsible\s+for\s+(?:housekeeping|laundry|cooking|landscaping)"],
            "27": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?maintain\s+exterior", r"maintain\s+(?:the\s+)?exterior"],
            
            # Risk management
            "28": [r"(?:exterior|interior)\s+(?:slips|trips|falls)", r"top\s+loss\s+driver\s+(?:is\s+)?(?:slips|trips|falls)"],
            "29": [r"(?:exterior|interior)\s+(?:slips|trips|falls)", r"exterior\s+(?:slips|trips|falls)"],
            "30": [r"(?:exterior|interior)\s+(?:slips|trips|falls)", r"interior\s+(?:slips|trips|falls)"],
            "31": [r"(?:falls\s+from\s+elevation|elevation\s+falls)", r"falls\s+from\s+elevation"],
            "32": [r"(?:combative|aggressive|violent)\s+clients?", r"combative\s+clients?"],
            "33": [r"(?:motor\s+vehicle|car|auto)\s+accidents?", r"motor\s+vehicle\s+accidents?"],
            "34": [r"(?:ergonomic|repetitive\s+motion)", r"ergonomic\s+(?:injuries|issues)"],
            "35": [r"(?:lifting|manual\s+handling)", r"lifting\s+(?:injuries|accidents)"],
            "36": [r"(?:struck\s+by|struck\s+against)", r"struck\s+(?:by|against)"],
            "37": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?proper\s+safeguards", r"proper\s+safeguards\s+(?:are\s+)?(?:in\s+place|utilized)"],
            
            # Vehicle safety
            "38": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?driver\s+safety", r"driver\s+safety\s+(?:program|training)"],
            "39": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?mvr", r"mvr\s+(?:are\s+)?(?:run|checked)"],
            "40": [r"(?:mvr\s+)?criteria|acceptability\s+criteria", r"mvr\s+acceptability\s+criteria"],
            "41": [r"(?:yes|no|y|n)\s*(?:[-,]\s*)?vehicle\s+inspection", r"vehicle\s+inspection\s+(?:program|schedule)"]
        }
        
        # Get patterns for this question
        patterns = answer_patterns.get(question_id, [])
        
        # Look for specific answer patterns
        for pattern in patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                # Extract the sentence containing the match
                sentence_start = max(0, match.start() - 100)
                sentence_end = min(len(text), match.end() + 100)
                context = text[sentence_start:sentence_end]
                
                # Determine answer based on context
                answer = self._determine_answer_from_context(context, question_id)
                if answer:
                    return answer
        
        # If no specific pattern found, look for keyword-based answers
        for keyword in keywords:
            if keyword.lower() in text_lower:
                # Find sentences containing the keyword
                sentences = re.split(r'[.!?]+', text)
                for sentence in sentences:
                    if keyword.lower() in sentence.lower():
                        answer = self._determine_answer_from_context(sentence, question_id)
                        if answer:
                            return answer
        
        return None
    
    def _determine_answer_from_context(self, context: str, question_id: str) -> Optional[str]:
        """Determine specific answer from context"""
        context_lower = context.lower()
        
        # Yes/No questions
        if question_id in ["1", "2", "4", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "20", "21", "22", "25", "26", "27", "37", "38", "39", "41"]:
            if any(word in context_lower for word in ["yes", "y", "true", "implemented", "established", "in place", "provided", "conducted"]):
                return "Yes"
            elif any(word in context_lower for word in ["no", "n", "false", "not", "none", "absent"]):
                return "No"
        
        # Frequency questions
        elif question_id == "3":
            if "monthly" in context_lower:
                return "Monthly"
            elif "quarterly" in context_lower:
                return "Quarterly"
            elif "weekly" in context_lower:
                return "Weekly"
            elif "annually" in context_lower:
                return "Annually"
        
        # Quality questions
        elif question_id in ["23", "24"]:
            if "excellent" in context_lower:
                return "Excellent"
            elif "good" in context_lower:
                return "Good"
            elif "poor" in context_lower:
                return "Poor"
        
        # Type questions
        elif question_id == "19":
            if "written" in context_lower:
                return "Written"
            elif "informal" in context_lower:
                return "Informal"
        
        # Loss driver questions
        elif question_id in ["28", "29", "30", "31", "32", "33", "34", "35", "36"]:
            if "exterior" in context_lower and any(word in context_lower for word in ["slip", "trip", "fall"]):
                return "Exterior slips, trips, or falls"
            elif "interior" in context_lower and any(word in context_lower for word in ["slip", "trip", "fall"]):
                return "Interior slips, trips, or falls"
            elif any(word in context_lower for word in ["elevation", "height", "fall from"]):
                return "Falls from elevation"
            elif any(word in context_lower for word in ["combative", "aggressive", "violent"]):
                return "Combative clients"
            elif any(word in context_lower for word in ["motor vehicle", "car", "auto", "accident"]):
                return "Motor vehicle accidents"
            elif any(word in context_lower for word in ["ergonomic", "repetitive motion"]):
                return "Ergonomic/repetitive motion"
            elif any(word in context_lower for word in ["lifting", "manual handling"]):
                return "Lifting/manual handling"
            elif any(word in context_lower for word in ["struck by", "struck against"]):
                return "Struck by/against objects"
        
        return None
    
    def _enhance_with_nlp(self, question_result: Dict[str, Any], text: str) -> Dict[str, Any]:
        """Enhance question analysis using NLP if available"""
        if not self.nlp:
            return question_result
        
        try:
            # Use SpaCy for named entity recognition and keyword extraction
            doc = self.nlp(text)
            
            # Look for safety-related entities
            safety_entities = [ent.text for ent in doc.ents if ent.label_ in ['ORG', 'PRODUCT', 'EVENT']]
            
            # Look for safety-related keywords
            safety_keywords = ['safety', 'hazard', 'risk', 'compliance', 'training', 'procedure', 'policy']
            found_keywords = [token.text.lower() for token in doc if token.text.lower() in safety_keywords]
            
            if safety_entities or found_keywords:
                question_result["confidence"] = min(question_result["confidence"] + 0.1, 0.95)
                if safety_entities:
                    question_result["evidence"].append(f"Safety entities found: {', '.join(safety_entities[:3])}")
                if found_keywords:
                    question_result["evidence"].append(f"Safety keywords found: {', '.join(set(found_keywords))}")
        
        except Exception as e:
            self.logger.warning(f"Error in NLP enhancement: {e}")
        
        return question_result
    
    def _calculate_confidence(self, extracted_data: ExtractedData) -> float:
        """Calculate overall confidence score for the extraction"""
        confidence_factors = []
        
        # Company name confidence
        if extracted_data.company_name:
            confidence_factors.append(0.9)
        
        # Document type confidence
        if extracted_data.document_type != "general_document":
            confidence_factors.append(0.8)
        
        # Safety criteria confidence
        if extracted_data.categories:
            category_confidences = []
            for cat_data in extracted_data.categories.values():
                # Skip the "extracted_answers" key which is not a category
                if isinstance(cat_data, dict) and "found" in cat_data and cat_data["found"]:
                    category_confidences.append(cat_data["confidence"])
            if category_confidences:
                confidence_factors.append(sum(category_confidences) / len(category_confidences))
        
        # Calculate overall confidence
        if confidence_factors:
            return sum(confidence_factors) / len(confidence_factors)
        else:
            return 0.0
    
    def save_results(self, extracted_data: ExtractedData, output_path: str):
        """Save extracted data to file"""
        output_path = Path(output_path)
        output_format = self.config["output"]["format"]
        
        try:
            if output_format == "json":
                with open(output_path.with_suffix('.json'), 'w') as f:
                    json.dump(asdict(extracted_data), f, indent=2, default=str)
            elif output_format == "csv":
                self._save_as_csv(extracted_data, output_path.with_suffix('.csv'))
            else:
                raise ValueError(f"Unsupported output format: {output_format}")
            
            self.logger.info(f"Results saved to: {output_path}")
        
        except Exception as e:
            self.logger.error(f"Error saving results: {e}")
    
    def _save_as_csv(self, extracted_data: ExtractedData, output_path: Path):
        """Save results in CSV format"""
        import csv
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow(['Category', 'Question ID', 'Question Text', 'Found', 'Confidence', 'Points', 'Impact', 'Evidence'])
            
            # Write data
            for category_key, category_data in extracted_data.categories.items():
                for question_id, question_data in category_data["questions"].items():
                    evidence_text = '; '.join(question_data["evidence"]) if question_data["evidence"] else ''
                    writer.writerow([
                        category_data["title"],
                        question_data["id"],
                        question_data["text"],
                        question_data["found"],
                        question_data["confidence"],
                        question_data["points"],
                        question_data["impact"],
                        evidence_text
                    ])

def main():
    """Main function for command-line usage"""
    parser = argparse.ArgumentParser(description="Supplemental Form Scraper Tool")
    parser.add_argument("input", help="Input document path or directory")
    parser.add_argument("-o", "--output", help="Output directory for results", default="./output")
    parser.add_argument("-c", "--config", help="Configuration file path")
    parser.add_argument("--format", choices=["json", "csv"], default="json", help="Output format")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Setup logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize processor
    processor = DocumentProcessor(args.config)
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Process input
    input_path = Path(args.input)
    
    if input_path.is_file():
        # Process single file
        try:
            extracted_data = processor.process_document(input_path)
            output_file = output_dir / f"{input_path.stem}_extracted"
            processor.save_results(extracted_data, str(output_file))
            print(f"Successfully processed: {input_path}")
        except Exception as e:
            print(f"Error processing {input_path}: {e}")
    
    elif input_path.is_dir():
        # Process all supported files in directory
        supported_extensions = processor.config["extraction"]["supported_formats"]
        processed_count = 0
        
        for file_path in input_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                try:
                    extracted_data = processor.process_document(file_path)
                    output_file = output_dir / f"{file_path.stem}_extracted"
                    processor.save_results(extracted_data, str(output_file))
                    processed_count += 1
                    print(f"Successfully processed: {file_path}")
                except Exception as e:
                    print(f"Error processing {file_path}: {e}")
        
        print(f"\nProcessed {processed_count} files")
    
    else:
        print(f"Input path does not exist: {input_path}")

if __name__ == "__main__":
    main()
