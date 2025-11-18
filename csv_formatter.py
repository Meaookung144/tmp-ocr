#!/usr/bin/env python3
import json
import requests
import sys
import os
import csv
import pandas as pd

class DeepSeekCSVFormatter:
    def __init__(self, api_key="sk-dcdb66c3686c4bd9a643e4c321f525d1"):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
    
    def extract_person_data(self, ocr_text):
        """
        Extract one person's data and format as CSV-ready structure
        """
        
        prompt = f"""
        You are an expert in Thai language and government document processing. Analyze this Thai OCR text from a government asset declaration document and extract information for ONE person only.

        OCR Text:
        {ocr_text}

        Extract the following information and return ONLY a JSON object with these exact field names:

        {{
            "name": "ชื่อ-นามสกุลของบุคคล",
            "rank": "ยศ (ถ้ามี)",
            "position": "ตำแหน่ง",
            "ministry": "กระทรวงหรือหน่วยงาน",
            "submission_date": "วันที่ยื่น (รูปแบบ DD/MM/YYYY)",
            "departure_date": "วันที่พ้นจากตำแหน่ง (รูปแบบ DD/MM/YYYY)",
            "total_income": "รวมรายได้ (ตัวเลขเท่านั้น)",
            "total_expenses": "รวมรายจ่าย (ตัวเลขเท่านั้น)",
            "total_assets": "รวมทรัพย์สิน (ตัวเลขเท่านั้น)",
            "total_liabilities": "รวมหนี้สิน (ตัวเลขเท่านั้น)",
            "document_type": "ประเภทเอกสาร",
            "classification": "ชั้นความลับ"
        }}

        Rules:
        1. Clean up OCR errors and correct Thai text
        2. Extract only clear, readable information
        3. For missing information, use "ไม่ระบุ"
        4. For financial amounts, extract only numbers (no currency symbols)
        5. Return only valid JSON format
        """
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        data = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
            "max_tokens": 1024
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            
            result = response.json()
            formatted_text = result['choices'][0]['message']['content']
            
            # Clean up response to extract JSON
            if '```json' in formatted_text:
                formatted_text = formatted_text.split('```json')[1].split('```')[0]
            elif '```' in formatted_text:
                formatted_text = formatted_text.split('```')[1].split('```')[0]
            
            return json.loads(formatted_text.strip())
                
        except Exception as e:
            return {"error": str(e)}

def create_csv_schema():
    """Create CSV schema template"""
    schema_headers = [
        "name",
        "rank", 
        "position",
        "ministry",
        "submission_date",
        "departure_date",
        "total_income",
        "total_expenses", 
        "total_assets",
        "total_liabilities",
        "document_type",
        "classification"
    ]
    
    with open('schema.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(schema_headers)
    
    print("Created schema.csv with headers")

def main():
    # Create CSV schema first
    create_csv_schema()
    
    # Read OCR results
    if not os.path.exists('result.txt'):
        print("Error: result.txt not found. Please run OCR first.")
        return
    
    with open('result.txt', 'r', encoding='utf-8') as f:
        ocr_text = f.read()
    
    # Initialize formatter
    formatter = DeepSeekCSVFormatter()
    
    # Extract data for one person
    print("Extracting person data with DeepSeek...")
    person_data = formatter.extract_person_data(ocr_text)
    
    if "error" in person_data:
        print(f"Error: {person_data['error']}")
        return
    
    # Save as JSON first
    with open('person_data.json', 'w', encoding='utf-8') as f:
        json.dump(person_data, f, ensure_ascii=False, indent=2)
    
    # Convert to CSV
    df = pd.DataFrame([person_data])
    df.to_csv('person_data.csv', index=False, encoding='utf-8')
    
    print("Results saved to:")
    print("- person_data.json (JSON format)")
    print("- person_data.csv (CSV format)")
    print("- schema.csv (CSV template)")
    
    # Display the data
    print("\n=== Extracted Person Data ===")
    print(json.dumps(person_data, ensure_ascii=False, indent=2))
    
    print("\n=== CSV Preview ===")
    print(df.to_string(index=False))

if __name__ == "__main__":
    main()