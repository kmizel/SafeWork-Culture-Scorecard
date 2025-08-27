#!/usr/bin/env python3
"""
Test script for PDF Supplemental Form Parser
Demonstrates how to use the PDF supplemental form parser and integrate with ScoreCard system
"""

import json
import os
from pdf_form_parser import PDFSupplementalFormParser, ExtractedFormData

def test_supplemental_form_parser():
    """Test the PDF supplemental form parser with the Gambino Waste Management PDF"""
    
    # Initialize parser
    parser = PDFSupplementalFormParser()
    
    # Test PDF path
    pdf_path = "CompScience Supplemental - Dummy Data - Gambino Waste Management.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: Supplemental PDF file not found: {pdf_path}")
        return
    
    print("=== PDF Supplemental Form Parser Test ===")
    print(f"Testing with: {pdf_path}")
    print()
    
    # Parse the supplemental PDF form
    extracted_data = parser.parse_supplemental_form(pdf_path)
    
    # Display results
    print("=== Extraction Results ===")
    print(f"Company Name: {extracted_data.company_name}")
    print(f"Confidence Score: {extracted_data.confidence_score:.2%}")
    print(f"Total Fields: {len(extracted_data.form_fields)}")
    print(f"Extracted Answers: {len(extracted_data.extracted_answers)}")
    print()
    
    # Display metadata
    print("=== Metadata ===")
    for key, value in extracted_data.metadata.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    print()
    
    # Display extracted answers
    print("=== Extracted Answers ===")
    for question, answer in extracted_data.extracted_answers.items():
        print(f"{question}: {answer}")
    print()
    
    # Display form field types
    print("=== Form Field Types ===")
    field_types = {}
    for field in extracted_data.form_fields.values():
        field_type = field.field_type
        field_types[field_type] = field_types.get(field_type, 0) + 1
    
    for field_type, count in field_types.items():
        print(f"{field_type.title()} Fields: {count}")
    print()
    
    # Show some example form fields
    print("=== Example Form Fields ===")
    example_fields = list(extracted_data.form_fields.items())[:5]
    for field_name, field in example_fields:
        print(f"Field: {field_name}")
        print(f"  Type: {field.field_type}")
        print(f"  Value: {field.value}")
        print(f"  Group: {field.group}")
        print()
    
    # Save results
    output_file = "test_extraction_results.json"
    parser.save_results(extracted_data, output_file)
    print(f"Results saved to: {output_file}")
    
    return extracted_data

def demonstrate_integration():
    """Demonstrate how the PDF supplemental form parser can integrate with ScoreCard"""
    
    print("=== Integration Demonstration ===")
    print("This shows how the PDF supplemental form parser can integrate with the ScoreCard system")
    print()
    
    # Simulate extracting data from supplemental PDF form
    extracted_data = test_supplemental_form_parser()
    
    if not extracted_data:
        return
    
    # Convert to ScoreCard format
    scorecard_data = convert_to_scorecard_format(extracted_data)
    
    print("=== ScoreCard Integration ===")
    print("Converted data for ScoreCard system:")
    print(json.dumps(scorecard_data, indent=2))
    
    # Save ScoreCard format
    with open("scorecard_integration_data.json", "w") as f:
        json.dump(scorecard_data, f, indent=2)
    
    print(f"\nScoreCard integration data saved to: scorecard_integration_data.json")

