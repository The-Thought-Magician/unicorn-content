#!/usr/bin/env python3
# Case Study Research Report Generator
# Processes categorized research through Gemini with academic integration

import os
import time
import random
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()

class CaseStudyGenerator:
    def __init__(self, categorized_dir="02-categorized-research", output_dir="08-case-studies"):
        self.categorized_dir = Path(categorized_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.setup_gemini()
        self.setup_academic_api()
        
    def retry_with_backoff(self, func, *args, max_retries=3, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                self.logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {wait_time:.1f}s...")
                time.sleep(wait_time)
        return None
        
        self.report_angles = [
            "market_opportunity_analysis",
            "competitive_landscape_study", 
            "customer_behavior_insights",
            "business_model_innovation"
        ]
        
    def setup_logging(self):
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def setup_gemini(self):
        # Initialize Gemini 2.5 Pro
        try:
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                self.logger.error("GEMINI_API_KEY not found")
                self.model = None
                return
                
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name='gemini-2.5-pro',
                generation_config={
                    "temperature": 0.4,
                    "top_p": 0.8,
                    "max_output_tokens": 8000,
                }
            )
            self.logger.info("Gemini 2.5 Pro initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
            
    def setup_academic_api(self):
        # Setup Semantic Scholar API
        self.semantic_scholar_base = "https://api.semanticscholar.org/graph/v1"
        
    def load_category_research(self, category_path: Path) -> str:
        # Load all research files from a category
        files = list(category_path.glob("*_enhanced.md"))
        combined_content = ""
        
        for file in files[:15]:  # Limit for processing efficiency
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    combined_content += f"\n\n--- {file.name} ---\n{content}"
            except Exception as e:
                self.logger.warning(f"Could not read {file}: {e}")
                
        return combined_content
        
    def search_academic_papers(self, query: str, limit: int = 3) -> List[Dict]:
        # Search academic papers for case study backing
        url = f"{self.semantic_scholar_base}/paper/search"
        params = {
            'query': query,
            'limit': limit,
            'fields': 'title,abstract,year,authors,citationCount,url'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json().get('data', [])
        except Exception as e:
            self.logger.error(f"Academic search failed: {e}")
            return []
            
    def generate_case_study_prompt(self, angle: str, category: str, research_data: str, academic_papers: List[Dict]) -> str:
        # Generate comprehensive case study prompt
        
        academic_context = ""
        if academic_papers:
            academic_context = "\n\nACADEMIC RESEARCH CONTEXT:\n"
            for paper in academic_papers:
                authors = ', '.join([a.get('name', '') for a in paper.get('authors', [])][:2])
                academic_context += f"- {paper.get('title', '')} ({paper.get('year', 'N/A')}) by {authors}\n"
                abstract = paper.get('abstract', '') or ''
                academic_context += f"  Abstract: {abstract[:200]}...\n"
                
        angle_definitions = {
            "market_opportunity_analysis": "market gaps, emerging opportunities, and untapped segments",
            "competitive_landscape_study": "competitor analysis, positioning strategies, and differentiation opportunities", 
            "customer_behavior_insights": "customer pain points, behavior patterns, and unmet needs",
            "business_model_innovation": "revenue models, operational efficiency, and scalability frameworks"
        }
        
        focus_area = angle_definitions.get(angle, "business analysis")
        
        return f"""# CASE STUDY RESEARCH ASSIGNMENT

## RESEARCH CONTEXT
I am conducting comprehensive business intelligence research on the {category} industry segment. Through extensive community analysis, I have collected substantial data requiring systematic analysis from the {angle.replace('_', ' ')} perspective.

## RESEARCH DATA TO ANALYZE
{research_data[:35000]}

{academic_context}

## CASE STUDY REQUIREMENTS

Write this as a first-person case study report focusing on: {focus_area}

**Structure:**

**1. EXECUTIVE SUMMARY (300 words)**
- My key findings and discoveries
- Primary insights uncovered through research
- Strategic recommendations based on analysis

**2. RESEARCH METHODOLOGY (200 words)**
- My data collection approach
- Analysis methods I employed
- Research limitations and scope

**3. KEY FINDINGS (500 words)**
- Present findings as my direct observations
- Include specific examples from the data
- Focus on {focus_area}

**4. MARKET IMPLICATIONS (300 words)**
- Business opportunities I identified
- Strategic implications for market participants

**5. ACTIONABLE RECOMMENDATIONS (300 words)**
- Specific strategies I recommend
- Implementation priorities
- Success metrics

## WRITING STYLE
- First-person perspective ("In my analysis...", "I discovered...", "My research revealed...")
- Professional case study tone
- Evidence-based conclusions only
- Specific examples from research data

Generate a comprehensive case study report that demonstrates analytical thinking and provides actionable business intelligence."""

    def generate_case_study_report(self, angle: str, category: str) -> Optional[str]:
        # Generate comprehensive case study report for specific angle and category
        if not self.model:
            self.logger.error("Gemini model not available")
            return None
            
        category_path = self.categorized_dir / category
        if not category_path.exists():
            self.logger.error(f"Category not found: {category}")
            return None
            
        self.logger.info(f"Generating case study: {angle} for {category}")
        
        research_data = self.load_category_research(category_path)
        if not research_data:
            self.logger.warning(f"No research data found for {category}, skipping...")
            return None
            
        # Get academic backing
        search_query = f"{category.replace('_', ' ')} {angle.replace('_', ' ')} business strategy"
        academic_papers = self.search_academic_papers(search_query)
        time.sleep(1)  # Rate limiting
        
        prompt = self.generate_case_study_prompt(angle, category, research_data, academic_papers)
        
        try:
            return self.retry_with_backoff(lambda: self.model.generate_content(prompt).text)
        except Exception as e:
            self.logger.error(f"Error generating report: {e}")
            return None
            
    def save_case_study_report(self, report_content: str, angle: str, category: str) -> str:
        # Save case study report to file
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"case_study_{category}_{angle}_{timestamp}.md"
        file_path = self.output_dir / filename
        
        report_header = f"""# Case Study: {category.replace('_', ' ').title()} - {angle.replace('_', ' ').title()}

**Research Date**: {datetime.now().strftime('%Y-%m-%d')}  
**Researcher**: Primary Business Intelligence Analyst  
**Category**: {category}  
**Analysis Angle**: {angle.replace('_', ' ').title()}  

---

{report_content}

---

## Research Credentials
- **Data Sources**: Community discussions, market observations, industry insights
- **Academic Validation**: Semantic Scholar peer-reviewed research
- **Analysis Period**: {datetime.now().strftime('%B %Y')}

*This case study represents original research conducted through systematic analysis of community-driven business intelligence data.*
"""
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(report_header)
            self.logger.info(f"Case study saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error saving report: {e}")
            return ""
            
    def generate_category_reports(self, selected_categories: Optional[List[str]] = None) -> Dict[str, List[str]]:
        # Generate case studies for selected categories
        if not self.categorized_dir.exists():
            self.logger.error(f"Categorized directory not found: {self.categorized_dir}")
            return {}
            
        categories = [d.name for d in self.categorized_dir.iterdir() if d.is_dir()]
        categories = [cat for cat in categories if not cat.startswith('.')]
        
        if selected_categories:
            categories = [cat for cat in categories if cat in selected_categories]
            
        results = {}
        total_reports = len(categories) * len(self.report_angles)
        current_report = 0
        
        self.logger.info(f"Generating {total_reports} case study reports...")
        
        for category in categories:
            results[category] = []
            
            for angle in self.report_angles:
                current_report += 1
                self.logger.info(f"Progress: {current_report}/{total_reports} - {category}/{angle}")
                
                report_content = self.generate_case_study_report(angle, category)
                if report_content:
                    file_path = self.save_case_study_report(report_content, angle, category)
                    if file_path:
                        results[category].append(file_path)
                        
                time.sleep(4 + random.uniform(0, 2))
                
        return results

def main():
    # Main execution
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate case study research reports')
    parser.add_argument('--categorized-dir', default='02-categorized-research', help='Categorized research directory')
    parser.add_argument('--output-dir', default='08-case-studies', help='Output directory')
    parser.add_argument('--categories', nargs='+', help='Specific categories to process')
    
    args = parser.parse_args()
    
    generator = CaseStudyGenerator(args.categorized_dir, args.output_dir)
    results = generator.generate_category_reports(args.categories)
    
    total_reports = sum(len(reports) for reports in results.values())
    
    if total_reports > 0:
        print(f"Generated {total_reports} case study reports!")
        for category, reports in results.items():
            print(f"  {category}: {len(reports)} reports")
    else:
        print("No case study reports generated")
        exit(1)

if __name__ == "__main__":
    main()