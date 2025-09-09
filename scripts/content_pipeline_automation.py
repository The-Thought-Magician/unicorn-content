#!/usr/bin/env python3
"""
Complete Content Pipeline Automation
Reddit Scraping → Gemini Analysis → Content Generation
"""

import sys
import time
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List

# Add scripts directory to path
sys.path.append(str(Path(__file__).parent))

try:
    from reddit_enhanced_scraper import EnhancedRedditScraper
    from gemini_content_generator import GeminiContentGenerator
    from data_processor import RedditDataProcessor
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all required scripts are in the same directory")
    sys.exit(1)

class ContentPipelineAutomation:
    def __init__(self, output_dir="01-research-raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.reddit_scraper = EnhancedRedditScraper(output_dir)
        self.gemini_generator = GeminiContentGenerator()
        self.data_processor = RedditDataProcessor()
        
        # Pipeline results
        self.results = {
            'start_time': datetime.now(),
            'reddit_posts': 0,
            'content_generated': {},
            'user_stories': 0,
            'errors': [],
            'success': True
        }
    
    def run_reddit_collection(self, posts_per_subreddit: int = 15) -> int:
        """Phase 1: Collect enhanced Reddit data"""
        print("🔍 PHASE 1: Enhanced Reddit Data Collection")
        print("=" * 50)
        
        try:
            posts_collected = self.reddit_scraper.scrape_all_subreddits_enhanced(posts_per_subreddit)
            self.results['reddit_posts'] = posts_collected
            
            print(f"✅ Collected {posts_collected} high-quality posts with full metadata")
            return posts_collected
            
        except Exception as e:
            error_msg = f"Reddit collection failed: {e}"
            print(f"❌ {error_msg}")
            self.results['errors'].append(error_msg)
            return 0
    
    def run_data_processing(self) -> Dict:
        """Phase 2: Process and analyze collected data"""
        print("\n📊 PHASE 2: Data Processing & Analysis")
        print("=" * 50)
        
        try:
            processing_results = self.data_processor.process_all_files()
            self.results['user_stories'] = processing_results.get('user_stories_generated', 0)
            
            print(f"✅ Processed {processing_results.get('total_files', 0)} files")
            print(f"✅ Generated {processing_results.get('user_stories_generated', 0)} user stories")
            print(f"✅ Identified {len(processing_results.get('content_opportunities', []))} content opportunities")
            
            return processing_results
            
        except Exception as e:
            error_msg = f"Data processing failed: {e}"
            print(f"❌ {error_msg}")
            self.results['errors'].append(error_msg)
            return {}
    
    def run_gemini_content_generation(self) -> Dict[str, str]:
        """Phase 3: Generate content using Gemini"""
        print("\n🤖 PHASE 3: Gemini Content Generation")
        print("=" * 50)
        
        try:
            if not self.gemini_generator.model:
                print("⚠️  Gemini not available - skipping content generation")
                print("   Set GEMINI_API_KEY in .env to enable AI content generation")
                return {}
            
            content_results = self.gemini_generator.run_full_content_generation()
            self.results['content_generated'] = content_results
            
            if content_results:
                print(f"✅ Generated {len(content_results)} content pieces")
                for content_type in content_results.keys():
                    print(f"   📄 {content_type.replace('_', ' ').title()}")
            else:
                print("⚠️  No content generated")
            
            return content_results
            
        except Exception as e:
            error_msg = f"Content generation failed: {e}"
            print(f"❌ {error_msg}")
            self.results['errors'].append(error_msg)
            return {}
    
    def generate_pipeline_summary(self) -> str:
        """Generate comprehensive pipeline summary"""
        duration = datetime.now() - self.results['start_time']
        
        summary_content = f"""# Complete Content Pipeline Report - {datetime.now().strftime('%Y-%m-%d')}

## Execution Summary
- **Start Time**: {self.results['start_time'].strftime('%Y-%m-%d %H:%M:%S')}
- **Duration**: {str(duration).split('.')[0]}
- **Status**: {'✅ Success' if self.results['success'] and self.results['reddit_posts'] > 0 else '⚠️ Partial Success' if self.results['reddit_posts'] > 0 else '❌ Failed'}

## Phase 1: Reddit Data Collection
- **Enhanced Posts Collected**: {self.results['reddit_posts']}
- **Data Quality**: Full metadata, comments, upvotes, flairs, awards
- **Business Relevance Filtering**: Only posts with clear business applications
- **Engagement Analysis**: Comprehensive scoring and categorization

## Phase 2: Data Processing & Analysis
- **User Stories Generated**: {self.results['user_stories']}
- **Files Organized**: By priority level and business function
- **Analysis Reports**: Pain points, trends, and opportunities identified

## Phase 3: AI Content Generation
{self._format_content_results()}

## Pipeline Output Summary
### Research Data (`01-research-raw/`)
- Enhanced Reddit posts with full metadata
- Business relevance scoring and analysis
- Comment collection and engagement metrics

### User Stories (`10-user-stories/`)
- Structured PRDs from high-priority posts
- Pain point documentation and opportunity mapping

### Generated Content
{self._format_generated_files()}

## Errors Encountered
{chr(10).join(f'- {error}' for error in self.results['errors']) if self.results['errors'] else '- None'}

## Next Steps for Implementation
1. **Review Generated Content**: Check accuracy and brand voice alignment
2. **Content Customization**: Edit and personalize generated content
3. **Distribution Setup**: Format lead magnets as PDFs, set up newsletter
4. **Performance Tracking**: Monitor content engagement and conversion
5. **Strategy Refinement**: Use market analysis for strategic planning

## Success Metrics
- **Data Collection**: {self.results['reddit_posts']} high-quality posts
- **Content Creation**: {len(self.results['content_generated'])} generated pieces
- **User Insights**: {self.results['user_stories']} structured user stories
- **Business Intelligence**: Market analysis and opportunity identification

## Automation Benefits
- **Time Saved**: Automated research and content creation pipeline
- **Quality Assurance**: AI-powered business relevance filtering
- **Scalability**: Systematic approach to content creation
- **Data-Driven**: Content based on real community needs and engagement

---
*Complete pipeline from Reddit community insights to publication-ready content*
*Generated using enhanced scraping, data analysis, and Gemini AI*
"""
        
        # Save summary
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        summary_file = self.output_dir / f"pipeline_summary_{timestamp}.md"
        
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(summary_content)
            print(f"📋 Pipeline summary saved: {summary_file}")
        except Exception as e:
            print(f"❌ Error saving summary: {e}")
        
        return summary_content
    
    def _format_content_results(self) -> str:
        """Format content generation results"""
        if not self.results['content_generated']:
            return "- **Status**: Skipped (Gemini API not available)\n- **Recommendation**: Set GEMINI_API_KEY to enable AI content generation"
        
        results = []
        for content_type, file_path in self.results['content_generated'].items():
            results.append(f"- **{content_type.replace('_', ' ').title()}**: Generated ✅")
        
        return chr(10).join(results)
    
    def _format_generated_files(self) -> str:
        """Format list of generated files"""
        if not self.results['content_generated']:
            return "- No content generated (requires Gemini API key)"
        
        files = []
        for content_type, file_path in self.results['content_generated'].items():
            directory = Path(file_path).parent.name
            filename = Path(file_path).name
            files.append(f"- **{directory}/**: {filename}")
        
        return chr(10).join(files)
    
    def run_complete_pipeline(self, posts_per_subreddit: int = 15, skip_gemini: bool = False) -> bool:
        """Run the complete content pipeline"""
        print("🚀 COMPLETE CONTENT PIPELINE AUTOMATION")
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Target: {posts_per_subreddit} posts per subreddit")
        print("🔄 Pipeline: Reddit → Processing → Gemini → Content")
        print("=" * 60)
        
        try:
            # Phase 1: Reddit Collection
            posts_collected = self.run_reddit_collection(posts_per_subreddit)
            
            if posts_collected == 0:
                print("❌ No posts collected - cannot proceed")
                self.results['success'] = False
                return False
            
            # Brief pause between phases
            time.sleep(3)
            
            # Phase 2: Data Processing
            processing_results = self.run_data_processing()
            
            # Brief pause between phases
            time.sleep(2)
            
            # Phase 3: Content Generation (if Gemini available)
            if not skip_gemini:
                content_results = self.run_gemini_content_generation()
            else:
                print("⏭️  Skipping Gemini content generation (--no-gemini flag)")
                content_results = {}
            
            # Generate pipeline summary
            print("\n📋 PHASE 4: Pipeline Summary")
            print("=" * 50)
            self.generate_pipeline_summary()
            
            # Final results
            print("\n" + "=" * 60)
            print("🎉 PIPELINE COMPLETE")
            print("=" * 60)
            
            print(f"📊 Results Summary:")
            print(f"   • Enhanced Posts: {posts_collected}")
            print(f"   • User Stories: {self.results['user_stories']}")
            print(f"   • Content Pieces: {len(content_results)}")
            print(f"   • Duration: {str(datetime.now() - self.results['start_time']).split('.')[0]}")
            
            if content_results:
                print(f"\n📄 Generated Content:")
                for content_type, file_path in content_results.items():
                    print(f"   • {content_type.replace('_', ' ').title()}: {Path(file_path).name}")
            
            print(f"\n🎯 Next Actions:")
            print("1. Review and edit generated content")
            print("2. Format lead magnets as PDFs") 
            print("3. Set up newsletter distribution")
            print("4. Track content performance")
            
            return True
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
            self.results['success'] = False
            self.results['errors'].append(str(e))
            return False

def main():
    """Main execution with options"""
    parser = argparse.ArgumentParser(description='Complete Content Pipeline Automation')
    parser.add_argument('--posts', type=int, default=15, help='Posts per subreddit to collect')
    parser.add_argument('--no-gemini', action='store_true', help='Skip Gemini content generation')
    parser.add_argument('--dry-run', action='store_true', help='Show pipeline steps without executing')
    parser.add_argument('--output-dir', default='01-research-raw', help='Output directory')
    
    args = parser.parse_args()
    
    if args.dry_run:
        print("🔍 DRY RUN - Complete Content Pipeline")
        print("Phase 1: Enhanced Reddit scraping (posts, comments, upvotes, flairs)")
        print("Phase 2: Data processing and user story generation")
        print("Phase 3: Gemini content generation (analysis, lead magnet, newsletter)")
        print("Phase 4: Pipeline summary and recommendations")
        print(f"\nConfiguration:")
        print(f"  Posts per subreddit: {args.posts}")
        print(f"  Skip Gemini: {args.no_gemini}")
        print(f"  Output directory: {args.output_dir}")
        return
    
    # Run complete pipeline
    pipeline = ContentPipelineAutomation(output_dir=args.output_dir)
    success = pipeline.run_complete_pipeline(
        posts_per_subreddit=args.posts,
        skip_gemini=args.no_gemini
    )
    
    if success:
        print("\n🎉 Content pipeline completed successfully!")
        print("🚀 Ready for content review and distribution")
    else:
        print("\n⚠️  Content pipeline completed with issues")
        print("📋 Check pipeline summary for details")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()