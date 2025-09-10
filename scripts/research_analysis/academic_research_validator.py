#!/usr/bin/env python3
# Academic Research Validator - main orchestrator

import time
from pathlib import Path
from datetime import datetime
import logging
from .academic_paper_search import AcademicPaperSearch
from .academic_report_generator import AcademicReportGenerator

class AcademicResearchValidator:
    def __init__(self, research_dir="01-research-raw", output_dir="07-academic-validated"):
        self.research_dir = Path(research_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.paper_search = AcademicPaperSearch()
        self.report_generator = AcademicReportGenerator(output_dir)
        
    def setup_logging(self):
        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def process_research_file(self, file_path):
        # Process single research file and validate with academic sources
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            keywords = self.paper_search.extract_business_keywords(content)
            if not keywords:
                return None
                
            validated_insights = self.paper_search.validate_insights_with_research(keywords)
            
            return {
                'filename': file_path.name,
                'keywords_identified': keywords,
                'academic_validation': validated_insights,
                'validation_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error processing {file_path}: {e}")
            return None
            
    def validate_research_directory(self, max_files=50):
        # Validate research files with academic sources
        files = list(self.research_dir.glob("*_enhanced.md"))
        
        if not files:
            self.logger.error("No research files found")
            return False
            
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
            report_path = self.report_generator.generate_validated_report(validation_results)
            self.logger.info(f"Academic validation completed: {len(validation_results)} files validated")
            return report_path
        else:
            self.logger.error("No validation results generated")
            return False

def main():
    # Main execution
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate research with academic papers')
    parser.add_argument('--research-dir', default='01-research-raw', help='Research directory')
    parser.add_argument('--output-dir', default='07-academic-validated', help='Output directory')
    parser.add_argument('--max-files', type=int, default=50, help='Maximum files to process')
    
    args = parser.parse_args()
    
    validator = AcademicResearchValidator(args.research_dir, args.output_dir)
    success = validator.validate_research_directory(args.max_files)
    
    if success:
        print("Academic validation completed successfully!")
        print(f"Report generated: {success}")
    else:
        print("Academic validation failed")
        exit(1)

if __name__ == "__main__":
    main()