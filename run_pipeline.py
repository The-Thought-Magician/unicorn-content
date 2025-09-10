#!/usr/bin/env python3
"""
Complete Content Pipeline Master Script
Orchestrates the entire AI-powered business intelligence to content creation workflow
"""

import sys
import argparse
from typing import Dict
from dotenv import load_dotenv
from scripts.pipeline_master import ContentPipelineMaster

def main():
    """Main execution with comprehensive configuration options"""
    # Load environment variables from .env before any validations
    load_dotenv()
    parser = argparse.ArgumentParser(
        description='Complete Content Pipeline Master Script',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Quick run (existing data)
  python run_pipeline.py --mode quick
  
  # Full pipeline with fresh scraping
  python run_pipeline.py --mode full --fresh-start
  
  # Automated scraping + analysis
  python run_pipeline.py --mode automated --automate-scraping --cycles 12
  
  # Analysis only (skip scraping)
  python run_pipeline.py --mode analysis --skip-scraping
        """
    )
    
    # Mode selection
    parser.add_argument('--mode', choices=['quick', 'full', 'automated', 'analysis'], default='full',
                      help='Pipeline execution mode')
    
    # Data collection options
    parser.add_argument('--posts', type=int, default=15, help='Posts per subreddit to collect')
    parser.add_argument('--delay-min', type=int, default=5, help='Minimum delay between requests')
    parser.add_argument('--delay-max', type=int, default=10, help='Maximum delay between requests')
    parser.add_argument('--fresh-start', action='store_true', help='Clear existing data before starting')
    parser.add_argument('--skip-scraping', action='store_true', help='Skip data collection phase')
    
    # Automation options
    parser.add_argument('--automate-scraping', action='store_true', help='Enable automated scraping')
    parser.add_argument('--interval', type=int, default=60, help='Scraping interval in minutes')
    parser.add_argument('--cycles', type=int, default=6, help='Number of scraping cycles')
    
    # Analysis options
    parser.add_argument('--stages', nargs='+', help='Specific analysis stages to run')
    
    # Content generation options
    parser.add_argument('--skip-content', action='store_true', help='Skip content generation phase')
    
    # Execution options
    parser.add_argument('--continue-on-error', action='store_true', help='Continue pipeline on phase errors')
    
    args = parser.parse_args()
    
    # Configure based on mode
    config = {
        'mode': args.mode,
        'posts_per_subreddit': args.posts,
        'delay_min': args.delay_min,
        'delay_max': args.delay_max,
        'fresh_start': args.fresh_start,
        'skip_scraping': args.skip_scraping,
        'automate_scraping': args.automate_scraping,
        'scraping_interval': args.interval,
        'scraping_cycles': args.cycles,
        'analysis_stages': args.stages,
        'skip_content_generation': args.skip_content,
        'continue_on_error': args.continue_on_error
    }
    
    # Mode-specific defaults
    if args.mode == 'quick':
        config.update({
            'skip_scraping': True,
            'posts_per_subreddit': 10
        })
    elif args.mode == 'automated':
        config.update({
            'automate_scraping': True,
            'continue_on_error': True
        })
    elif args.mode == 'analysis':
        config.update({
            'skip_scraping': True,
            'skip_content_generation': True
        })
    
    print("🚀 AI-POWERED CONTENT PIPELINE MASTER")
    print("Transform Community Insights → Publication-Ready Content")
    print(f"Mode: {config['mode'].upper()} | Posts: {config['posts_per_subreddit']} | Delays: {config['delay_min']}-{config['delay_max']}s")
    print("="*80)
    
    # Run the complete pipeline
    pipeline = ContentPipelineMaster(config)
    success = pipeline.run_complete_pipeline()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()