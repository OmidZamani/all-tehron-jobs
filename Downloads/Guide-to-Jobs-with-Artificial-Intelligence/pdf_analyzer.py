#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Analysis Tool - Extract and analyze job data from 1page-landing.pdf
"""

from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams
import re
import json

def extract_pdf_content(pdf_path):
    """Extract text content from PDF with better layout preservation"""
    try:
        # Try different extraction parameters for better text parsing
        laparams = LAParams(
            line_margin=0.5,
            word_margin=0.1,
            char_margin=2.0,
            boxes_flow=0.5,
            all_texts=False
        )
        
        text = extract_text(pdf_path, laparams=laparams)
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""

def analyze_pdf_structure(text):
    """Analyze the structure of the PDF to identify job entries"""
    
    print("=== PDF STRUCTURE ANALYSIS ===")
    print(f"Total text length: {len(text)} characters")
    
    # Show a sample of the text to understand structure
    print(f"\nFirst 500 characters:")
    print(text[:500])
    print("\n" + "="*50)
    
    # Look for various patterns that might indicate job entries
    patterns = [
        (r'\d+\.\s*([^\n\r]+)', 'Numbered entries (1. Title)'),
        (r'([^\n\r]*(?:فروش|ساز|کار|پز|گر)\s*[^\n\r]*)', 'Job-related words'),
        (r'Pitch[:\s]*([^\n\r]+)', 'Pitch sections'),
        (r'استفاده[^\n\r]*', 'Usage sections (Persian)'),
        (r'KPI[:\s]*([^\n\r]+)', 'KPI sections'),
    ]
    
    for pattern, description in patterns:
        matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
        print(f"\n{description}: {len(matches)} matches")
        if matches:
            # Show first few matches
            for i, match in enumerate(matches[:5]):
                print(f"  {i+1}. {match[:80]}...")
    
    return text

def find_job_entries(text):
    """Attempt to find and extract job entries from the PDF"""
    
    # Try different approaches to find job titles
    job_titles = []
    
    # Method 1: Look for numbered entries
    numbered_entries = re.findall(r'(\d+)\.\s*([^\n\r]+)', text)
    if numbered_entries:
        print(f"\nFound {len(numbered_entries)} numbered entries")
        job_titles.extend([title.strip() for num, title in numbered_entries])
    
    # Method 2: Look for Persian job-related terms
    persian_jobs = re.findall(r'([^\n\r]*(?:فروش|ساز|کار|پز|گر|دان|چی)\s*[^\n\r]*)', text)
    if persian_jobs:
        print(f"Found {len(persian_jobs)} Persian job-related terms")
        # Filter and clean
        for job in persian_jobs[:20]:  # Limit output
            if len(job.strip()) > 5:  # Skip very short matches
                job_titles.append(job.strip())
    
    # Remove duplicates while preserving order
    unique_titles = []
    seen = set()
    for title in job_titles:
        if title not in seen and len(title) > 3:
            unique_titles.append(title)
            seen.add(title)
    
    return unique_titles

def main():
    pdf_path = '1page-landing.pdf'
    
    # Extract PDF content
    print("Extracting PDF content...")
    text = extract_pdf_content(pdf_path)
    
    if not text:
        print("Failed to extract text from PDF")
        return
    
    # Analyze structure
    analyze_pdf_structure(text)
    
    # Find job entries
    print("\n\n=== JOB EXTRACTION ===")
    job_titles = find_job_entries(text)
    
    print(f"\nExtracted {len(job_titles)} potential job titles:")
    for i, title in enumerate(job_titles[:30]):  # Show first 30
        print(f"{i+1:3d}. {title}")
    
    # Save raw text for manual inspection if needed
    with open('pdf_raw_text.txt', 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"\nRaw PDF text saved to: pdf_raw_text.txt")

if __name__ == "__main__":
    main()
