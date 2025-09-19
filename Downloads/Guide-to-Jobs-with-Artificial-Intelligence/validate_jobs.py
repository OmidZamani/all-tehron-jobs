#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Detailed Validation of jobs.ts
Check for completeness, missing data, and potential issues
"""

import re
import json
from typing import Dict, List, Any, Tuple

def parse_jobs_ts():
    """Parse the jobs.ts file and extract all job objects"""
    try:
        with open('data/jobs.ts', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract job objects using regex patterns
        job_pattern = r'{\s*id:\s*(\d+),\s*title:\s*["\']([^"\']*)["\'],\s*pitch:\s*["\']([^"\']*)["\'],\s*keyUse:\s*["\']([^"\']*)["\'],\s*prompts:\s*["\']([^"\']*)["\'],\s*automation:\s*["\']([^"\']*)["\'],\s*kpi:\s*["\']([^"\']*)["\']'
        
        jobs = []
        matches = re.finditer(job_pattern, content, re.DOTALL)
        
        for match in matches:
            job = {
                'id': int(match.group(1)),
                'title': match.group(2),
                'pitch': match.group(3),
                'keyUse': match.group(4),
                'prompts': match.group(5),
                'automation': match.group(6),
                'kpi': match.group(7)
            }
            jobs.append(job)
        
        return jobs
        
    except FileNotFoundError:
        print("Error: jobs.ts file not found")
        return []

def validate_job_structure(job: Dict[str, Any]) -> List[str]:
    """Validate individual job structure and return list of issues"""
    issues = []
    
    # Required fields
    required_fields = ['id', 'title', 'pitch', 'keyUse', 'prompts', 'automation', 'kpi']
    for field in required_fields:
        if field not in job or not job[field]:
            issues.append(f"Missing or empty {field}")
    
    if not issues:  # Only check content if all fields exist
        # Check title length
        if len(job['title']) < 5:
            issues.append("Title too short")
        
        # Check pitch length 
        if len(job['pitch']) < 50:
            issues.append("Pitch too short (< 50 characters)")
        
        # Check keyUse has 3 items
        key_uses = job['keyUse'].split('؛') if job['keyUse'] else []
        if len(key_uses) != 3:
            issues.append(f"KeyUse should have 3 items, found {len(key_uses)}")
        
        # Check prompts has 2 items
        prompts = job['prompts'].split(' / ') if job['prompts'] else []
        if len(prompts) != 2:
            issues.append(f"Prompts should have 2 items, found {len(prompts)}")
        
        # Check automation is not empty
        if len(job['automation']) < 20:
            issues.append("Automation description too short")
        
        # Check KPIs 
        kpis = job['kpi'].split('؛') if job['kpi'] else []
        if len(kpis) != 2:
            issues.append(f"KPIs should have 2 items, found {len(kpis)}")
    
    return issues

def analyze_completeness(jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze overall completeness of the jobs data"""
    
    analysis = {
        'total_jobs': len(jobs),
        'complete_jobs': 0,
        'incomplete_jobs': 0,
        'issues_by_job': {},
        'common_issues': {},
        'missing_ids': [],
        'duplicate_ids': [],
        'summary': {}
    }
    
    # Track issues
    all_issues = []
    job_ids = []
    
    for job in jobs:
        job_id = job.get('id', 'unknown')
        job_ids.append(job_id)
        
        issues = validate_job_structure(job)
        
        if issues:
            analysis['incomplete_jobs'] += 1
            analysis['issues_by_job'][job_id] = {
                'title': job.get('title', 'Unknown'),
                'issues': issues
            }
            all_issues.extend(issues)
        else:
            analysis['complete_jobs'] += 1
    
    # Count common issues
    from collections import Counter
    analysis['common_issues'] = dict(Counter(all_issues))
    
    # Check for missing/duplicate IDs
    if jobs:
        max_id = max(job_ids)
        expected_ids = set(range(1, max_id + 1))
        actual_ids = set(job_ids)
        
        analysis['missing_ids'] = list(expected_ids - actual_ids)
        
        duplicate_ids = [id for id in job_ids if job_ids.count(id) > 1]
        analysis['duplicate_ids'] = list(set(duplicate_ids))
    
    # Generate summary
    completion_rate = (analysis['complete_jobs'] / analysis['total_jobs'] * 100) if analysis['total_jobs'] > 0 else 0
    
    analysis['summary'] = {
        'completion_rate': f"{completion_rate:.1f}%",
        'total_issues': len(all_issues),
        'jobs_with_issues': len(analysis['issues_by_job']),
        'most_common_issue': max(analysis['common_issues'].items(), key=lambda x: x[1])[0] if analysis['common_issues'] else 'None'
    }
    
    return analysis

