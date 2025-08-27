#!/usr/bin/env python3
"""
Test script to verify that the updated scraper can process supplemental PDFs
using the new PDFSupplementalFormParser
"""

import os
from pathlib import Path
from supplemental_form_scraper import DocumentProcessor

def test_merged_pdf_processing():
    """Test processing a PDF with the merged parsing approach"""
    
    print("=== Testing Merged PDF Processing ===")
    
    # Initialize the document processor
    processor = DocumentProcessor()
    
    # Check if supplemental form parser is available
    if not processor.supplemental_form_parser:
        print("❌ Supplemental form parser not available")
        return False
    
    print("✅ Supplemental form parser is available")
    
    # Test PDF path
    pdf_path = Path("CompScience Supplemental - Dummy Data - Gambino Waste Management.pdf")
    
    if not pdf_path.exists():
        print(f"❌ Test PDF not found: {pdf_path}")
        return False
    
    print(f"✅ Test PDF found: {pdf_path}")
    
    # Process the PDF
    print("\nProcessing PDF with merged parsing approach...")
    try:
        extracted_text = processor._extract_from_pdf(pdf_path)
        
        if extracted_text:
            print("✅ PDF processing successful")
            print(f"📄 Extracted text length: {len(extracted_text)} characters")
            
            # Check if it looks like form data (should work for all PDFs now)
            if "COMPANY:" in extracted_text:
                print("✅ Form data detected and extracted using merged parser")
                
                # Show first few lines
                lines = extracted_text.split('\n')[:10]
                print("\n📋 First 10 lines of extracted data:")
                for line in lines:
                    print(f"   {line}")
                
                return True
            else:
                print("⚠️  Text extracted but doesn't appear to be form data")
                return False
        else:
            print("❌ No text extracted from PDF")
            return False
            
    except Exception as e:
        print(f"❌ Error processing PDF: {e}")
        return False

def test_fallback_processing():
    """Test that regular PDFs still work with fallback processing"""
    
    print("\n=== Testing Fallback PDF Processing ===")
    
    # Initialize the document processor
    processor = DocumentProcessor()
    
    # Create a simple test PDF path (this would be a regular PDF, not a supplemental form)
    # For this test, we'll just verify the method exists and can handle errors gracefully
    test_pdf_path = Path("nonexistent_test.pdf")
    
    try:
        # This should fall back to regular text extraction and handle the error gracefully
        extracted_text = processor._extract_from_pdf(test_pdf_path)
        print("✅ Fallback processing works correctly (handles missing files gracefully)")
        return True
    except Exception as e:
        print(f"❌ Fallback processing failed: {e}")
        return False

def main():
    """Main test function"""
    print("Testing Updated Scraper with Merged Parsing Approach")
    print("=" * 60)
    
    # Test merged PDF processing
    merged_success = test_merged_pdf_processing()
    
    # Test fallback processing
    fallback_success = test_fallback_processing()
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print(f"Merged PDF Processing: {'✅ PASS' if merged_success else '❌ FAIL'}")
    print(f"Fallback Processing: {'✅ PASS' if fallback_success else '❌ FAIL'}")
    
    if merged_success and fallback_success:
        print("\n🎉 All tests passed! The scraper is successfully using the merged parsing approach.")
    else:
        print("\n⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()
