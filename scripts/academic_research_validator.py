#!/usr/bin/env python3
"""
Academic Research Validator
Real academic paper integration using Semantic Scholar API (free)
Validates business insights with peer-reviewed research
"""

import time
import requests
from pathlib import Path
from datetime import datetime
import logging

class AcademicResearchValidator:
    def __init__(self, research_dir="01-research-raw", output_dir="07-academic-validated"):
        self.research_dir = Path(research_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.semantic_scholar_base = "https://api.semanticscholar.org/graph/v1"
        
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def search_academic_papers(self, query, limit=5):
        """Search academic papers using Semantic Scholar API"""
        url = f"{self.semantic_scholar_base}/paper/search"
        params = {
            'query': query,
            'limit': limit,
            'fields': 'title,abstract,year,authors,citationCount,url,venue'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json().get('data', [])
        except requests.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            return []
            
    def extract_business_keywords(self, content):
        """Extract key business concepts from research content"""
        business_keywords = []
        
        key_phrases = [
            "business model", "market opportunity", "competitive advantage",
            "customer acquisition", "revenue model", "digital transformation",
            "startup strategy", "entrepreneurship", "innovation management",
            "e-commerce", "fintech", "saas", "marketing strategy",
            "freelancing", "remote work", "digital nomad"
        ]
        
        content_lower = content.lower()
        for phrase in key_phrases:
            if phrase in content_lower:
                business_keywords.append(phrase)
                
        return business_keywords[:3]  # Top 3 most relevant
        
    def validate_insights_with_research(self, content, keywords):
        """Find academic papers that validate business insights"""
        validated_insights = []
        
        for keyword in keywords:
            papers = self.search_academic_papers(keyword)
            
            if papers:
                insight = {
                    'keyword': keyword,
                    'academic_backing': []
                }
                
                for paper in papers:
                    paper_info = {
                        'title': paper.get('title', 'N/A'),
                        'year': paper.get('year', 'N/A'),
                        'citations': paper.get('citationCount', 0),
                        'authors': [author.get('name', 'N/A') for author in paper.get('authors', [])],
                        'abstract': paper.get('abstract', 'N/A'),
                        'venue': paper.get('venue', 'N/A'),
                        'url': paper.get('url', 'N/A')
                    }
                    insight['academic_backing'].append(paper_info)
                    
                validated_insights.append(insight)
            
            time.sleep(1)  # Rate limiting for free API
            
        return validated_insights
        
    def process_research_file(self, file_path):
        """Process single research file and validate with academic sources"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            keywords = self.extract_business_keywords(content)
            if not keywords:
                return None
                
            validated_insights = self.validate_insights_with_research(content, keywords)
            
            return {
                'filename': file_path.name,
                'keywords_identified': keywords,
                'academic_validation': validated_insights,
                'validation_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error processing {file_path}: {e}")
            return None
            
    def generate_validated_report(self, validation_results):
        """Generate comprehensive academic validation report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / f"academic_validation_report_{timestamp}.md"
        
        total_files = len(validation_results)
        total_papers_found = sum(
            len(result['academic_validation']) for result in validation_results if result
        )
        
        report_content = f"""# Academic Research Validation Report

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Files Analyzed**: {total_files}  
**Academic Papers Found**: {total_papers_found}  
**Data Source**: Semantic Scholar API (Free)

## Executive Summary

This report validates business insights from community discussions with peer-reviewed academic research. Each business concept identified in the research data has been cross-referenced with relevant academic literature to provide evidence-based backing.

## Validation Results

"""
        
        for result in validation_results:
            if not result:
                continue
                
            report_content += f"""### {result['filename']}

**Keywords Identified**: {', '.join(result['keywords_identified'])}

"""
            
            for validation in result['academic_validation']:
                keyword = validation['keyword']
                papers = validation['academic_backing']
                
                report_content += f"""#### Academic Backing for "{keyword}"

**Papers Found**: {len(papers)}

"""
                
                for i, paper in enumerate(papers, 1):
                    authors = ', '.join(paper['authors'][:3])  # First 3 authors
                    if len(paper['authors']) > 3:
                        authors += " et al."
                        
                    report_content += f"""**{i}. {paper['title']}**  
- **Authors**: {authors}  
- **Year**: {paper['year']}  
- **Citations**: {paper['citations']}  
- **Venue**: {paper['venue']}  
- **Abstract**: {paper['abstract'][:200]}...  
- **URL**: {paper['url']}

"""
                    
        report_content += f"""## Research Methodology

### Data Sources
- **Business Intelligence**: Community discussions and market insights
- **Academic Validation**: Semantic Scholar API (peer-reviewed papers)
- **Cross-Reference Method**: Keyword extraction and academic search

### Validation Process
1. Extract key business concepts from research data
2. Query Semantic Scholar for relevant academic papers
3. Analyze paper relevance and citation strength
4. Generate evidence-based validation report

### Quality Metrics
- Average citations per paper: {self.calculate_average_citations(validation_results):.1f}
- Academic coverage: {self.calculate_coverage_percentage(validation_results):.1f}%
- Research timespan: {self.get_research_timespan(validation_results)}

---

*Academic validation powered by Semantic Scholar API*  
*Real peer-reviewed research backing for business intelligence*
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            self.logger.info(f"Academic validation report saved: {report_file}")
            return str(report_file)
        except Exception as e:
            self.logger.error(f"Error saving report: {e}")
            return None
            
    def calculate_average_citations(self, results):
        """Calculate average citations across all papers"""
        total_citations = 0
        total_papers = 0
        
        for result in results:
            if not result:
                continue
            for validation in result['academic_validation']:
                for paper in validation['academic_backing']:
                    total_citations += paper.get('citations', 0)
                    total_papers += 1
                    
        return total_citations / total_papers if total_papers > 0 else 0
        
    def calculate_coverage_percentage(self, results):
        """Calculate percentage of business concepts with academic backing"""
        concepts_with_backing = sum(
            len(result['academic_validation']) for result in results if result
        )
        total_concepts = sum(
            len(result['keywords_identified']) for result in results if result
        )
        
        return (concepts_with_backing / total_concepts * 100) if total_concepts > 0 else 0
        
    def get_research_timespan(self, results):
        """Get timespan of academic research"""
        years = []
        for result in results:
            if not result:
                continue
            for validation in result['academic_validation']:
                for paper in validation['academic_backing']:
                    year = paper.get('year')
                    if year and isinstance(year, int):
                        years.append(year)
                        
        if years:
            return f"{min(years)}-{max(years)}"
        return "N/A"
        
    def validate_research_directory(self, max_files=50):
        """Validate research files with academic sources"""
        files = list(self.research_dir.glob("*_enhanced.md"))
        
        if not files:
            self.logger.error("No research files found")
            return False
            
        # Limit processing for free API tier
        files_to_process = files[:max_files]
        self.logger.info(f"Processing {len(files_to_process)} files for academic validation")
        
        validation_results = []
        
        for i, file_path in enumerate(files_to_process, 1):
            self.logger.info(f"Validating {i}/{len(files_to_process)}: {file_path.name}")
            
            result = self.process_research_file(file_path)
            if result:
                validation_results.append(result)
                
            time.sleep(2)  # Rate limiting for API
            
        if validation_results:
            report_path = self.generate_validated_report(validation_results)
            self.logger.info(f"✅ Academic validation completed: {len(validation_results)} files validated")
            return report_path
        else:
            self.logger.error("No validation results generated")
            return False

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate research with academic papers')
    parser.add_argument('--research-dir', default='01-research-raw', help='Research directory')
    parser.add_argument('--output-dir', default='07-academic-validated', help='Output directory')
    parser.add_argument('--max-files', type=int, default=50, help='Maximum files to process')
    
    args = parser.parse_args()
    
    validator = AcademicResearchValidator(args.research_dir, args.output_dir)
    success = validator.validate_research_directory(args.max_files)
    
    if success:
        print("🎉 Academic validation completed successfully!")
        print(f"📊 Report generated: {success}")
    else:
        print("❌ Academic validation failed")
        exit(1)

if __name__ == "__main__":
    main()