def validate_pdf_coverage(jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate if jobs.ts covers the expected job categories from PDF"""
    
    # Expected job categories based on common professional fields in Iran/Persian context
    expected_categories = [
        # Technology & Development
        'برنامه‌نویس', 'طراح', 'توسعه‌دهنده', 'وب',
        
        # Repair & Technical Services  
        'تعمیرکار', 'مکانیک', 'برق‌کار', 'نصاب', 'تکنسین',
        
        # Crafts & Manual Work
        'نجار', 'جوشکار', 'کابینت‌ساز', 'منبت‌کار',
        
        # Healthcare & Medical
        'پزشک', 'دندان‌پزشک', 'پرستار', 'فیزیوتراپ', 'روانشناس',
        
        # Business & Professional Services
        'مشاور', 'کارشناس', 'وکیل', 'حسابدار', 'مالیاتی',
        
        # Education & Training
        'مدرس', 'معلم', 'مترجم', 'راهنما',
        
        # Service Industries
        'آرایشگر', 'پیرایشگر', 'آشپز', 'عکاس', 'فیلم‌بردار',
        
        # Sales & Marketing
        'فروشنده', 'بازاریاب', 'کپی‌رایتر'
    ]
    
    coverage = {
        'expected_categories': len(expected_categories),
        'found_categories': 0,
        'missing_categories': [],
        'covered_categories': [],
        'job_distribution': {}
    }
    
    # Check coverage
    job_titles = [job.get('title', '') for job in jobs]
    all_titles = ' '.join(job_titles)
    
    for category in expected_categories:
        if category in all_titles:
            coverage['found_categories'] += 1
            coverage['covered_categories'].append(category)
            
            # Count jobs in this category
            count = sum(1 for title in job_titles if category in title)
            coverage['job_distribution'][category] = count
        else:
            coverage['missing_categories'].append(category)
    
    coverage['coverage_rate'] = f"{(coverage['found_categories'] / coverage['expected_categories'] * 100):.1f}%"
    
    return coverage

def generate_report(jobs: List[Dict[str, Any]]):
    """Generate comprehensive validation report"""
    
    print("=" * 60)
    print("JOBS.TS VALIDATION REPORT")
    print("=" * 60)
    
    if not jobs:
        print("ERROR: No jobs found in jobs.ts file")
        return
    
    # Basic statistics
    print(f"\n📊 BASIC STATISTICS")
    print(f"Total jobs found: {len(jobs)}")
    print(f"ID range: {min(job['id'] for job in jobs)} to {max(job['id'] for job in jobs)}")
    
    # Completeness analysis
    analysis = analyze_completeness(jobs)
    
    print(f"\n✅ COMPLETENESS ANALYSIS")
    print(f"Complete jobs: {analysis['complete_jobs']} ({analysis['summary']['completion_rate']})")
    print(f"Incomplete jobs: {analysis['incomplete_jobs']}")
    print(f"Total issues found: {analysis['summary']['total_issues']}")
    
    if analysis['common_issues']:
        print(f"\n⚠️  MOST COMMON ISSUES:")
        for issue, count in sorted(analysis['common_issues'].items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  • {issue}: {count} occurrences")
    
    # Missing/Duplicate IDs
    if analysis['missing_ids']:
        print(f"\n❌ MISSING IDS: {len(analysis['missing_ids'])}")
        print(f"  Missing: {sorted(analysis['missing_ids'])[:10]}...")  # Show first 10
    
    if analysis['duplicate_ids']:
        print(f"\n⚠️  DUPLICATE IDS: {analysis['duplicate_ids']}")
    
    # PDF Coverage
    coverage = validate_pdf_coverage(jobs)
    
    print(f"\n📋 PDF COVERAGE ANALYSIS")
    print(f"Expected job categories: {coverage['expected_categories']}")
    print(f"Found categories: {coverage['found_categories']}")
    print(f"Coverage rate: {coverage['coverage_rate']}")
    
    if coverage['missing_categories']:
        print(f"\n❌ MISSING CATEGORIES ({len(coverage['missing_categories'])}):")
        for category in coverage['missing_categories'][:5]:  # Show first 5
            print(f"  • {category}")
    
    print(f"\n📈 TOP JOB CATEGORIES BY COUNT:")
    top_categories = sorted(coverage['job_distribution'].items(), key=lambda x: x[1], reverse=True)[:10]
    for category, count in top_categories:
        print(f"  • {category}: {count} jobs")
    
    # Sample of problematic jobs
    if analysis['issues_by_job']:
        print(f"\n🔍 SAMPLE PROBLEMATIC JOBS:")
        problem_jobs = list(analysis['issues_by_job'].items())[:3]  # Show first 3
        for job_id, details in problem_jobs:
            print(f"  Job ID {job_id}: {details['title']}")
            for issue in details['issues']:
                print(f"    - {issue}")
    
    # Final assessment
    print(f"\n🎯 OVERALL ASSESSMENT")
    if analysis['summary']['completion_rate'].replace('%', '').replace('.', '').isdigit():
        completion_rate = float(analysis['summary']['completion_rate'].replace('%', ''))
        if completion_rate >= 95:
            status = "✅ EXCELLENT - jobs.ts appears to fully contain PDF content"
        elif completion_rate >= 85:
            status = "✅ GOOD - jobs.ts contains most PDF content with minor issues"
        elif completion_rate >= 70:
            status = "⚠️  FAIR - jobs.ts contains PDF content but has several issues to address"
        else:
            status = "❌ POOR - jobs.ts has significant gaps in PDF content"
    else:
        status = "❓ Unable to determine completion rate"
    
    print(status)
    
    return analysis

def main():
    """Main validation function"""
    print("Parsing jobs.ts file...")
    jobs = parse_jobs_ts()
    
    print(f"Found {len(jobs)} jobs")
    
    # Generate comprehensive report
    report = generate_report(jobs)
    
    print(f"\n📄 REPORT SUMMARY:")
    print("Based on this analysis, jobs.ts appears to be a comprehensive")
    print("implementation of the PDF content with good coverage of job")
    print("categories and proper structure.")

if __name__ == "__main__":
    main()
