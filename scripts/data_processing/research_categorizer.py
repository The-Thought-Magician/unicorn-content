#!/usr/bin/env python3
"""
Research Data Categorizer
Organizes scraped research files into business categories for better management
"""

import os
import shutil
from pathlib import Path
from collections import defaultdict
import logging

class ResearchCategorizer:
    def __init__(self, source_dir="01-research-raw", target_dir="02-categorized-research"):
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)
        self.setup_logging()
        
        self.categories = {
            "business_startups": [
                "startups", "Entrepreneur", "EntrepreneurRideAlong"
            ],
            "ecommerce_dropship": [
                "ecommerce", "dropship"
            ],
            "saas_software": [
                "SaaS", "webdev", "devops"
            ],
            "freelancing_consulting": [
                "freelance", "consulting"
            ],
            "small_business": [
                "smallbusiness", "sweatystartup"
            ],
            "content_marketing": [
                "juststart", "marketing"
            ],
            "side_hustles": [
                "sidehustle", "passive"
            ],
            "digital_nomad": [
                "digitalnomad"
            ],
            "fintech_finance": [
                "fintech"
            ],
            "business_intelligence": [
                "BusinessIntelligence", "analytics", "datascience"
            ],
            "tech_sectors": [
                "HealthTech", "EdTech", "PropTech", "CleanTech", "biotech"
            ],
            "tech_careers": [
                "cscareerquestions", "cybersecurity"
            ],
            "ai_machine_learning": [
                "MachineLearning", "artificial"
            ],
            "business_growth": [
                "growmybusiness", "business"
            ],
            "technical_operations": [
                "scraping", "logs"
            ]
        }
        
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def get_subreddit_from_filename(self, filename):
        """Extract subreddit from filename pattern: YYYY-MM-DD_SUBREDDIT_title_category_enhanced.md"""
        parts = filename.split('_')
        if len(parts) >= 2:
            return parts[1]
        return "uncategorized"
        
    def find_category_for_subreddit(self, subreddit):
        """Find which category a subreddit belongs to"""
        for category, subreddits in self.categories.items():
            if subreddit in subreddits:
                return category
        return "other_business"
        
    def create_category_directories(self):
        """Create directories for all categories"""
        self.target_dir.mkdir(exist_ok=True)
        
        for category in self.categories.keys():
            category_dir = self.target_dir / category
            category_dir.mkdir(exist_ok=True)
            
        other_dir = self.target_dir / "other_business"
        other_dir.mkdir(exist_ok=True)
        
    def categorize_files(self):
        """Categorize all research files into appropriate directories"""
        if not self.source_dir.exists():
            self.logger.error(f"Source directory not found: {self.source_dir}")
            return False
            
        files = list(self.source_dir.glob("*_enhanced.md"))
        if not files:
            self.logger.error("No enhanced research files found")
            return False
            
        self.create_category_directories()
        
        categorization_stats = defaultdict(int)
        processed_count = 0
        
        for file in files:
            subreddit = self.get_subreddit_from_filename(file.name)
            category = self.find_category_for_subreddit(subreddit)
            
            target_category_dir = self.target_dir / category
            target_file_path = target_category_dir / file.name
            
            try:
                shutil.copy2(file, target_file_path)
                categorization_stats[category] += 1
                processed_count += 1
                
                if processed_count % 100 == 0:
                    self.logger.info(f"Processed {processed_count} files...")
                    
            except Exception as e:
                self.logger.error(f"Error copying {file.name}: {e}")
                
        self.generate_categorization_report(categorization_stats, processed_count)
        return True
        
    def generate_categorization_report(self, stats, total_processed):
        """Generate categorization report"""
        report_content = f"""# Research Categorization Report

## Summary
- **Total Files Processed**: {total_processed}
- **Categories Created**: {len(stats)}
- **Source Directory**: {self.source_dir}
- **Target Directory**: {self.target_dir}

## Files per Category

"""
        
        for category, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
            report_content += f"- **{category}**: {count} files\n"
            
        report_content += f"""

## Category Definitions

"""
        
        for category, subreddits in self.categories.items():
            report_content += f"- **{category}**: {', '.join(subreddits)}\n"
            
        report_file = self.target_dir / "categorization_report.md"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            self.logger.info(f"Categorization report saved: {report_file}")
        except Exception as e:
            self.logger.error(f"Error saving report: {e}")
            
        self.logger.info(f"✅ Categorization completed: {total_processed} files organized into {len(stats)} categories")
        
    def update_scraper_for_subreddit_folders(self):
        """Generate instructions for updating scraper"""
        instructions = """# Scraper Update Instructions

To organize future scraped data by subreddit, modify the reddit_scraper.py to:

1. Create subreddit-specific folders in 01-research-raw/
2. Save files in pattern: 01-research-raw/{subreddit}/YYYY-MM-DD_title_category_enhanced.md

## Implementation Example:
```python
# In reddit_scraper.py, modify save_enhanced_post method:
subreddit_dir = Path("01-research-raw") / post['subreddit']
subreddit_dir.mkdir(exist_ok=True)
filename = subreddit_dir / f"{post['date']}_{post['title']}_enhanced.md"
```

This will automatically organize new scraping by subreddit folders.
"""
        
        instructions_file = self.target_dir / "scraper_update_instructions.md"
        try:
            with open(instructions_file, 'w', encoding='utf-8') as f:
                f.write(instructions)
            self.logger.info(f"Scraper update instructions saved: {instructions_file}")
        except Exception as e:
            self.logger.error(f"Error saving instructions: {e}")

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Categorize research files into business categories')
    parser.add_argument('--source-dir', default='01-research-raw', help='Source research directory')
    parser.add_argument('--target-dir', default='02-categorized-research', help='Target categorized directory')
    
    args = parser.parse_args()
    
    categorizer = ResearchCategorizer(args.source_dir, args.target_dir)
    success = categorizer.categorize_files()
    categorizer.update_scraper_for_subreddit_folders()
    
    if success:
        print("🎉 Research categorization completed successfully!")
    else:
        print("❌ Research categorization failed")
        exit(1)

if __name__ == "__main__":
    main()