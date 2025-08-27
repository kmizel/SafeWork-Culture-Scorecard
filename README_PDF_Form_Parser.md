# PDF Supplemental Form Parser for Insurance Documents

This specialized PDF supplemental form parser is designed to extract data from insurance supplemental forms like the Gambino Waste Management form. It can handle various form field types including text fields, radio buttons, and checkboxes.

## Features

- **Supplemental Form Detection**: Automatically detects and extracts form fields from insurance supplemental PDF documents
- **Multiple Field Types**: Supports text fields, radio button groups, and individual checkboxes
- **Intelligent Mapping**: Maps supplemental form field names to human-readable questions
- **ScoreCard Integration**: Converts extracted supplemental data to ScoreCard safety assessment format
- **Confidence Scoring**: Calculates extraction confidence based on field completeness
- **JSON Output**: Saves results in structured JSON format

## Installation

### Prerequisites

```bash
pip install PyPDF2
```

### Dependencies

The supplemental form parser requires the following Python packages:
- `PyPDF2` - For PDF reading and form field extraction
- `json` - For data serialization
- `logging` - For logging functionality
- `dataclasses` - For structured data classes

## Usage

### Basic Usage

```python
from pdf_form_parser import PDFSupplementalFormParser

# Initialize parser
parser = PDFSupplementalFormParser()

# Parse supplemental PDF form
extracted_data = parser.parse_supplemental_form("path/to/your/supplemental.pdf")

# Save results
parser.save_results(extracted_data, "output.json")

# Access extracted data
print(f"Company: {extracted_data.company_name}")
print(f"Confidence: {extracted_data.confidence_score:.2%}")
print(f"Answers: {extracted_data.extracted_answers}")
```

### Command Line Usage

```bash
# Basic parsing
python pdf_form_parser.py "CompScience Supplemental - Dummy Data - Gambino Waste Management.pdf"

# With custom output file
python pdf_form_parser.py "input.pdf" -o "extracted_supplemental_data.json"

# With verbose logging
python pdf_form_parser.py "input.pdf" -o "output.json" --verbose
```

### Test and Integration

```bash
# Run the test script to see full demonstration
python test_pdf_form_parser.py
```

## Supplemental Form Field Types Supported

### 1. Text Fields (`/Tx`)
- Company information (name, address, contact details)
- Descriptions and explanations
- Numeric values (employee counts, dates, etc.)

### 2. Radio Button Groups (`/Btn` with `/Ff`: 49152)
- Yes/No questions
- Multiple choice questions
- Grouped related questions

### 3. Individual Checkboxes (`/Btn`)
- Specific hazards or exposures
- Individual safety measures
- Optional selections

## Field Mappings

The supplemental form parser includes predefined mappings for common insurance supplemental form fields:

### Company Information
- `Insured` → Company Name
- `Eff Date` → Effective Date
- `Website Address` → Website
- `Years in business` → Years in Business
- `Description of operations` → Operations Description

### Employee Information
- `Current number of employees Full time` → Full-time Employees
- `Part time` → Part-time Employees
- `Seasonal` → Seasonal Employees
- `Volunteers` → Volunteers

### Safety Management
- `Group24` → Safety Director
- `Group25` → Safety Committee Established
- `Group26` → Safety Committee Presents to Management
- `Group27` → Safety Training Program

### Hazards and Exposures
- `Falls from elevation` → Falls from Elevation
- `Motor vehicle accidents` → Motor Vehicle Accidents
- `Exterior slips trips or falls` → Exterior Slips/Trips/Falls
- `Interior slips trips or falls` → Interior Slips/Trips/Falls

## Output Format

### ExtractedFormData Structure

```python
@dataclass
class ExtractedFormData:
    company_name: Optional[str]
    document_type: str = "PDF Form"
    extraction_date: Optional[str]
    confidence_score: float
    form_fields: Dict[str, FormField]
    extracted_answers: Dict[str, str]
    metadata: Dict[str, Any]
```

### JSON Output Example

```json
{
  "company_name": "Gambino's Waste Management",
  "document_type": "Insurance Supplemental Form",
  "extraction_date": "2025-08-27T00:50:21.025665",
  "confidence_score": 0.49333333333333335,
  "form_fields": {
    "Insured": {
      "name": "Insured",
      "field_type": "text",
      "value": "Gambino's Waste Management",
      "tooltip": "Insured",
      "group": null
    },
    "Group24": {
      "name": "Group24",
      "field_type": "radio",
      "value": "Yes",
      "tooltip": "",
      "group": "safety_director"
    }
  },
  "extracted_answers": {
    "Company Name": "Gambino's Waste Management",
    "Safety Director": "Yes",
    "Safety Committee Established": "Yes"
  },
  "metadata": {
    "total_fields": 75,
    "text_fields": 28,
    "radio_groups": 34,
    "checkboxes": 13,
    "pdf_pages": 2
  }
}
```

## ScoreCard Integration

The supplemental form parser can convert extracted data to ScoreCard safety assessment format:

### ScoreCard Format

```json
{
  "company_info": {
    "name": "Gambino's Waste Management",
    "extraction_date": "2025-08-27T00:50:59.995497",
    "source_document": "Insurance Supplemental Form"
  },
  "safety_assessment": {
    "safety_management": {
      "safety_director": "Yes",
      "safety_committee_established": "Yes"
    },
    "safety_programs": {
      "safety_training_program": "Yes"
    },
    "workplace_safety": {
      "equipment_safeguards": "Yes"
    },
    "driving_safety": {},
    "incident_management": {
      "safety_incident_investigation": "Yes"
    },
    "hazards": {
      "falls_from_elevation": "Yes"
    }
  },
  "company_details": {
    "effective_date": "08/23/25",
    "website": "fugetaboutit.org"
  }
}
```

