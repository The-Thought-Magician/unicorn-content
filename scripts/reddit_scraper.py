#!/usr/bin/env python3
"""
Simplified Enhanced Reddit Scraper
Main scraping functionality following CLAUDE.md guidelines
"""

import requests
import json
import time
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging

from scraper_stats import ScrapingStats, StatsReporter
from business_analyzer import BusinessRelevanceAnalyzer

TARGET_SUBREDDITS = [
    'business_ideas', 'business', 'startups', 'Entrepreneur', 'smallbusiness',
    'marketing', 'SaaS', 'growmybusiness', 'sidehustle', 'sweatystartup',
    'BusinessIntelligence', 'digitalnomad', 'passive_income', 'ecommerce',
    'dropship', 'freelance', 'consulting', 'fintech', 'biotech', 'PropTech',
    'HealthTech', 'EdTech', 'CleanTech', 'artificial', 'MachineLearning',
    'webdev', 'EntrepreneurRideAlong', 'juststart', 'IMadeThis'
]


class RedditScraper:
    def __init__(self, output_dir="01-research-raw", delay_range=(3, 10), max_retries=3):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.delay_range = delay_range
        self.max_retries = max_retries
        self.stats = ScrapingStats()
        self.banned_subreddits = set()
        self.request_history = []
        
        self.session = requests.Session()
        self.stats_reporter = StatsReporter(self.output_dir)
        self.business_analyzer = BusinessRelevanceAnalyzer()
        self.setup_logging()
        self.setup_session()
        
    def setup_logging(self):
        """Setup logging for monitoring"""
        log_dir = self.output_dir / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f'scraper_{datetime.now().strftime("%Y%m%d")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_session(self):
        """Configure session with anti-detection measures"""
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive'
        })
    
    def adaptive_delay(self, base_delay=None):
        """Implement adaptive delays based on request history"""
        if base_delay is None:
            base_delay = random.uniform(*self.delay_range)
        
        recent_failures = sum(1 for req in self.request_history[-10:] if not req.get('success', True))
        if recent_failures > 3:
            base_delay *= (1 + recent_failures * 0.5)
        
        final_delay = base_delay * random.uniform(0.5, 1.5)
        self.logger.info(f"⏳ Waiting {final_delay:.1f}s")
        time.sleep(final_delay)
    
    def is_rate_limited(self, response_text: str) -> bool:
        """Check if response indicates rate limiting"""
        indicators = ['too many requests', 'rate limited', 'blocked', 'forbidden']
        return any(indicator in response_text.lower() for indicator in indicators)
    
    def get_posts_from_subreddit(self, subreddit: str, limit: int = 25) -> List[Dict]:
        """Get posts from a single subreddit with error handling"""
        if subreddit in self.banned_subreddits:
            self.logger.warning(f"⏭️ Skipping banned subreddit: r/{subreddit}")
            return []
        
        url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}"
        
        for attempt in range(self.max_retries):
            try:
                if attempt > 0 or self.request_history:
                    self.adaptive_delay()
                
                if attempt > 0:
                    self.setup_session()
                
                self.logger.info(f"🔄 Fetching r/{subreddit} (attempt {attempt + 1}/{self.max_retries})")
                response = self.session.get(url, timeout=15)
                
                self.request_history.append({
                    'url': url,
                    'status_code': response.status_code,
                    'timestamp': datetime.now(),
                    'success': response.status_code == 200
                })
                
                if self.is_rate_limited(response.text):
                    self.logger.warning(f"🚫 Rate limited on r/{subreddit}")
                    self.banned_subreddits.add(subreddit)
                    self.stats.banned_subreddits.append(subreddit)
                    return []
                
                response.raise_for_status()
                data = response.json()
                
                posts = []
                if 'data' in data and 'children' in data['data']:
                    for post in data['data']['children']:
                        if post['kind'] == 't3':
                            post_data = self.extract_post_data(post['data'], subreddit)
                            if post_data:
                                posts.append(post_data)
                                self.stats.successful_posts += 1
                
                self.logger.info(f"✅ Collected {len(posts)} posts from r/{subreddit}")
                return posts
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403:
                    self.logger.warning(f"🚫 403 Forbidden for r/{subreddit}")
                    self.banned_subreddits.add(subreddit)
                    return []
                elif e.response.status_code == 429:
                    wait_time = (attempt + 1) * 30
                    self.logger.warning(f"⏳ Rate limited, waiting {wait_time}s")
                    time.sleep(wait_time)
                    continue
                else:
                    self.logger.error(f"❌ HTTP error for r/{subreddit}: {e}")
                    self.stats.failed_requests += 1
                    
            except Exception as e:
                self.logger.error(f"❌ Request failed for r/{subreddit}: {e}")
                self.stats.failed_requests += 1
                if attempt < self.max_retries - 1:
                    time.sleep((attempt + 1) * 5)
        
        self.logger.error(f"❌ All attempts failed for r/{subreddit}")
        return []
    
    def extract_post_data(self, post_data: Dict, subreddit: str) -> Dict:
        """Extract comprehensive post data"""
        try:
            extracted = {
                'id': post_data.get('id', ''),
                'title': post_data.get('title', ''),
                'url': f"https://reddit.com{post_data.get('permalink', '')}",
                'full_link': post_data.get('url', ''),
                'author': post_data.get('author', '[deleted]'),
                'subreddit': subreddit,
                'created_utc': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
                'selftext': post_data.get('selftext', ''),
                'score': post_data.get('score', 0),
                'upvote_ratio': post_data.get('upvote_ratio', 0.5),
                'num_comments': post_data.get('num_comments', 0),
                'flair_text': post_data.get('link_flair_text'),
                'domain': post_data.get('domain', ''),
                'thumbnail': post_data.get('thumbnail', '')
            }
            
            analysis = self.business_analyzer.analyze_business_relevance(extracted)
            
            if analysis['relevance_score'] < 1.0:
                return None
            
            extracted.update(analysis)
            return extracted
            
        except Exception as e:
            self.logger.error(f"❌ Error extracting post data: {e}")
            return None
    
    def save_post_as_markdown(self, post_data: Dict) -> Optional[str]:
        """Save post data as markdown file"""
        try:
            filename = self.business_analyzer.generate_filename(post_data, post_data)
            file_path = self.output_dir / filename
            
            content = self.format_post_content(post_data)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return str(file_path)
            
        except Exception as e:
            self.logger.error(f"❌ Error saving post: {e}")
            return None
    
    def format_post_content(self, post_data: Dict) -> str:
        """Format post data as markdown content"""
        content = f"""# {post_data['title']}

## Post Information
**Source**: {post_data['url']}
**Subreddit**: r/{post_data['subreddit']}
**Author**: u/{post_data['author']}
**Posted**: {post_data['created_utc']}

## Engagement Metrics
**Score**: {post_data['score']} ({post_data.get('upvote_ratio', 0)*100:.0f}% upvoted)
**Comments**: {post_data['num_comments']}
**Relevance Score**: {post_data.get('relevance_score', 0):.1f}

## Post Content
{post_data['selftext']}

## Business Analysis
**Opportunity Type**: {post_data.get('opportunity_type', 'General')}
**Engagement Multiplier**: {post_data.get('engagement_multiplier', 1.0):.1f}

---
*Enhanced scraping with business relevance analysis*
"""
        return content
    
    def scrape_all_subreddits(self, posts_per_subreddit: int = 15) -> int:
        """Scrape all target subreddits"""
        self.logger.info("🚀 Starting enhanced Reddit scraping")
        self.logger.info(f"Target subreddits: {len(TARGET_SUBREDDITS)}")
        self.logger.info(f"Posts per subreddit: {posts_per_subreddit}")
        
        total_saved = 0
        
        for subreddit in TARGET_SUBREDDITS:
            posts = self.get_posts_from_subreddit(subreddit, posts_per_subreddit)
            
            for post in posts:
                saved_file = self.save_post_as_markdown(post)
                if saved_file:
                    total_saved += 1
            
            time.sleep(random.uniform(2, 5))
        
        self.logger.info(f"✅ Scraping completed! {total_saved} posts saved")
        return total_saved


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Reddit Scraper')
    parser.add_argument('--posts', type=int, default=15, help='Posts per subreddit')
    parser.add_argument('--delay-min', type=int, default=3, help='Min delay between requests')
    parser.add_argument('--delay-max', type=int, default=10, help='Max delay between requests')
    
    args = parser.parse_args()
    
    scraper = RedditScraper(delay_range=(args.delay_min, args.delay_max))
    scraper.scrape_all_subreddits(args.posts)


if __name__ == "__main__":
    main()