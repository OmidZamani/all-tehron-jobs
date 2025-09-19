#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Jobs Extractor and Comparison Tool
Extracts job data from 1page-landing.pdf and compares with jobs.ts
"""

import re
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from difflib import SequenceMatcher

@dataclass
class Job:
    """Job data structure matching the PDF and TypeScript format"""
    title: str
    pitch: str
    key_uses: List[str]
    prompts: List[str]
    automation: str
    kpis: List[str]
    id: Optional[int] = None

class PDFJobExtractor:
    def __init__(self, pdf_text: str):
        self.pdf_text = pdf_text
        self.jobs = []
    
    def extract_jobs(self) -> List[Job]:
        """Extract all job entries from the PDF text"""
        # The PDF appears to have a table structure with specific headers
        # Let's identify job titles and their associated content
        
        # Split the text into sections based on job title patterns
        job_sections = self._split_into_job_sections()
        
        for section in job_sections:
            job = self._parse_job_section(section)
            if job:
                self.jobs.append(job)
        
        return self.jobs
    
    def _split_into_job_sections(self) -> List[str]:
        """Split the PDF text into individual job sections"""
        # Look for patterns that indicate job titles
        # In the PDF, job titles appear to be standalone lines with specific formatting
        
        sections = []
        lines = self.pdf_text.split('\n')
        current_section = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this line looks like a job title
            if self._is_job_title_line(line):
                if current_section:
                    sections.append('\n'.join(current_section))
                    current_section = []
                current_section.append(line)
            else:
                current_section.append(line)
        
        # Add the last section
        if current_section:
            sections.append('\n'.join(current_section))
        
        return sections
    
    def _is_job_title_line(self, line: str) -> bool:
        """Check if a line contains a job title"""
        # Common Persian job titles and patterns
        job_indicators = [
            'برنامه‌نویس', 'طراح', 'تعمیرکار', 'مکانیک', 'برق‌کار',
            'نصاب', 'هوشمند‌ساز', 'جوشکار', 'کابینت‌ساز', 'نجار',
            'تکنسین', 'متخصص', 'کارشناس', 'مشاور', 'وکیل',
            'آژانس', 'راهنمای', 'مترجم', 'مدرس', 'روانشناس',
            'برنامه‌ریز', 'تشریفات‌چی', 'خدمات', 'قالیشویی',
            'باغبانی', 'نگهداری', 'پرستاری', 'کیترینگ',
            'عکاسی', 'فیلم‌برداری', 'مدیر', 'امنیتی',
            'حمل‌ونقل', 'آرایشگر', 'پیرایشگر', 'میکروپیگمنتیشن',
            'لیزردرمانی', 'ماساژدرمان', 'فیزیوتراپ', 'تغذیه',
            'دندان‌پزشک', 'پزشک', 'دامپزشک', 'پرستار',
            'کاردرمانگر', 'فروشنده', 'بازاریاب', 'نماینده',
            'کپی‌رایتر', 'یوتیوبر', 'آشپز', 'پیتزاساز'
        ]
        
        return any(indicator in line for indicator in job_indicators)
    
    def _parse_job_section(self, section: str) -> Optional[Job]:
        """Parse a job section to extract structured data"""
        lines = [line.strip() for line in section.split('\n') if line.strip()]
        
        if not lines:
            return None
        
        # First line should be the job title
        title = lines[0]
        
        # Find the pitch (description)
        pitch = self._extract_pitch(lines)
        
        # Extract key uses (3 استفاده کلیدی)
        key_uses = self._extract_key_uses(lines)
        
        # Extract prompts (2 پرامپت آماده)
        prompts = self._extract_prompts(lines)
        
        # Extract automation (1 مینی‌اتوماسیون)
        automation = self._extract_automation(lines)
        
        # Extract KPIs (2 KPI قابل سنجش)
        kpis = self._extract_kpis(lines)
        
        return Job(
            title=title,
            pitch=pitch,
            key_uses=key_uses,
            prompts=prompts,
            automation=automation,
            kpis=kpis
        )
    
    def _extract_pitch(self, lines: List[str]) -> str:
        """Extract the pitch/description from job lines"""
        # The pitch is usually the longest paragraph after the title
        pitch_candidates = []
        
        for line in lines[1:]:  # Skip the title
            if len(line) > 100:  # Pitches are usually long
                pitch_candidates.append(line)
        
        return max(pitch_candidates, key=len) if pitch_candidates else ""
    
    def _extract_key_uses(self, lines: List[str]) -> List[str]:
        """Extract the 3 key ChatGPT uses"""
        uses = []
        # Look for lines with semicolon-separated content
        for line in lines:
            if '؛' in line and len(line) > 50:
                uses.extend([use.strip() for use in line.split('؛')])
        
        # Return up to 3 uses
        return uses[:3] if uses else []
    
    def _extract_prompts(self, lines: List[str]) -> List[str]:
        """Extract the 2 ready prompts"""
        prompts = []
        
        for line in lines:
            # Look for lines that contain prompt indicators
            if any(indicator in line for indicator in ['بنویس', 'تهیه کن', 'ارائه بده', 'پیشنهاد']):
                # Split by common separators
                if '/' in line:
                    prompts.extend([p.strip() for p in line.split('/') if len(p.strip()) > 10])
                elif '.' in line and len(line) > 50:
                    prompts.append(line.strip())
        
        return prompts[:2] if prompts else []
    
    def _extract_automation(self, lines: List[str]) -> str:
        """Extract the mini-automation description"""
        for line in lines:
            # Look for lines mentioning automation tools
            automation_keywords = ['ChatGPT', 'Google Sheets', 'Telegram', 'WhatsApp', 'ربات', 'خودکار']
            if any(keyword in line for keyword in automation_keywords) and len(line) > 30:
                return line.strip()
        
        return ""
    
    def _extract_kpis(self, lines: List[str]) -> List[str]:
        """Extract the 2 measurable KPIs"""
        kpis = []
        
        for line in lines:
            # Look for lines with percentages or time savings
            if any(indicator in line for indicator in ['٪', 'دقیقه', 'ساعت', 'روز', 'هفته', 'ماه']):
                if '؛' in line:
                    kpis.extend([kpi.strip() for kpi in line.split('؛')])
                else:
                    kpis.append(line.strip())
        
        return kpis[:2] if kpis else []

class JobsComparator:
    def __init__(self, pdf_jobs: List[Job], ts_jobs: List[Dict[str, Any]]):
        self.pdf_jobs = pdf_jobs
        self.ts_jobs = ts_jobs
        
    def compare_jobs(self) -> Dict[str, Any]:
        """Compare PDF jobs with TypeScript jobs and generate report"""
        report = {
            'summary': {
                'pdf_jobs_count': len(self.pdf_jobs),
                'ts_jobs_count': len(self.ts_jobs),
                'matched_jobs': 0,
                'missing_in_ts': [],
                'missing_in_pdf': [],
                'incomplete_jobs': []
            },
            'detailed_comparison': []
        }
        
        # Create mapping of TS jobs by title for quick lookup
        ts_jobs_by_title = {self._normalize_title(job['title']): job for job in self.ts_jobs}
        
        # Compare each PDF job with TS jobs
        for pdf_job in self.pdf_jobs:
            normalized_title = self._normalize_title(pdf_job.title)
            
            if normalized_title in ts_jobs_by_title:
                ts_job = ts_jobs_by_title[normalized_title]
                comparison = self._compare_individual_job(pdf_job, ts_job)
                report['detailed_comparison'].append(comparison)
                
                if comparison['is_complete']:
                    report['summary']['matched_jobs'] += 1
                else:
                    report['summary']['incomplete_jobs'].append(pdf_job.title)
            else:
                report['summary']['missing_in_ts'].append(pdf_job.title)
        
        # Find TS jobs not in PDF
        pdf_titles = {self._normalize_title(job.title) for job in self.pdf_jobs}
        for ts_job in self.ts_jobs:
            normalized_title = self._normalize_title(ts_job['title'])
            if normalized_title not in pdf_titles:
                report['summary']['missing_in_pdf'].append(ts_job['title'])
        
        return report
    
    def _normalize_title(self, title: str) -> str:
        """Normalize job title for comparison"""
        # Remove special characters and extra spaces
        normalized = re.sub(r'[^\w\s]', '', title)
        normalized = re.sub(r'\s+', ' ', normalized).strip().lower()
        return normalized
    
    def _compare_individual_job(self, pdf_job: Job, ts_job: Dict[str, Any]) -> Dict[str, Any]:
        """Compare individual job between PDF and TS"""
        comparison = {
            'title': pdf_job.title,
            'ts_id': ts_job.get('id'),
            'is_complete': True,
            'issues': []
        }
        
        # Compare pitch
        pitch_similarity = self._calculate_similarity(pdf_job.pitch, ts_job.get('pitch', ''))
        if pitch_similarity < 0.7:
            comparison['issues'].append(f"Pitch similarity low: {pitch_similarity:.2f}")
            comparison['is_complete'] = False
        
        # Compare key uses
        ts_key_uses = ts_job.get('keyUse', '').split('؛') if ts_job.get('keyUse') else []
        if len(pdf_job.key_uses) != len(ts_key_uses):
            comparison['issues'].append(f"Key uses count mismatch: PDF={len(pdf_job.key_uses)}, TS={len(ts_key_uses)}")
            comparison['is_complete'] = False
        
        # Compare prompts
        ts_prompts = ts_job.get('prompts', '').split(' / ') if ts_job.get('prompts') else []
        if len(pdf_job.prompts) != len(ts_prompts):
            comparison['issues'].append(f"Prompts count mismatch: PDF={len(pdf_job.prompts)}, TS={len(ts_prompts)}")
            comparison['is_complete'] = False
        
        # Compare automation
        automation_similarity = self._calculate_similarity(pdf_job.automation, ts_job.get('automation', ''))
        if automation_similarity < 0.5:
            comparison['issues'].append(f"Automation similarity low: {automation_similarity:.2f}")
            comparison['is_complete'] = False
        
        # Compare KPIs
        ts_kpis = ts_job.get('kpi', '').split('؛') if ts_job.get('kpi') else []
        if len(pdf_job.kpis) != len(ts_kpis):
            comparison['issues'].append(f"KPIs count mismatch: PDF={len(pdf_job.kpis)}, TS={len(ts_kpis)}")
            comparison['is_complete'] = False
        
        return comparison
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

def main():
    """Main function to run the comparison"""
    # Read PDF text (this would be provided as input)
    pdf_text = """
    # PDF content will be provided here
    """
    
    # Read TypeScript jobs data (this would be parsed from the TS file)
    ts_jobs = []
    
    # Extract jobs from PDF
    extractor = PDFJobExtractor(pdf_text)
    pdf_jobs = extractor.extract_jobs()
    
    # Compare jobs
    comparator = JobsComparator(pdf_jobs, ts_jobs)
    report = comparator.compare_jobs()
    
    # Output report
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
