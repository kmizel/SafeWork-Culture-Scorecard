#!/usr/bin/env python3
"""
PDF Supplemental Form Parser for Insurance Documents
Specialized parser for extracting data from insurance supplemental forms like the Gambino Waste Management form
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import PyPDF2
import re

@dataclass
class FormField:
    """Represents a form field with its properties"""
    name: str
    field_type: str  # 'text', 'radio', 'checkbox'
    value: Any
    tooltip: Optional[str] = None
    group: Optional[str] = None
    coordinates: Optional[Tuple[float, float, float, float]] = None

@dataclass
class ExtractedFormData:
    """Data structure for extracted supplemental form information"""
    company_name: Optional[str] = None
    document_type: str = "Insurance Supplemental Form"
    extraction_date: Optional[str] = None
    confidence_score: float = 0.0
    form_fields: Dict[str, FormField] = None
    extracted_answers: Dict[str, str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.form_fields is None:
            self.form_fields = {}
        if self.extracted_answers is None:
            self.extracted_answers = {}
        if self.metadata is None:
            self.metadata = {}
        if self.extraction_date is None:
            self.extraction_date = datetime.now().isoformat()

class PDFSupplementalFormParser:
    """Specialized parser for insurance supplemental PDF forms with form fields"""
    
    def __init__(self):
        self.logger = self._setup_logging()
        
        # Define field mappings for common insurance form patterns
        self.field_mappings = {
            # Company Information
            'company_name': ['Insured', 'Company Name', 'Business Name'],
            'effective_date': ['Eff Date', 'Effective Date', 'Policy Date'],
            'website': ['Website Address', 'Website', 'Web Address'],
            'years_in_business': ['Years in business', 'Years in Business'],
            'description': ['Description of operations', 'Operations Description'],
            
            # Employee Information
            'full_time_employees': ['Current number of employees Full time', 'Full time employees'],
            'part_time_employees': ['Part time', 'Part time employees'],
            'seasonal_employees': ['Seasonal', 'Seasonal employees'],
            'volunteers': ['Volunteers'],
            'employee_turnover_full': ['Percent of employee turnover in the last 12 months Full time'],
            'employee_turnover_part': ['Part time_2'],
            
            # Operations
            'hours_of_operation': ['Hours of operation', 'Operating Hours'],
            'hours_to': ['to'],
            'operation_frequency': ['How often', 'Frequency'],
            
            # Vehicle Information
            'company_vehicles': ['Number of company vehicles', 'Company vehicles'],
            'authorized_drivers': ['Number of employees authorized to operate company vehicles'],
            'driving_purpose': ['What is the purpose of the driving exposure'],
            'mvr_criteria_1': ['Describe MVR acceptability criteria and procedures for dealing with unacceptable drivers and violations 1'],
            'mvr_criteria_2': ['Describe MVR acceptability criteria and procedures for dealing with unacceptable drivers and violations 2'],
            
            # Safety Committee
            'safety_committee': ['commitee', 'safety committee'],
            'committee_meetings': ['meeting comittee', 'committee meetings'],
            'meeting_frequency': ['freq', 'meeting frequency'],
            
            # Safety Programs
            'safety_incentive': ['incentive', 'safety incentive program'],
            'inspection_explanation': ['inspection explain', 'inspection explanation'],
            
            # Security
            'camera_locations': ['Loc of cameras', 'Camera locations'],
            'camera_location_1': ['location of cameras 1'],
            'camera_location_2': ['location of cameras 2'],
            'camera_location_3': ['location of cameras 3'],
            
            # Contact Information
            'contact_name': ['Name', 'Contact Name'],
            'facility_sqft': ['sqft', 'Square footage'],
        }
        
        # Define radio button group mappings
        self.radio_group_mappings = {
            'Group24': 'safety_director',
            'Group25': 'safety_committee_established',
            'Group26': 'safety_committee_presents',
            'Group27': 'safety_training_program',
            'Group28': 'safety_incentive_program',
            'Group29': 'safety_rating',
            'Group30': 'safety_rating_2',
            'Group31': 'equipment_safeguards',
            'Group32': 'maintenance_custodial',
            'Group33': 'employees_maintain_exterior',
            'Group34': 'driver_safety_program',
            'Group35': 'vehicle_inspection_program',
            'Group36': 'slip_fall_prevention',
            'Group37': 'written_safety_program',
            'Group38': 'safety_orientation',
            'Group39': 'safety_meetings',
            'Group40': 'safety_audits',
            'Group41': 'safety_incident_investigation',
            'Group9': 'written_safety_manual',
            'Group10': 'safety_committee_meets',
            'Group11': 'safety_committee_frequency',
            'Group12': 'safety_committee_reports',
            'Group13': 'safety_training_frequency',
            'Group14': 'safety_inspections',
            'Group15': 'safety_inspection_frequency',
            'Group16': 'safety_incident_reporting',
            'Group17': 'safety_incident_investigation_2',
            'Group18': 'safety_incident_follow_up',
            'Group19': 'safety_incident_documentation',
            'Group20': 'safety_incident_trends',
            'Group21': 'safety_incident_prevention',
            'Group22': 'safety_incident_training',
            'Group23': 'safety_incident_communication',
            'Group9a': 'safety_manual_review',
        }
        
        # Define individual checkbox mappings
        self.checkbox_mappings = {
            'Falls from elevation': 'falls_from_elevation',
            'Motor vehicle accidents': 'motor_vehicle_accidents',
            'Exterior slips trips or falls': 'exterior_slips_trips_falls',
            'Interior slips trips or falls': 'interior_slips_trips_falls',
            'Combative clients': 'combative_clients',
            'Ergonomicrepetitive motion': 'ergonomic_repetitive_motion',
            'Liftingmanual handling': 'lifting_manual_handling',
            'Struck byagainst objects': 'struck_by_against_objects',
        }
        
        # Define radio button value mappings
        self.radio_value_mappings = {
            '/Choice1': 'Yes',
            '/Choice2': 'No',
            '/Choice3': 'N/A',
            '/On': 'Yes',
            '/Off': 'No',
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('pdf_form_parser.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def parse_supplemental_form(self, pdf_path: str) -> ExtractedFormData:
        """Parse an insurance supplemental PDF form and extract all form field data"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract form fields
                form_fields = pdf_reader.get_fields()
                if not form_fields:
                    self.logger.warning("No form fields found in supplemental PDF")
                    return self._create_empty_result()
                
                # Process form fields
                extracted_data = ExtractedFormData()
                extracted_data.form_fields = {}
                
                for field_name, field_data in form_fields.items():
                    field = self._process_form_field(field_name, field_data)
                    if field:
                        extracted_data.form_fields[field_name] = field
                
                # Extract answers from form fields
                extracted_data.extracted_answers = self._extract_answers_from_fields(extracted_data.form_fields)
                
                # Extract company information
                extracted_data.company_name = self._extract_company_name(extracted_data.form_fields)
                
                # Calculate confidence score
                extracted_data.confidence_score = self._calculate_confidence_score(extracted_data.form_fields)
                
                # Add metadata
                extracted_data.metadata = {
                    'total_fields': len(extracted_data.form_fields),
                    'text_fields': len([f for f in extracted_data.form_fields.values() if f.field_type == 'text']),
                    'radio_groups': len([f for f in extracted_data.form_fields.values() if f.field_type == 'radio']),
                    'checkboxes': len([f for f in extracted_data.form_fields.values() if f.field_type == 'checkbox']),
                    'pdf_pages': len(pdf_reader.pages),
                }
                
                return extracted_data
                
        except Exception as e:
            self.logger.error(f"Error parsing supplemental PDF form {pdf_path}: {e}")
            return self._create_empty_result()
    
    def _process_form_field(self, field_name: str, field_data: Dict) -> Optional[FormField]:
        """Process a single form field and return a FormField object"""
        try:
            field_type = field_data.get('/FT', '')
            value = field_data.get('/V', '')
            tooltip = field_data.get('/TU', '')
            
            # Determine field type
            if field_type == '/Tx':
                field_type_enum = 'text'
            elif field_type == '/Btn':
                # Check if it's a radio button group
                if field_data.get('/Ff', 0) & 49152:  # Radio button group flag
                    field_type_enum = 'radio'
                else:
                    field_type_enum = 'checkbox'
            else:
                field_type_enum = 'unknown'
            
            # Process value based on field type
            processed_value = self._process_field_value(value, field_type_enum)
            
            # Determine group for radio buttons
            group = None
            if field_type_enum == 'radio':
                group = self.radio_group_mappings.get(field_name, field_name)
            
            return FormField(
                name=field_name,
                field_type=field_type_enum,
                value=processed_value,
                tooltip=tooltip,
                group=group
            )
            
        except Exception as e:
            self.logger.error(f"Error processing field {field_name}: {e}")
            return None
    
    def _process_field_value(self, value: Any, field_type: str) -> Any:
        """Process field value based on field type"""
        if field_type == 'text':
            return str(value) if value else ""
        elif field_type == 'radio':
            return self.radio_value_mappings.get(str(value), str(value))
        elif field_type == 'checkbox':
            return 'Yes' if value == '/On' else 'No'
        else:
            return str(value) if value else ""
    
    def _extract_answers_from_fields(self, form_fields: Dict[str, FormField]) -> Dict[str, str]:
        """Extract human-readable answers from form fields"""
        answers = {}
        
        for field_name, field in form_fields.items():
            # Map field names to readable questions
            mapped_name = self._map_field_name_to_question(field_name)
            
            if field.field_type == 'text':
                if field.value:
                    answers[mapped_name] = field.value
            elif field.field_type == 'radio':
                if field.value and field.value != 'No':
                    answers[mapped_name] = field.value
            elif field.field_type == 'checkbox':
                if field.value == 'Yes':
                    answers[mapped_name] = field.value
        
        return answers
    
    def _map_field_name_to_question(self, field_name: str) -> str:
        """Map field names to human-readable questions"""
        # Check field mappings
        for question, field_names in self.field_mappings.items():
            if field_name in field_names:
                return question.replace('_', ' ').title()
        
        # Check radio group mappings
        if field_name in self.radio_group_mappings:
            return self.radio_group_mappings[field_name].replace('_', ' ').title()
        
        # Check checkbox mappings
        if field_name in self.checkbox_mappings:
            return self.checkbox_mappings[field_name].replace('_', ' ').title()
        
        # Return original field name if no mapping found
        return field_name.replace('_', ' ').title()
    
    def _extract_company_name(self, form_fields: Dict[str, FormField]) -> Optional[str]:
        """Extract company name from form fields"""
        for field_name, field in form_fields.items():
            if field.field_type == 'text' and field.value:
                if 'Insured' in field_name or 'Company Name' in field_name:
                    return field.value
        return None
    
    def _calculate_confidence_score(self, form_fields: Dict[str, FormField]) -> float:
        """Calculate confidence score based on field completeness"""
        if not form_fields:
            return 0.0
        
        total_fields = len(form_fields)
        filled_fields = 0
        
        for field in form_fields.values():
            if field.value and str(field.value).strip():
                filled_fields += 1
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def _create_empty_result(self) -> ExtractedFormData:
        """Create an empty result when parsing fails"""
        return ExtractedFormData(
            confidence_score=0.0,
            form_fields={},
            extracted_answers={},
            metadata={'error': 'Failed to parse supplemental PDF form'}
        )
    
    def save_results(self, extracted_data: ExtractedFormData, output_path: str):
        """Save extracted data to JSON file"""
        try:
            # Convert FormField objects to dictionaries
            form_fields_dict = {}
            for name, field in extracted_data.form_fields.items():
                form_fields_dict[name] = asdict(field)
            
            # Create output data
            output_data = {
                'company_name': extracted_data.company_name,
                'document_type': extracted_data.document_type,
                'extraction_date': extracted_data.extraction_date,
                'confidence_score': extracted_data.confidence_score,
                'form_fields': form_fields_dict,
                'extracted_answers': extracted_data.extracted_answers,
                'metadata': extracted_data.metadata
            }
            
            with open(output_path, 'w') as f:
                json.dump(output_data, f, indent=2)
            
            self.logger.info(f"Results saved to {output_path}")
            
        except Exception as e:
            self.logger.error(f"Error saving results to {output_path}: {e}")

def main():
    """Main function for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description="PDF Supplemental Form Parser for Insurance Documents")
    parser.add_argument("input", help="Input supplemental PDF file path")
    parser.add_argument("-o", "--output", help="Output JSON file path", default="extracted_supplemental_data.json")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Setup logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize parser
    parser_instance = PDFSupplementalFormParser()
    
    # Parse supplemental PDF form
    print(f"Parsing supplemental PDF form: {args.input}")
    extracted_data = parser_instance.parse_supplemental_form(args.input)
    
    # Save results
    parser_instance.save_results(extracted_data, args.output)
    
    # Print summary
    print(f"\nExtraction Summary:")
    print(f"Company: {extracted_data.company_name}")
    print(f"Confidence Score: {extracted_data.confidence_score:.2%}")
    print(f"Total Fields: {len(extracted_data.form_fields)}")
    print(f"Extracted Answers: {len(extracted_data.extracted_answers)}")
    print(f"Results saved to: {args.output}")

if __name__ == "__main__":
    main()
