#!/usr/bin/env python3
"""
Reddit RSS Scraper for Content Research
Follows CLAUDE.md specifications for target subreddits and file naming
"""

import requests
import feedparser
import json
from datetime import datetime
import time
import random
import re
import os
from pathlib import Path

# Target subreddits from CLAUDE.md
TARGET_SUBREDDITS = [
    'business_ideas',
    'business', 
    'startups',
    'Entrepreneur',
    'smallbusiness',
    'marketing',
    'SaaS'
]

class RedditRSScraper:
    def __init__(self, output_dir="01-research-raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_rss_feed(self, subreddit):
        """Fetch RSS feed for a subreddit"""
        rss_url = f"https://www.reddit.com/r/{subreddit}.rss"
        
        try:
            response = self.session.get(rss_url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            
            if feed.bozo:
                print(f"Warning: Feed parsing issues for r/{subreddit}")
            
            return feed.entries
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching r/{subreddit}: {e}")
            return []
    
    def extract_post_data(self, entry, subreddit):
        """Extract relevant data from RSS entry"""
        # Extract post ID from URL
        post_id_match = re.search(r'/comments/([a-z0-9]+)/', entry.link)
        post_id = post_id_match.group(1) if post_id_match else 'unknown'
        
        # Parse published date
        try:
            pub_date = datetime.strptime(entry.published, '%Y-%m-%dT%H:%M:%S+00:00')
        except:
            pub_date = datetime.now()
        
        # Extract content from summary (Reddit RSS includes post content)
        content = entry.summary if hasattr(entry, 'summary') else entry.title
        
        # Clean up content
        content = re.sub(r'<[^>]+>', '', content)  # Remove HTML tags
        content = content.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
        
        return {
            'id': post_id,
            'title': entry.title,
            'url': entry.link,
            'author': entry.author if hasattr(entry, 'author') else 'unknown',
            'published': pub_date.isoformat(),
            'content': content,
            'subreddit': subreddit,
            'tags': entry.tags if hasattr(entry, 'tags') else []
        }
    
    def generate_filename(self, post_data):
        """Generate filename following CLAUDE.md naming convention"""
        date = datetime.fromisoformat(post_data['published']).strftime('%Y-%m-%d')
        
        # Generate topic keyword from title
        title_words = re.findall(r'\b\w+\b', post_data['title'].lower())
        topic_keywords = [word for word in title_words if len(word) > 3][:3]
        topic = '-'.join(topic_keywords) if topic_keywords else 'discussion'
        
        # Determine post type based on title patterns
        title_lower = post_data['title'].lower()
        if any(word in title_lower for word in ['?', 'how', 'what', 'why', 'where', 'when']):
            post_type = 'question'
        elif any(word in title_lower for word in ['advice', 'help', 'need', 'looking']):
            post_type = 'advice'
        elif any(word in title_lower for word in ['story', 'experience', 'journey']):
            post_type = 'story'
        else:
            post_type = 'discussion'
        
        # YYYY-MM-DD_[subreddit]_[topic-keyword]_[post-type].md
        filename = f"{date}_{post_data['subreddit']}_{topic}_{post_type}.md"
        
        # Ensure filename is filesystem safe
        filename = re.sub(r'[^\w\-_.]', '-', filename)
        return filename
    
    def create_markdown_content(self, post_data):
        """Create markdown content following CLAUDE.md template"""
        content = f"""# {post_data['title']}

**Source**: {post_data['url']}
**Subreddit**: r/{post_data['subreddit']}
**Date Collected**: {datetime.now().strftime('%Y-%m-%d')}
**Original Author**: u/{post_data['author']}
**Published**: {post_data['published']}
**Post ID**: {post_data['id']}

## Original Post
{post_data['content']}

## Analysis Notes
<!-- Add your analysis here -->

## Pain Points Identified
<!-- Extract specific problems mentioned -->
- 

## Business Challenges Highlighted
<!-- Note business challenges discussed -->
- 

## Potential Content Ideas
<!-- What content could address these issues -->
- 

## Research Questions Generated
<!-- What needs deeper investigation -->
- 

## Market Opportunities
<!-- Business or content opportunities identified -->
- 

---
*Collected via RSS scraping for research purposes*
"""
        return content
    
    def save_post(self, post_data):
        """Save post to file following CLAUDE.md structure"""
        filename = self.generate_filename(post_data)
        filepath = self.output_dir / filename
        
        # Skip if file already exists
        if filepath.exists():
            return False
        
        markdown_content = self.create_markdown_content(post_data)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            return True
        except Exception as e:
            print(f"Error saving {filename}: {e}")
            return False
    
    def scrape_subreddit(self, subreddit):
        """Scrape a single subreddit"""
        print(f"Scraping r/{subreddit}...")
        
        entries = self.get_rss_feed(subreddit)
        saved_count = 0
        
        for entry in entries:
            post_data = self.extract_post_data(entry, subreddit)
            
            if self.save_post(post_data):
                saved_count += 1
                print(f"  Saved: {post_data['title'][:60]}...")
            
            # Small delay between processing
            time.sleep(0.1)
        
        print(f"  Completed r/{subreddit}: {saved_count} new posts saved")
        return saved_count
    
    def scrape_all_subreddits(self):
        """Scrape all target subreddits"""
        print("Starting Reddit RSS scraping...")
        print(f"Target subreddits: {', '.join(TARGET_SUBREDDITS)}")
        print(f"Output directory: {self.output_dir}")
        print("-" * 50)
        
        total_saved = 0
        
        for subreddit in TARGET_SUBREDDITS:
            try:
                saved_count = self.scrape_subreddit(subreddit)
                total_saved += saved_count
                
                # Delay between subreddits to be respectful
                delay = random.uniform(2, 5)
                print(f"  Waiting {delay:.1f}s before next subreddit...")
                time.sleep(delay)
                
            except Exception as e:
                print(f"Error processing r/{subreddit}: {e}")
                continue
        
        print("-" * 50)
        print(f"Scraping completed. Total new posts saved: {total_saved}")
        
        # Generate summary report
        self.generate_summary_report(total_saved)
        
        return total_saved
    
    def generate_summary_report(self, total_saved):
        """Generate a summary report of the scraping session"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / f"scraping_report_{timestamp}.md"
        
        report_content = f"""# Reddit Scraping Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- **Total subreddits processed**: {len(TARGET_SUBREDDITS)}
- **Total new posts saved**: {total_saved}
- **Output directory**: {self.output_dir}

## Subreddits Processed
{chr(10).join(f'- r/{sub}' for sub in TARGET_SUBREDDITS)}

## Files Created
New markdown files created following naming convention:
`YYYY-MM-DD_[subreddit]_[topic-keyword]_[post-type].md`

## Next Steps
1. Review saved posts in `{self.output_dir}/`
2. Identify recurring themes and pain points
3. Use content for Gemini deep-research analysis
4. Extract user stories for `10-user-stories/` directory

## Notes
- RSS feeds typically contain ~25 most recent posts per subreddit
- Files are only created for new posts (duplicates skipped)
- Each post includes template for manual analysis and research questions
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            print(f"Summary report saved: {report_file}")
        except Exception as e:
            print(f"Error saving summary report: {e}")

def main():
    """Main execution function"""
    scraper = RedditRSScraper()
    total_saved = scraper.scrape_all_subreddits()
    
    if total_saved > 0:
        print(f"\n✅ Success! Check {scraper.output_dir}/ for new research files")
        print("📝 Each file includes templates for analysis and research questions")
        print("🔄 Next: Use this data with Gemini for deep research analysis")
    else:
        print("\n⚠️  No new posts found. Try again later or check subreddit activity.")

if __name__ == "__main__":
    main()