## Integration with Existing Scraper

To integrate with the existing `supplemental_form_scraper.py`:

```python
# In supplemental_form_scraper.py
from pdf_form_parser import PDFSupplementalFormParser

class DocumentProcessor:
    def __init__(self, config_path: Optional[str] = None):
        # ... existing initialization ...
        self.supplemental_form_parser = PDFSupplementalFormParser()
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Enhanced PDF extraction that handles supplemental forms"""
        try:
            # First, try to extract form fields
            extracted_data = self.supplemental_form_parser.parse_supplemental_form(str(file_path))
            
            if extracted_data.confidence_score > 0.3:  # Supplemental form detected
                # Convert to text format for further processing
                form_text = self._convert_supplemental_form_data_to_text(extracted_data)
                return form_text
            
            # Fall back to regular text extraction
            return self._extract_text_from_pdf(file_path)
            
        except Exception as e:
            self.logger.error(f"Error extracting from supplemental PDF {file_path}: {e}")
            return ""
    
    def _convert_supplemental_form_data_to_text(self, extracted_data: ExtractedFormData) -> str:
        """Convert extracted supplemental form data to text format"""
        text_lines = []
        text_lines.append(f"COMPANY: {extracted_data.company_name}")
        text_lines.append("=" * 50)
        
        for question, answer in extracted_data.extracted_answers.items():
            text_lines.append(f"{question}: {answer}")
        
        return "\n".join(text_lines)
```

## Customization

### Adding New Field Mappings

```python
# In PDFSupplementalFormParser.__init__()
self.field_mappings.update({
    'new_field_category': ['New Field Name', 'Alternative Field Name'],
})

self.radio_group_mappings.update({
    'NewGroup': 'new_question_category',
})

self.checkbox_mappings.update({
    'New Checkbox': 'new_checkbox_category',
})
```

### Custom Value Processing

```python
def _process_field_value(self, value: Any, field_type: str) -> Any:
    """Custom field value processing"""
    if field_type == 'text':
        # Add custom text processing
        return str(value).strip() if value else ""
    elif field_type == 'radio':
        # Add custom radio button processing
        custom_mappings = {
            '/Choice1': 'Yes',
            '/Choice2': 'No',
            '/Choice3': 'N/A',
            '/CustomValue': 'Custom Answer',
        }
        return custom_mappings.get(str(value), str(value))
    # ... rest of processing
```

## Error Handling

The supplemental form parser includes comprehensive error handling:

- **File Not Found**: Returns empty result with error metadata
- **Invalid PDF**: Logs error and returns empty result
- **Missing Form Fields**: Logs warning and processes available fields
- **Field Processing Errors**: Logs individual field errors and continues

## Logging

The supplemental form parser uses Python's logging module:

```python
import logging

# Set log level
logging.getLogger().setLevel(logging.DEBUG)

# Logs are saved to 'pdf_form_parser.log'
```

## Performance Considerations

- **Large PDFs**: The supplemental form parser processes forms efficiently, but very large PDFs may take longer
- **Memory Usage**: Minimal memory footprint as it processes fields sequentially
- **Field Count**: Performance scales linearly with the number of form fields

## Troubleshooting

### Common Issues

1. **No form fields detected**
   - Ensure the supplemental PDF contains actual form fields, not just text
   - Check if the PDF is password-protected
   - Verify the PDF was created with form creation tools

2. **Low confidence scores**
   - Many empty fields will result in lower confidence
   - Check if the supplemental form is partially filled
   - Verify field mappings are correct

3. **Missing field mappings**
   - Add custom mappings for your specific supplemental form fields
   - Check the field names in the PDF using PyPDF2

### Debug Mode

```bash
python pdf_form_parser.py "input.pdf" --verbose
```

This will show detailed logging information about supplemental form field processing.

## Examples

### Example 1: Basic Supplemental Form Parsing

```python
from pdf_form_parser import PDFSupplementalFormParser

parser = PDFSupplementalFormParser()
data = parser.parse_supplemental_form("insurance_supplemental.pdf")

print(f"Company: {data.company_name}")
print(f"Fields extracted: {len(data.form_fields)}")
print(f"Answers: {len(data.extracted_answers)}")
```

### Example 2: Integration with ScoreCard

```python
from pdf_form_parser import PDFSupplementalFormParser
from test_pdf_form_parser import convert_to_scorecard_format

parser = PDFSupplementalFormParser()
extracted_data = parser.parse_supplemental_form("supplemental.pdf")
scorecard_data = convert_to_scorecard_format(extracted_data)

# Use scorecard_data in your ScoreCard application
```

### Example 3: Custom Field Processing

```python
class CustomPDFSupplementalFormParser(PDFSupplementalFormParser):
    def __init__(self):
        super().__init__()
        
        # Add custom field mappings
        self.field_mappings.update({
            'custom_category': ['Custom Field 1', 'Custom Field 2'],
        })
    
    def _process_field_value(self, value: Any, field_type: str) -> Any:
        # Add custom processing logic
        processed_value = super()._process_field_value(value, field_type)
        
        if field_type == 'text' and processed_value:
            # Apply custom text processing
            processed_value = processed_value.upper()
        
        return processed_value
```

## Contributing

To extend the supplemental form parser:

1. **Add new field mappings** in the `__init__` method
2. **Extend field processing** in `_process_field_value`
3. **Add new field types** in `_process_form_field`
4. **Update ScoreCard integration** in `convert_to_scorecard_format`

## License

This supplemental form parser is part of the ScoreCard project and follows the same licensing terms.
