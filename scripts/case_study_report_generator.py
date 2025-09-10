#!/usr/bin/env python3
"""
Case Study Research Report Generator
Processes categorized research through Gemini with academic integration
Generates first-person case study reports across multiple business angles
"""

import time
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()

class CaseStudyReportGenerator:
    def __init__(self, categorized_dir="02-categorized-research", output_dir="08-case-studies"):
        self.categorized_dir = Path(categorized_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.setup_gemini()
        self.setup_academic_api()
        
        self.report_angles = [
            "market_opportunity_analysis",
            "competitive_landscape_study", 
            "customer_behavior_insights",
            "business_model_innovation",
            "technology_adoption_trends",
            "revenue_optimization_strategies"
        ]
        
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def setup_gemini(self):
        """Initialize Gemini 2.5 Pro"""
        try:
            import os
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
            self.logger.info("✅ Gemini 2.5 Pro initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
            
    def setup_academic_api(self):
        """Setup Semantic Scholar API"""
        self.semantic_scholar_base = "https://api.semanticscholar.org/graph/v1"
        
    def load_category_research(self, category_path: Path) -> str:
        """Load all research files from a category"""
        files = list(category_path.glob("*_enhanced.md"))
        combined_content = ""
        
        for file in files[:20]:  # Limit for processing efficiency
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    combined_content += f"\n\n--- {file.name} ---\n{content}"
            except Exception as e:
                self.logger.warning(f"Could not read {file}: {e}")
                
        return combined_content
        
    def search_academic_papers(self, query: str, limit: int = 3) -> List[Dict]:
        """Search academic papers for case study backing"""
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
        """Generate comprehensive case study prompt"""
        
        academic_context = ""
        if academic_papers:
            academic_context = "\n\nACADEMIC RESEARCH CONTEXT:\n"
            for paper in academic_papers:
                authors = ', '.join([a.get('name', '') for a in paper.get('authors', [])][:2])
                academic_context += f"- {paper.get('title', '')} ({paper.get('year', 'N/A')}) by {authors}\n"
                academic_context += f"  Abstract: {paper.get('abstract', '')[:200]}...\n"
                
        angle_focus = {
            "market_opportunity_analysis": {
                "focus": "market gaps, emerging opportunities, and untapped segments",
                "methodology": "trend analysis, competitor gap identification, and market sizing"
            },
            "competitive_landscape_study": {
                "focus": "competitor analysis, positioning strategies, and differentiation opportunities", 
                "methodology": "competitive benchmarking, SWOT analysis, and strategic positioning"
            },
            "customer_behavior_insights": {
                "focus": "customer pain points, behavior patterns, and unmet needs",
                "methodology": "user research synthesis, journey mapping, and needs assessment"
            },
            "business_model_innovation": {
                "focus": "revenue models, operational efficiency, and scalability frameworks",
                "methodology": "business model canvas analysis and innovation frameworks"
            },
            "technology_adoption_trends": {
                "focus": "emerging technologies, adoption patterns, and digital transformation",
                "methodology": "technology trend analysis and adoption lifecycle assessment"
            },
            "revenue_optimization_strategies": {
                "focus": "pricing strategies, monetization methods, and growth levers",
                "methodology": "revenue analysis, pricing optimization, and growth strategy development"
            }
        }
        
        current_angle = angle_focus.get(angle, angle_focus["market_opportunity_analysis"])
        
        return f"""# CASE STUDY RESEARCH ASSIGNMENT

## RESEARCH CONTEXT
I am conducting comprehensive business intelligence research on the {category} industry segment. Through extensive community analysis and market observation, I have collected substantial data that requires systematic analysis from the {angle.replace('_', ' ')} perspective.

## RESEARCH DATA TO ANALYZE
{research_data}

{academic_context}

## CASE STUDY REQUIREMENTS

### Research Methodology
As the primary researcher, I employed {current_angle['methodology']} to examine {current_angle['focus']} within the {category} sector.

### Analysis Framework
Write this as a first-person case study report with the following structure:

**1. EXECUTIVE SUMMARY (300 words)**
- My key findings and discoveries
- Primary insights uncovered through research
- Strategic recommendations based on analysis

**2. RESEARCH METHODOLOGY (200 words)**
- My data collection approach
- Analysis methods I employed
- Research limitations and scope

**3. KEY FINDINGS (500 words)**
Focus specifically on: {current_angle['focus']}
- Present findings as my direct observations
- Include specific examples from the data
- Quantify insights where possible

**4. MARKET IMPLICATIONS (300 words)**
- Business opportunities I identified
- Risks and challenges discovered
- Strategic implications for market participants

**5. ACADEMIC VALIDATION (200 words)**
- How my findings align with academic research
- Scholarly support for key insights
- Research-backed recommendations

**6. ACTIONABLE RECOMMENDATIONS (300 words)**
- Specific strategies I recommend
- Implementation priorities
- Success metrics and KPIs

**7. FUTURE RESEARCH DIRECTIONS (150 words)**
- Areas requiring deeper investigation  
- Next steps in my research agenda
- Emerging questions to explore

## WRITING STYLE REQUIREMENTS
- First-person perspective throughout ("In my analysis...", "I discovered...", "My research revealed...")
- Professional case study tone
- Evidence-based conclusions only
- Specific examples from the research data
- Clear, actionable insights

## QUALITY STANDARDS
- Research-grade academic quality
- Professional consulting report standard  
- Comprehensive yet concise analysis
- Implementable strategic guidance

Generate a comprehensive case study report that demonstrates deep analytical thinking and provides actionable business intelligence insights."""

    def generate_case_study_report(self, angle: str, category: str) -> Optional[str]:
        """Generate comprehensive case study report for specific angle and category"""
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
            self.logger.error(f"No research data found for {category}")
            return None
            
        # Get academic backing
        search_query = f"{category.replace('_', ' ')} {angle.replace('_', ' ')} business strategy"
        academic_papers = self.search_academic_papers(search_query)
        time.sleep(1)  # Rate limiting
        
        prompt = self.generate_case_study_prompt(angle, category, research_data[:40000], academic_papers)
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error generating report: {e}")
            return None
            
    def save_case_study_report(self, report_content: str, angle: str, category: str) -> str:
        """Save case study report to file"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"case_study_{category}_{angle}_{timestamp}.md"
        file_path = self.output_dir / filename
        
        report_header = f"""# Case Study: {category.replace('_', ' ').title()} - {angle.replace('_', ' ').title()}

**Research Date**: {datetime.now().strftime('%Y-%m-%d')}  
**Researcher**: Primary Business Intelligence Analyst  
**Methodology**: Community Intelligence Analysis with Academic Validation  
**Category**: {category}  
**Analysis Angle**: {angle.replace('_', ' ').title()}  

---

{report_content}

---

## Research Credentials
- **Data Sources**: Community discussions, market observations, industry insights
- **Academic Validation**: Semantic Scholar peer-reviewed research
- **Analysis Period**: {datetime.now().strftime('%B %Y')}
- **Research Standard**: Professional consulting methodology

*This case study represents original research conducted through systematic analysis of community-driven business intelligence data, validated against academic literature.*
"""
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(report_header)
            self.logger.info(f"Case study saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error saving report: {e}")
            return ""
            
    def generate_all_case_studies(self, selected_categories: Optional[List[str]] = None) -> Dict[str, List[str]]:
        """Generate case studies for all angles and categories"""
        if not self.categorized_dir.exists():
            self.logger.error(f"Categorized directory not found: {self.categorized_dir}")
            return {}
            
        categories = [d.name for d in self.categorized_dir.iterdir() if d.is_dir()]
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
                        
                time.sleep(3)  # Rate limiting
                
        return results

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate case study research reports')
    parser.add_argument('--categorized-dir', default='02-categorized-research', help='Categorized research directory')
    parser.add_argument('--output-dir', default='08-case-studies', help='Output directory')
    parser.add_argument('--categories', nargs='+', help='Specific categories to process')
    
    args = parser.parse_args()
    
    generator = CaseStudyReportGenerator(args.categorized_dir, args.output_dir)
    results = generator.generate_all_case_studies(args.categories)
    
    total_reports = sum(len(reports) for reports in results.values())
    
    if total_reports > 0:
        print(f"🎉 Generated {total_reports} case study reports!")
        for category, reports in results.items():
            print(f"  📂 {category}: {len(reports)} reports")
    else:
        print("❌ No case study reports generated")
        exit(1)

if __name__ == "__main__":
    main()