def convert_to_scorecard_format(extracted_data: ExtractedFormData) -> dict:
    """Convert extracted supplemental PDF form data to ScoreCard format"""
    
    # Map PDF form answers to ScoreCard safety assessment categories
    scorecard_mapping = {
        # Safety Management
        'safety_director': 'Safety Director',
        'safety_committee_established': 'Safety Committee',
        'safety_committee_presents': 'Committee Reports to Management',
        'written_safety_program': 'Written Safety Program',
        'written_safety_manual': 'Written Safety Manual',
        
        # Safety Programs
        'safety_training_program': 'Safety Training Program',
        'safety_training_frequency': 'Training Frequency',
        'safety_incentive_program': 'Safety Incentive Program',
        'safety_orientation': 'New Employee Orientation',
        'safety_meetings': 'Safety Meetings',
        
        # Workplace Safety
        'equipment_safeguards': 'Equipment Safeguards',
        'maintenance_custodial': 'Maintenance Handles Custodial',
        'employees_maintain_exterior': 'Employees Maintain Exterior',
        'slip_fall_prevention': 'Slip & Fall Prevention',
        'safety_inspections': 'Safety Inspections',
        
        # Driving Safety
        'driver_safety_program': 'Driver Safety Program',
        'vehicle_inspection_program': 'Vehicle Inspection Program',
        
        # Incident Management
        'safety_incident_reporting': 'Incident Reporting',
        'safety_incident_investigation': 'Incident Investigation',
        'safety_incident_follow_up': 'Incident Follow-up',
        'safety_incident_documentation': 'Incident Documentation',
        'safety_incident_trends': 'Incident Trend Analysis',
        'safety_incident_prevention': 'Incident Prevention',
        'safety_incident_training': 'Incident Training',
        'safety_incident_communication': 'Incident Communication',
        
        # Hazards
        'falls_from_elevation': 'Falls from Elevation',
        'motor_vehicle_accidents': 'Motor Vehicle Accidents',
        'exterior_slips_trips_falls': 'Exterior Slips/Trips/Falls',
        'interior_slips_trips_falls': 'Interior Slips/Trips/Falls',
        'combative_clients': 'Combative Clients',
        'ergonomic_repetitive_motion': 'Ergonomic/Repetitive Motion',
        'lifting_manual_handling': 'Lifting/Manual Handling',
        'struck_by_against_objects': 'Struck By/Against Objects',
    }
    
    # Create ScoreCard format
    scorecard_data = {
        "company_info": {
            "name": extracted_data.company_name,
            "extraction_date": extracted_data.extraction_date,
            "source_document": "Insurance Supplemental Form"
        },
        "safety_assessment": {
            "safety_management": {},
            "safety_programs": {},
            "workplace_safety": {},
            "driving_safety": {},
            "incident_management": {},
            "hazards": {}
        },
        "company_details": {},
        "raw_extracted_data": extracted_data.extracted_answers
    }
    
    # Map extracted answers to ScoreCard categories
    for field_name, answer in extracted_data.extracted_answers.items():
        # Find matching ScoreCard category
        matched = False
        for scorecard_key, pdf_field in scorecard_mapping.items():
            if pdf_field.lower() in field_name.lower():
                # Determine category
                if scorecard_key.startswith('safety_') and 'management' in scorecard_key:
                    scorecard_data["safety_assessment"]["safety_management"][scorecard_key] = answer
                elif scorecard_key.startswith('safety_') and 'program' in scorecard_key:
                    scorecard_data["safety_assessment"]["safety_programs"][scorecard_key] = answer
                elif scorecard_key.startswith('workplace') or scorecard_key in ['equipment_safeguards', 'slip_fall_prevention']:
                    scorecard_data["safety_assessment"]["workplace_safety"][scorecard_key] = answer
                elif scorecard_key.startswith('driver') or scorecard_key.startswith('vehicle'):
                    scorecard_data["safety_assessment"]["driving_safety"][scorecard_key] = answer
                elif scorecard_key.startswith('safety_incident') or scorecard_key.startswith('incident'):
                    scorecard_data["safety_assessment"]["incident_management"][scorecard_key] = answer
                elif scorecard_key in ['falls_from_elevation', 'motor_vehicle_accidents', 'exterior_slips_trips_falls', 
                                     'interior_slips_trips_falls', 'combative_clients', 'ergonomic_repetitive_motion',
                                     'lifting_manual_handling', 'struck_by_against_objects']:
                    scorecard_data["safety_assessment"]["hazards"][scorecard_key] = answer
                else:
                    scorecard_data["company_details"][scorecard_key] = answer
                matched = True
                break
        
        # If no match found, add to company details
        if not matched:
            scorecard_data["company_details"][field_name] = answer
    
    return scorecard_data

def main():
    """Main function"""
    print("PDF Supplemental Form Parser Test and Integration Demonstration")
    print("=" * 60)
    print()
    
    # Test the parser
    test_supplemental_form_parser()
    
    print("\n" + "=" * 60)
    print()
    
    # Demonstrate integration
    demonstrate_integration()
    
    print("\n" + "=" * 60)
    print("Supplemental form parser test completed successfully!")
    print("Check the generated JSON files for detailed results.")

if __name__ == "__main__":
    main()
