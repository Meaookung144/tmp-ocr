#!/usr/bin/env python3
import pytesseract
from pdf2image import convert_from_path
import sys
import os

def ocr_thai_pdf(pdf_path, output_path):
    """
    Extract Thai text from PDF using OCR and save to text file
    """
    try:
        # Convert PDF pages to images
        pages = convert_from_path(pdf_path)
        
        # Extract text from each page
        full_text = ""
        for i, page in enumerate(pages):
            print(f"Processing page {i+1}/{len(pages)}...")
            
            # Use Thai language for OCR
            text = pytesseract.image_to_string(page, lang='tha+eng')
            full_text += f"--- Page {i+1} ---\n"
            full_text += text + "\n\n"
        
        # Save to result file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_text)
        
        print(f"OCR completed! Text saved to {output_path}")
        print(f"Total pages processed: {len(pages)}")
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    pdf_file = "./thamnas.pdf"
    output_file = "result.txt"
    
    # Check if PDF exists
    if not os.path.exists(pdf_file):
        print(f"Error: {pdf_file} not found in current directory")
        print("Please place your PDF file as 'file.pdf' in this directory")
        sys.exit(1)
    
    # Perform OCR
    success = ocr_thai_pdf(pdf_file, output_file)
    
    if success:
        print(f"Successfully extracted Thai text from {pdf_file} to {output_file}")
    else:
        print("OCR failed")
        sys.exit(1)