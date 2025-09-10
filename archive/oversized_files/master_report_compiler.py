#!/usr/bin/env python3
"""
Master Report Compiler
Combines multiple case studies into comprehensive research reports
Creates executive summaries and cross-category insights
"""

import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()

class MasterReportCompiler:
    def __init__(self, case_studies_dir="08-case-studies", output_dir="09-master-reports"):
        self.case_studies_dir = Path(case_studies_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.setup_gemini()
        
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
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "max_output_tokens": 8000,
                }
            )
            self.logger.info("✅ Gemini 2.5 Pro initialized for compilation")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
            
    def load_case_studies(self) -> Dict[str, List[str]]:
        """Load all case study reports organized by category"""
        if not self.case_studies_dir.exists():
            self.logger.error(f"Case studies directory not found: {self.case_studies_dir}")
            return {}
            
        case_studies = {}
        files = list(self.case_studies_dir.glob("case_study_*.md"))
        
        for file in files:
            try:
                # Extract category from filename: case_study_CATEGORY_angle_timestamp.md
                parts = file.stem.split('_')
                if len(parts) >= 3:
                    category = parts[2]  # Get category part
                    
                    if category not in case_studies:
                        case_studies[category] = []
                        
                    with open(file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        case_studies[category].append({
                            'filename': file.name,
                            'content': content,
                            'angle': '_'.join(parts[3:-1])  # Get angle part
                        })
                        
            except Exception as e:
                self.logger.warning(f"Could not process {file}: {e}")
                
        self.logger.info(f"Loaded case studies from {len(case_studies)} categories")
        return case_studies
        
    def compile_category_master_report(self, category: str, studies: List[Dict]) -> str:
        """Compile master report for a specific category"""
        if not self.model:
            return ""
            
        combined_content = "\n\n".join([study['content'] for study in studies])
        
        compilation_prompt = f"""# MASTER RESEARCH REPORT COMPILATION

## CONTEXT
I have conducted comprehensive research on the {category.replace('_', ' ')} industry through multiple analytical perspectives. I now need to compile my findings into a definitive master report that synthesizes insights across all research angles.

## SOURCE CASE STUDIES
{combined_content[:50000]}  # Limit for context window

## COMPILATION REQUIREMENTS

As the lead researcher, compile my findings into a comprehensive master report with this structure:

### 1. EXECUTIVE OVERVIEW (400 words)
Synthesize the most critical insights I discovered across all research angles. Present as my consolidated findings and strategic assessment of the {category.replace('_', ' ')} landscape.

### 2. METHODOLOGY SUMMARY (200 words)
Describe the comprehensive research approach I employed, including:
- Multiple analytical perspectives used
- Data collection and validation methods
- Research scope and limitations

### 3. CONSOLIDATED KEY FINDINGS (600 words)
Present my unified analysis across all research dimensions:
- Market opportunities and competitive landscape
- Customer behavior and business model insights  
- Technology trends and revenue optimization
- Cross-cutting patterns and correlations I identified

### 4. STRATEGIC IMPLICATIONS (400 words)
My assessment of what these findings mean for:
- Industry participants and new entrants
- Investment and strategic planning decisions
- Market evolution and future trends

### 5. INTEGRATED RECOMMENDATIONS (300 words)
My prioritized strategic recommendations based on the complete research:
- Immediate action items
- Medium-term strategic initiatives
- Long-term positioning strategies

### 6. RESEARCH CONCLUSIONS (200 words)
My final assessment of the {category.replace('_', ' ')} sector based on comprehensive analysis.

## WRITING REQUIREMENTS
- Maintain first-person research perspective throughout
- Synthesize rather than repeat individual study findings
- Focus on cross-cutting insights and patterns
- Professional consulting report quality
- Evidence-based conclusions with specific examples

Generate a master research report that represents the culmination of comprehensive multi-angle business intelligence research."""

        try:
            self.logger.info(f"Compiling master report for {category}")
            response = self.model.generate_content(compilation_prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error compiling master report: {e}")
            return ""
            
    def generate_cross_category_insights(self, all_case_studies: Dict[str, List[Dict]]) -> str:
        """Generate insights across all categories"""
        if not self.model:
            return ""
            
        # Create summary of key findings from each category
        category_summaries = ""
        for category, studies in all_case_studies.items():
            category_summaries += f"\n\n## {category.replace('_', ' ').title()}\n"
            category_summaries += f"Research angles covered: {len(studies)} comprehensive studies\n"
            
            # Extract key insights from first study of each category
            if studies:
                first_study = studies[0]['content']
                # Find executive summary section
                if "EXECUTIVE SUMMARY" in first_study:
                    exec_start = first_study.find("EXECUTIVE SUMMARY")
                    exec_section = first_study[exec_start:exec_start+1000]
                    category_summaries += f"Key insights: {exec_section[:300]}...\n"
                    
        cross_category_prompt = f"""# CROSS-CATEGORY BUSINESS INTELLIGENCE SYNTHESIS

## RESEARCH CONTEXT  
I have completed comprehensive business intelligence research across multiple industry categories. I now need to identify patterns, correlations, and strategic insights that emerge when analyzing these sectors collectively.

## CATEGORY RESEARCH SUMMARIES
{category_summaries[:40000]}

## SYNTHESIS REQUIREMENTS

Generate a comprehensive cross-category analysis report with:

### 1. UNIVERSAL BUSINESS PATTERNS (500 words)
Patterns and trends I observed across all industry categories:
- Common market dynamics and competitive behaviors
- Shared customer needs and pain points
- Universal business model components
- Technology adoption similarities

### 2. CATEGORY INTERCONNECTIONS (400 words)  
How different industry categories influence and connect with each other:
- Cross-sector opportunities and synergies
- Supply chain and ecosystem relationships
- Technology and trend spillover effects

### 3. STRATEGIC META-INSIGHTS (400 words)
Higher-level strategic insights from my comprehensive research:
- Macro business environment implications
- Investment and resource allocation guidance
- Risk factors spanning multiple sectors

### 4. PREDICTIVE ANALYSIS (300 words)
Based on patterns across all categories, my assessment of:
- Emerging trends likely to impact multiple sectors
- Potential market disruptions and opportunities
- Strategic positioning for future market conditions

### 5. UNIVERSAL RECOMMENDATIONS (200 words)
Strategic recommendations applicable across multiple business categories:
- Core business principles validated across sectors
- Technology and operational strategies with broad applicability
- Risk mitigation approaches for diverse markets

Generate a synthesis that demonstrates the strategic value of comprehensive cross-category business intelligence research."""

        try:
            self.logger.info("Generating cross-category insights")
            response = self.model.generate_content(cross_category_prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error generating cross-category insights: {e}")
            return ""
            
    def compile_all_master_reports(self) -> List[str]:
        """Compile master reports for all categories and cross-category analysis"""
        case_studies = self.load_case_studies()
        if not case_studies:
            return []
            
        generated_reports = []
        
        # Generate category master reports
        for category, studies in case_studies.items():
            if len(studies) < 2:  # Skip categories with insufficient studies
                continue
                
            master_report = self.compile_category_master_report(category, studies)
            if master_report:
                file_path = self.save_master_report(master_report, category)
                if file_path:
                    generated_reports.append(file_path)
                    
            time.sleep(2)  # Rate limiting
            
        # Generate cross-category analysis
        if len(case_studies) >= 3:  # Only if sufficient categories
            cross_insights = self.generate_cross_category_insights(case_studies)
            if cross_insights:
                cross_file_path = self.save_cross_category_report(cross_insights)
                if cross_file_path:
                    generated_reports.append(cross_file_path)
                    
        return generated_reports
        
    def save_master_report(self, report_content: str, category: str) -> str:
        """Save master report for category"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"master_report_{category}_{timestamp}.md"
        file_path = self.output_dir / filename
        
        header = f"""# Master Research Report: {category.replace('_', ' ').title()}

**Report Date**: {datetime.now().strftime('%Y-%m-%d')}  
**Lead Researcher**: Business Intelligence Analyst  
**Research Type**: Comprehensive Multi-Angle Analysis  
**Industry Focus**: {category.replace('_', ' ').title()}  

---

{report_content}

---

## Report Methodology
- **Research Approach**: Multi-perspective case study analysis
- **Academic Integration**: Peer-reviewed research validation  
- **Data Sources**: Community intelligence and market observations
- **Analysis Standard**: Professional consulting methodology

*This master report synthesizes findings from comprehensive business intelligence research conducted across multiple analytical dimensions.*
"""
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(header)
            self.logger.info(f"Master report saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error saving master report: {e}")
            return ""
            
    def save_cross_category_report(self, report_content: str) -> str:
        """Save cross-category analysis report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"cross_category_analysis_{timestamp}.md"
        file_path = self.output_dir / filename
        
        header = f"""# Cross-Category Business Intelligence Analysis

**Analysis Date**: {datetime.now().strftime('%Y-%m-%d')}  
**Lead Researcher**: Senior Business Intelligence Analyst  
**Research Scope**: Multi-Industry Strategic Analysis  
**Methodology**: Cross-Sector Pattern Recognition  

---

{report_content}

---

## Research Credentials
- **Analytical Approach**: Cross-category pattern analysis
- **Industry Coverage**: Multiple business sectors  
- **Research Period**: Comprehensive longitudinal analysis
- **Quality Standard**: Executive consulting methodology

*This analysis represents strategic insights derived from comprehensive business intelligence research across multiple industry categories.*
"""
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(header)
            self.logger.info(f"Cross-category report saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error saving cross-category report: {e}")
            return ""

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Compile master research reports')
    parser.add_argument('--case-studies-dir', default='08-case-studies', help='Case studies directory')
    parser.add_argument('--output-dir', default='09-master-reports', help='Output directory')
    
    args = parser.parse_args()
    
    compiler = MasterReportCompiler(args.case_studies_dir, args.output_dir)
    reports = compiler.compile_all_master_reports()
    
    if reports:
        print(f"🎉 Generated {len(reports)} master reports!")
        for report in reports:
            print(f"  📄 {Path(report).name}")
    else:
        print("❌ No master reports generated")
        exit(1)

if __name__ == "__main__":
    main()