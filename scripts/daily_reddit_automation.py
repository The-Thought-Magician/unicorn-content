#!/usr/bin/env python3
"""
Daily Reddit Automation Script
Orchestrates the complete data collection and processing workflow
Follows CLAUDE.md specifications for automated content research
"""

import os
import sys
import time
import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
import logging

# Add scripts directory to path
sys.path.append(str(Path(__file__).parent))

# Import our scraping modules
try:
    from reddit_rss_scraper import RedditRSScraper
    from reddit_praw_scraper import RedditPRAWScraper
    from reddit_web_scraper import RedditWebScraper
    from reddit_enhanced_scraper import EnhancedRedditScraper
    from data_processor import RedditDataProcessor
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all scraper scripts are in the same directory")
    sys.exit(1)

class DailyRedditAutomation:
    def __init__(self, output_dir="01-research-raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self.setup_logging()
        
        # Initialize scrapers
        self.rss_scraper = RedditRSScraper(output_dir)
        self.praw_scraper = RedditPRAWScraper(output_dir)
        self.web_scraper = RedditWebScraper(output_dir)
        self.enhanced_scraper = EnhancedRedditScraper(output_dir)
        self.processor = RedditDataProcessor()
        
        # Results tracking
        self.session_results = {
            'start_time': datetime.now(),
            'rss_posts': 0,
            'api_posts': 0,
            'web_posts': 0,
            'enhanced_posts': 0,
            'total_new_posts': 0,
            'user_stories_generated': 0,
            'errors': [],
            'success': True
        }
    
    def setup_logging(self):
        """Setup logging for automation runs"""
        log_dir = self.output_dir / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f"automation_{datetime.now().strftime('%Y-%m-%d')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def check_prerequisites(self) -> Dict[str, bool]:
        """Check what scraping methods are available"""
        status = {
            'rss': True,  # RSS is always available
            'praw': False,
            'web': True,  # Web scraping is always available as fallback
            'dependencies': True
        }
        
        # Check PRAW credentials
        if os.getenv('REDDIT_CLIENT_ID') and os.getenv('REDDIT_CLIENT_SECRET'):
            try:
                # Test PRAW connection
                if self.praw_scraper.reddit:
                    status['praw'] = True
            except Exception as e:
                self.logger.warning(f"PRAW not available: {e}")
        
        # Check required Python packages
        required_packages = ['requests', 'beautifulsoup4', 'feedparser']
        try:
            import requests, bs4, feedparser
        except ImportError as e:
            status['dependencies'] = False
            self.logger.error(f"Missing dependencies: {e}")
        
        return status
    
    def run_rss_collection(self) -> int:
        """Run RSS feed collection"""
        self.logger.info("🔄 Starting RSS feed collection...")
        
        try:
            posts_collected = self.rss_scraper.scrape_all_subreddits()
            self.session_results['rss_posts'] = posts_collected
            self.logger.info(f"✅ RSS collection completed: {posts_collected} posts")
            return posts_collected
        except Exception as e:
            error_msg = f"RSS collection failed: {e}"
            self.logger.error(error_msg)
            self.session_results['errors'].append(error_msg)
            return 0
    
    def run_api_collection(self) -> int:
        """Run Reddit API collection if available"""
        if not self.praw_scraper.reddit:
            self.logger.info("⏭️  Skipping API collection (PRAW not configured)")
            return 0
        
        self.logger.info("🔄 Starting Reddit API collection...")
        
        try:
            posts_collected = self.praw_scraper.scrape_all_subreddits_enhanced(posts_per_subreddit=15)
            self.session_results['api_posts'] = posts_collected
            self.logger.info(f"✅ API collection completed: {posts_collected} posts")
            return posts_collected
        except Exception as e:
            error_msg = f"API collection failed: {e}"
            self.logger.error(error_msg)
            self.session_results['errors'].append(error_msg)
            return 0
    
    def run_web_collection(self, fallback_only: bool = True) -> int:
        """Run web scraping collection"""
        if fallback_only and (self.session_results['rss_posts'] > 0 or self.session_results['api_posts'] > 0):
            self.logger.info("⏭️  Skipping web scraping (other methods successful)")
            return 0
        
        self.logger.info("🔄 Starting web scraping collection...")
        
        try:
            posts_collected = self.web_scraper.scrape_all_subreddits(posts_per_subreddit=10)
            self.session_results['web_posts'] = posts_collected
            self.logger.info(f"✅ Web scraping completed: {posts_collected} posts")
            return posts_collected
        except Exception as e:
            error_msg = f"Web scraping failed: {e}"
            self.logger.error(error_msg)
            self.session_results['errors'].append(error_msg)
            return 0
    
    def run_enhanced_collection(self, posts_per_subreddit: int = 15) -> int:
        """Run enhanced collection with full metadata and comments"""
        self.logger.info("🔄 Starting enhanced collection with full metadata...")
        
        try:
            posts_collected = self.enhanced_scraper.scrape_all_subreddits_enhanced(posts_per_subreddit)
            self.session_results['enhanced_posts'] = posts_collected
            self.logger.info(f"✅ Enhanced collection completed: {posts_collected} posts with full metadata")
            return posts_collected
        except Exception as e:
            error_msg = f"Enhanced collection failed: {e}"
            self.logger.error(error_msg)
            self.session_results['errors'].append(error_msg)
            return 0
    
    def run_data_processing(self) -> Dict:
        """Process collected data and generate insights"""
        self.logger.info("🔄 Starting data processing and analysis...")
        
        try:
            results = self.processor.process_all_files()
            self.session_results['user_stories_generated'] = results.get('user_stories_generated', 0)
            
            # Generate analysis report
            report_path = self.processor.generate_analysis_report()
            
            self.logger.info(f"✅ Data processing completed")
            self.logger.info(f"   - User stories generated: {results.get('user_stories_generated', 0)}")
            self.logger.info(f"   - Content opportunities: {len(results.get('content_opportunities', []))}")
            
            return results
        except Exception as e:
            error_msg = f"Data processing failed: {e}"
            self.logger.error(error_msg)
            self.session_results['errors'].append(error_msg)
            return {}
    
    def cleanup_old_files(self, days_to_keep: int = 30):
        """Clean up old files to prevent storage bloat"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        try:
            removed_count = 0
            for file_path in self.output_dir.glob('*.md'):
                if file_path.stat().st_mtime < cutoff_date.timestamp():
                    # Skip analysis reports and important files
                    if not any(keyword in file_path.name for keyword in ['report', 'analysis', 'summary']):
                        file_path.unlink()
                        removed_count += 1
            
            if removed_count > 0:
                self.logger.info(f"🧹 Cleaned up {removed_count} old files")
                
        except Exception as e:
            self.logger.warning(f"Cleanup failed: {e}")
    
    def generate_daily_summary(self) -> str:
        """Generate summary report for the daily run"""
        duration = datetime.now() - self.session_results['start_time']
        
        total_posts = (self.session_results['rss_posts'] + 
                      self.session_results['api_posts'] + 
                      self.session_results['web_posts'] + 
                      self.session_results['enhanced_posts'])
        
        self.session_results['total_new_posts'] = total_posts
        
        summary_content = f"""# Daily Reddit Automation Summary - {datetime.now().strftime('%Y-%m-%d')}

## Execution Summary
- **Start Time**: {self.session_results['start_time'].strftime('%Y-%m-%d %H:%M:%S')}
- **Duration**: {str(duration).split('.')[0]}
- **Status**: {'✅ Success' if self.session_results['success'] and total_posts > 0 else '⚠️ Partial Success' if total_posts > 0 else '❌ Failed'}

## Collection Results
- **RSS Feed Posts**: {self.session_results['rss_posts']}
- **API Posts**: {self.session_results['api_posts']}
- **Enhanced Posts**: {self.session_results['enhanced_posts']} (with comments & full metadata)
- **Web Scraped Posts**: {self.session_results['web_posts']}
- **Total New Posts**: {total_posts}

## Processing Results
- **User Stories Generated**: {self.session_results['user_stories_generated']}
- **Files Organized**: By priority level
- **Analysis Report**: Generated

## Target Subreddits Monitored
- r/business_ideas, r/business, r/startups, r/Entrepreneur
- r/smallbusiness, r/marketing, r/SaaS

## Errors Encountered
{chr(10).join(f'- {error}' for error in self.session_results['errors']) if self.session_results['errors'] else '- None'}

## Files Generated
- Research files: `01-research-raw/`
- User stories: `10-user-stories/`
- Analysis report: `01-research-raw/data_analysis_report_*.md`
- Logs: `01-research-raw/logs/`

## Next Steps for Content Creation
1. **Review High-Priority Posts**: Focus on posts with priority scores > 20
2. **Content Planning**: Use generated user stories for content calendar
3. **Gemini Analysis**: Feed analysis report into deep research prompts
4. **Content Creation**: Begin with top pain points identified

## Recommendations
{self._generate_recommendations()}

---
*Automated daily collection following CLAUDE.md specifications*
*Next scheduled run: {(datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')} (suggested)*
"""
        
        # Save summary
        summary_path = self.output_dir / f"daily_summary_{datetime.now().strftime('%Y-%m-%d')}.md"
        try:
            with open(summary_path, 'w', encoding='utf-8') as f:
                f.write(summary_content)
            self.logger.info(f"📋 Daily summary saved: {summary_path}")
        except Exception as e:
            self.logger.error(f"Failed to save summary: {e}")
        
        return summary_content
    
    def _generate_recommendations(self) -> str:
        """Generate recommendations based on collection results"""
        total_posts = self.session_results['total_new_posts']
        
        if total_posts == 0:
            return """- Check subreddit activity levels
- Verify scraping configurations
- Consider expanding target subreddits"""
        
        elif total_posts < 10:
            return """- Collection successful but low volume
- Consider running at different times of day
- Monitor for trending discussions"""
        
        elif total_posts < 30:
            return """- Good collection volume
- Focus on processing high-priority posts
- Begin content creation planning"""
        
        else:
            return """- Excellent collection volume
- Prioritize posts with highest engagement scores
- Ready for comprehensive content strategy development"""
    
    def run_full_automation(self, cleanup_old: bool = True, enhanced: bool = False, enhanced_only: bool = False) -> bool:
        """Run the complete daily automation workflow"""
        self.logger.info("🚀 Starting Daily Reddit Automation Workflow")
        self.logger.info(f"   Output Directory: {self.output_dir}")
        self.logger.info(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Check prerequisites
        status = self.check_prerequisites()
        self.logger.info(f"📋 System Status: RSS={status['rss']}, API={status['praw']}, Web={status['web']}")
        
        if not status['dependencies']:
            self.logger.error("❌ Missing required dependencies")
            return False
        
        try:
            # Phase 1: Data Collection
            self.logger.info("=" * 50)
            self.logger.info("PHASE 1: Data Collection")
            self.logger.info("=" * 50)
            
            if enhanced_only:
                # Only run enhanced scraping
                self.run_enhanced_collection(posts_per_subreddit=20)
            else:
                # RSS Collection (Primary method)
                self.run_rss_collection()
                time.sleep(2)  # Brief pause between methods
                
                # API Collection (Enhanced method if available)
                if status['praw']:
                    self.run_api_collection()
                    time.sleep(2)
                
                # Enhanced Collection (if requested)
                if enhanced:
                    self.run_enhanced_collection(posts_per_subreddit=15)
                    time.sleep(2)
                
                # Web Scraping (Fallback if needed)
                self.run_web_collection(fallback_only=True)
            
            # Phase 2: Data Processing
            self.logger.info("=" * 50)
            self.logger.info("PHASE 2: Data Processing & Analysis")
            self.logger.info("=" * 50)
            
            processing_results = self.run_data_processing()
            
            # Phase 3: Cleanup and Summary
            self.logger.info("=" * 50)
            self.logger.info("PHASE 3: Cleanup & Summary")
            self.logger.info("=" * 50)
            
            if cleanup_old:
                self.cleanup_old_files(days_to_keep=30)
            
            # Generate summary
            self.generate_daily_summary()
            
            total_posts = self.session_results['total_new_posts']
            
            self.logger.info("=" * 50)
            self.logger.info("AUTOMATION COMPLETE")
            self.logger.info("=" * 50)
            self.logger.info(f"✅ Total Posts Collected: {total_posts}")
            self.logger.info(f"✅ User Stories Generated: {self.session_results['user_stories_generated']}")
            self.logger.info(f"📁 Files saved to: {self.output_dir}")
            
            if total_posts > 0:
                self.logger.info("🎯 Ready for content creation workflow!")
                return True
            else:
                self.logger.warning("⚠️  No new posts collected - check subreddit activity")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Automation failed: {e}")
            self.session_results['success'] = False
            self.session_results['errors'].append(str(e))
            return False

def main():
    """Main execution with command line options"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Daily Reddit Automation for Content Research')
    parser.add_argument('--no-cleanup', action='store_true', help='Skip cleanup of old files')
    parser.add_argument('--output-dir', default='01-research-raw', help='Output directory for collected data')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be done without executing')
    parser.add_argument('--enhanced', action='store_true', help='Use enhanced scraping with full metadata and comments')
    parser.add_argument('--enhanced-only', action='store_true', help='Only run enhanced scraping (skip RSS/API)')
    
    args = parser.parse_args()
    
    if args.dry_run:
        print("🔍 DRY RUN - Would execute the following:")
        if args.enhanced_only:
            print("1. Enhanced scraping ONLY (comments, upvotes, flairs, full metadata)")
        elif args.enhanced:
            print("1. RSS feed collection from 7 target subreddits")
            print("2. Reddit API collection (if configured)")
            print("3. Enhanced scraping with full metadata and comments")
            print("4. Web scraping fallback (if needed)")
        else:
            print("1. RSS feed collection from 7 target subreddits")
            print("2. Reddit API collection (if configured)")
            print("3. Web scraping fallback (if needed)")
        
        print("X. Data processing and user story generation")
        print("X. Analysis report generation")
        print("X. File organization by priority")
        print("X. Old file cleanup (if enabled)")
        print("X. Daily summary report")
        return
    
    automation = DailyRedditAutomation(output_dir=args.output_dir)
    
    success = automation.run_full_automation(
        cleanup_old=not args.no_cleanup,
        enhanced=args.enhanced,
        enhanced_only=args.enhanced_only
    )
    
    if success:
        print("\n🎉 Daily automation completed successfully!")
        print("📋 Check the daily summary for detailed results")
        print("🔄 Schedule this script to run daily for continuous research")
    else:
        print("\n⚠️  Automation completed with issues - check logs for details")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()