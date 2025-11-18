#!/usr/bin/env python3
import json
import requests
import sys
import os

class DeepSeekFormatter:
    def __init__(self, api_key="sk-dcdb66c3686c4bd9a643e4c321f525d1"):
        self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        
        if not self.api_key:
            print("Error: Please set DEEPSEEK_API_KEY environment variable")
            sys.exit(1)
    
    def format_thai_ocr_data(self, ocr_text, schema=None):
        """
        Use DeepSeek to format and structure Thai OCR text according to schema
        """
        
        default_schema = {
            "personal_info": {
                "name": "ชื่อ-นามสกุล",
                "position": "ตำแหน่ง",
                "ministry": "กระทรวง",
                "date": "วันที่"
            },
            "financial_summary": {
                "total_income": "รวมรายได้",
                "total_expenses": "รวมรายจ่าย", 
                "total_assets": "รวมทรัพย์สิน",
                "total_liabilities": "รวมหนี้สิน"
            }
        }
        
        schema = schema or default_schema
        
        prompt = f"""
        You are an expert in Thai language and document processing. Please analyze this Thai OCR text from a government asset declaration document and extract structured information according to the provided schema.

        OCR Text:
        {ocr_text}

        Schema:
        {json.dumps(schema, ensure_ascii=False, indent=2)}

        Please:
        1. Clean up OCR errors and correct Thai text where obvious
        2. Extract information according to the schema structure
        3. Return a JSON object with the extracted and cleaned data
        4. If information is missing or unclear, mark as "ไม่ระบุ" (not specified)
        5. Preserve Thai language in the output

        Return only valid JSON format.
        """
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "max_tokens": 2048
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            
            result = response.json()
            formatted_text = result['choices'][0]['message']['content']
            
            # Try to extract JSON from the response
            try:
                # Remove markdown code blocks if present
                if '```json' in formatted_text:
                    formatted_text = formatted_text.split('```json')[1].split('```')[0]
                elif '```' in formatted_text:
                    formatted_text = formatted_text.split('```')[1].split('```')[0]
                
                return json.loads(formatted_text.strip())
            except json.JSONDecodeError:
                return {"raw_response": formatted_text, "error": "Could not parse as JSON"}
                
        except Exception as e:
            return {"error": str(e)}

def main():
    # Read OCR results
    if not os.path.exists('result.txt'):
        print("Error: result.txt not found. Please run OCR first.")
        return
    
    with open('result.txt', 'r', encoding='utf-8') as f:
        ocr_text = f.read()
    
    # Initialize DeepSeek formatter
    formatter = DeepSeekFormatter()
    
    # Process text in chunks if too large
    chunk_size = 3000  # Adjust based on token limits
    chunks = [ocr_text[i:i+chunk_size] for i in range(0, len(ocr_text), chunk_size)]
    
    results = []
    for i, chunk in enumerate(chunks):
        print(f"Processing chunk {i+1}/{len(chunks)}...")
        result = formatter.format_thai_ocr_data(chunk)
        results.append({f"chunk_{i+1}": result})
    
    # Save formatted results
    output_file = 'formatted_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"Formatted results saved to {output_file}")
    
    # Display summary
    print("\n=== Summary of Extracted Information ===")
    for i, chunk_result in enumerate(results):
        chunk_data = chunk_result[f"chunk_{i+1}"]
        if "error" not in chunk_data:
            print(f"\nChunk {i+1}:")
            print(json.dumps(chunk_data, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()