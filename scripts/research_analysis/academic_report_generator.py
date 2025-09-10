#!/usr/bin/env python3
# Report generation functionality for academic validation

from pathlib import Path
from datetime import datetime
import logging

class AcademicReportGenerator:
    def __init__(self, output_dir="07-academic-validated"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
    def generate_validated_report(self, validation_results):
        # Generate comprehensive academic validation report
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
                    authors = ', '.join(paper['authors'][:3])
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
        # Calculate average citations across all papers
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
        # Calculate percentage of business concepts with academic backing
        concepts_with_backing = sum(
            len(result['academic_validation']) for result in results if result
        )
        total_concepts = sum(
            len(result['keywords_identified']) for result in results if result
        )
        
        return (concepts_with_backing / total_concepts * 100) if total_concepts > 0 else 0
        
    def get_research_timespan(self, results):
        # Get timespan of academic research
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
