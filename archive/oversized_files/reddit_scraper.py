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
    # Core Business Communities
    'business_ideas', 'business', 'startups', 'Entrepreneur', 'smallbusiness',
    'marketing', 'SaaS', 'growmybusiness', 'sidehustle', 'sweatystartup',
    'BusinessIntelligence', 'digitalnomad', 'passive_income', 'ecommerce',
    'dropship', 'freelance', 'consulting', 'EntrepreneurRideAlong', 'juststart',
    
    # Technology & Innovation
    'fintech', 'biotech', 'PropTech', 'HealthTech', 'EdTech', 'CleanTech',
    'artificial', 'MachineLearning', 'webdev', 'programming', 'cscareerquestions',
    'devops', 'cybersecurity', 'datascience', 'analytics', 'blockchain',
    'cryptocurrency', 'NFT', 'Web3', 'gamedev', 'mobiledev',
    
    # Industry Specific
    'realestate', 'investing', 'stocks', 'SecurityAnalysis', 'ValueInvesting',
    'personalfinance', 'financialindependence', 'Fire', 'coastFIRE', 'leanfire',
    'fatFIRE', 'SecurityAnalysis', 'SecurityForums', 'SecurityCommunity',
    'RealEstateInvesting', 'landlord', 'commercialrealestate',
    
    # Marketing & Growth
    'socialmediamarketing', 'PPC', 'SEO', 'content_marketing', 'copywriting',
    'advertising', 'emailmarketing', 'influencer', 'affiliatemarketing',
    'dropshipping', 'amazonFBA', 'AmazonSeller', 'ecommerce',
    
    # Professional Services
    'accounting', 'legaladvice', 'sales', 'salesforce', 'CustomerSuccess',
    'projectmanagement', 'agile', 'scrum', 'ProductManagement', 'userexperience',
    'design', 'graphic_design', 'web_design', 'UI_UX',
    
    # Creative & Content
    'content', 'blogging', 'Podcasting', 'youtube', 'streaming', 'Twitch',
    'socialmedia', 'Instagram', 'TikTok', 'photography', 'videography',
    'animation', 'editing', 'filmmakers', 'screenwriting',
    
    # Freelance & Remote Work
    'freelanceWriters', 'Upwork', 'fiverr', 'remotework', 'digitalnomads',
    'WorkFromHome', 'freelancing', 'solopreneur', 'OnlineIncome', 'passive_income',
    'beermoney', 'workonline', 'slavelabour', 'forhire',
    
    # Local & Service Businesses
    'smallbiz', 'restaurantowners', 'retail', 'construction', 'electricians',
    'plumbing', 'HVAC', 'landscaping', 'automotive', 'fitness', 'PersonalTraining',
    'nutrition', 'healthcare', 'telemedicine', 'mentalhealth',
    
    # E-commerce & Online Business
    'shopify', 'WooCommerce', 'magento', 'BigCommerce', 'etsy', 'eBay',
    'FacebookAds', 'GoogleAds', 'PinterestMarketing', 'LinkedInMarketing',
    'InfluencerMarketing', 'AffiliateMarketing', 'PerformanceMarketing',
    
    # Industry Forums
    'manufacturing', 'logistics', 'supplychain', 'procurement', 'operations',
    'lean', 'sixsigma', 'quality', 'ISO9001', 'compliance', 'regulatory',
    'insurance', 'banking', 'creditunions', 'mortgages', 'loans',
    
    # Niche Business Areas
    'foodservice', 'catering', 'foodtrucks', 'brewing', 'wine', 'coffee',
    'fashion', 'beauty', 'cosmetics', 'jewelry', 'crafts', 'woodworking',
    '3Dprinting', 'maker', 'DIY', 'HomeImprovement', 'gardening', 'farming',
    
    # Professional Development
    'careeradvice', 'jobs', 'ITCareerQuestions', 'EngineeringStudents',
    'MBAjobs', 'consulting', 'finance', 'accounting', 'law', 'medicine',
    'nursing', 'teaching', 'academia', 'research', 'science',
    
    # International & Regional
    'UKbusiness', 'CanadaBusiness', 'AustraliaBusiness', 'EuropeanBusiness',
    'AsianBusiness', 'LatinAmericaBusiness', 'AfricanBusiness', 'MiddleEastBusiness',
    'IndianBusiness', 'ChinaBusiness', 'JapanBusiness',
    
    # Specific Business Models
    'subscription', 'recurring_revenue', 'marketplace', 'platform',
    'franchise', 'licensing', 'royalties', 'patents', 'intellectualproperty',
    'brandprotection', 'trademarks', 'copyrights', 'trade_secrets'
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
        # Only check for actual rate limit indicators, not valid JSON responses
        if response_text.startswith('{"kind": "Listing"'):
            return False  # This is valid Reddit JSON data
        
        indicators = ['too many requests', 'rate limited', 'blocked', 'whoa there, pardner']
        return any(indicator in response_text.lower() for indicator in indicators)
    
    def get_posts_from_subreddit(self, subreddit: str, limit: int = 25, sort: str = "hot", time_filter: str = "all") -> List[Dict]:
        """Get posts from a single subreddit with error handling"""
        if subreddit in self.banned_subreddits:
            self.logger.warning(f"⏭️ Skipping banned subreddit: r/{subreddit}")
            return []
        
        url = f"https://www.reddit.com/r/{subreddit}/{sort}.json?limit={limit}"
        if sort in ["top", "controversial"] and time_filter:
            url += f"&t={time_filter}"
        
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
                    # Log the exact response for debugging
                    self.logger.warning(f"🚫 Rate limited on r/{subreddit}")
                    self.logger.warning(f"📋 Response Status: {response.status_code}")
                    self.logger.warning(f"📋 Response Headers: {dict(response.headers)}")
                    self.logger.warning(f"📋 Response Text (first 500 chars): {response.text[:500]}")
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
                self.logger.error(f"📋 HTTP Error Details for r/{subreddit}:")
                self.logger.error(f"📋 Status Code: {e.response.status_code}")
                self.logger.error(f"📋 Response Headers: {dict(e.response.headers)}")
                self.logger.error(f"📋 Response Text: {e.response.text[:500]}")
                
                if e.response.status_code == 403:
                    self.logger.warning(f"🚫 403 Forbidden for r/{subreddit}")
                    self.banned_subreddits.add(subreddit)
                    return []
                elif e.response.status_code == 429:
                    wait_time = (attempt + 1) * 30
                    self.logger.warning(f"⏳ Rate limited (429), waiting {wait_time}s")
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
        """Save post data as markdown file in subreddit-specific folder"""
        try:
            subreddit = post_data.get('subreddit', 'unknown')
            subreddit_dir = self.output_dir / subreddit
            subreddit_dir.mkdir(exist_ok=True)
            
            filename = self.business_analyzer.generate_filename(post_data, post_data)
            file_path = subreddit_dir / filename
            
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
    
    def calculate_post_quality_score(self, post: Dict) -> float:
        """Calculate quality score for filtering"""
        score = 0.0
        
        # Text length quality (sweet spot 100-2000 characters)
        text_length = len(post.get('selftext', '')) + len(post.get('title', ''))
        if 100 <= text_length <= 2000:
            score += 2.0
        elif text_length > 50:
            score += 1.0
            
        # Engagement score
        upvotes = max(0, post.get('score', 0))
        comments = post.get('num_comments', 0)
        if upvotes >= 10:
            score += 1.5
        if comments >= 5:
            score += 1.0
        if upvotes >= 50:
            score += 1.0
        if comments >= 20:
            score += 1.0
            
        # Upvote ratio quality
        ratio = post.get('upvote_ratio', 0.5)
        if ratio >= 0.8:
            score += 1.5
        elif ratio >= 0.6:
            score += 0.5
            
        # Recent posts get slight boost
        created = datetime.fromisoformat(post.get('created_utc', '2020-01-01'))
        days_old = (datetime.now() - created).days
        if days_old <= 30:
            score += 0.5
            
        # Penalize deleted authors or low-quality indicators
        if post.get('author') in ['[deleted]', '[removed]']:
            score -= 1.0
            
        return max(0.0, score)
    
    def get_historical_posts(self, subreddit: str, limit: int = 100, min_quality_score: float = 3.0) -> List[Dict]:
        """Get high-quality historical posts from multiple time periods"""
        if subreddit in self.banned_subreddits:
            return []
            
        all_posts = []
        time_periods = ["year", "month", "week"]  # Get from different time periods
        
        for period in time_periods:
            try:
                posts = self.get_posts_from_subreddit(subreddit, limit//3, "top", period)
                filtered_posts = [p for p in posts if self.calculate_post_quality_score(p) >= min_quality_score]
                all_posts.extend(filtered_posts)
                self.logger.info(f"📊 r/{subreddit}: {len(filtered_posts)} quality posts from {period}")
                time.sleep(2)  # Delay between time periods
            except Exception as e:
                self.logger.warning(f"⚠️ Error getting {period} posts from r/{subreddit}: {e}")
                
        # Remove duplicates by ID
        seen_ids = set()
        unique_posts = []
        for post in all_posts:
            if post['id'] not in seen_ids:
                seen_ids.add(post['id'])
                unique_posts.append(post)
                
        return unique_posts[:limit]
    
    def scrape_subreddit_batch(self, subreddits: List[str], posts_per_subreddit: int = 100, 
                              min_quality_score: float = 3.0, use_historical: bool = True) -> int:
        """Scrape a batch of subreddits with quality filtering"""
        self.logger.info(f"🚀 Starting batch scraping of {len(subreddits)} subreddits")
        self.logger.info(f"Posts per subreddit: {posts_per_subreddit}, Min quality: {min_quality_score}")
        
        total_saved = 0
        successful_subreddits = 0
        
        for i, subreddit in enumerate(subreddits, 1):
            self.logger.info(f"📍 Processing {i}/{len(subreddits)}: r/{subreddit}")
            
            try:
                if use_historical:
                    posts = self.get_historical_posts(subreddit, posts_per_subreddit, min_quality_score)
                else:
                    posts = self.get_posts_from_subreddit(subreddit, posts_per_subreddit)
                    posts = [p for p in posts if self.calculate_post_quality_score(p) >= min_quality_score]
                
                saved_count = 0
                for post in posts:
                    saved_file = self.save_post_as_markdown(post)
                    if saved_file:
                        saved_count += 1
                        total_saved += 1
                
                if saved_count > 0:
                    successful_subreddits += 1
                    self.logger.info(f"✅ r/{subreddit}: {saved_count} quality posts saved")
                else:
                    self.logger.warning(f"⚠️ r/{subreddit}: No quality posts found")
                    
            except Exception as e:
                self.logger.error(f"❌ Error processing r/{subreddit}: {e}")
            
            # Progressive delay to avoid rate limits
            time.sleep(random.uniform(3, 8))
            
            # Progress report every 10 subreddits
            if i % 10 == 0:
                self.logger.info(f"📊 Progress: {i}/{len(subreddits)} subreddits, {total_saved} posts saved")
        
        self.logger.info(f"🎉 Batch complete: {successful_subreddits}/{len(subreddits)} subreddits, {total_saved} total posts")
        return total_saved
    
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
    """Main execution with enhanced options"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Reddit Scraper with Historical Data Collection')
    parser.add_argument('--posts', type=int, default=15, help='Posts per subreddit')
    parser.add_argument('--delay-min', type=int, default=3, help='Min delay between requests')
    parser.add_argument('--delay-max', type=int, default=10, help='Max delay between requests')
    parser.add_argument('--mode', choices=['standard', 'historical', 'batch'], default='standard', 
                       help='Scraping mode: standard (hot posts), historical (top posts from year/month/week), batch (all subreddits)')
    parser.add_argument('--quality-threshold', type=float, default=3.0, help='Minimum quality score for posts')
    parser.add_argument('--batch-size', type=int, default=10, help='Number of subreddits to process in batch mode')
    parser.add_argument('--subreddits', nargs='*', help='Specific subreddits to scrape (overrides default list)')
    
    args = parser.parse_args()
    
    scraper = RedditScraper(delay_range=(args.delay_min, args.delay_max))
    
    if args.mode == 'batch':
        # Mass scraping mode
        subreddits_to_scrape = args.subreddits if args.subreddits else TARGET_SUBREDDITS
        if args.batch_size > 0:
            subreddits_to_scrape = subreddits_to_scrape[:args.batch_size]
        
        total_posts = scraper.scrape_subreddit_batch(
            subreddits_to_scrape, 
            args.posts, 
            args.quality_threshold, 
            use_historical=(args.mode == 'historical')
        )
        print(f"🎉 Mass scraping completed: {total_posts} quality posts collected")
        
    elif args.mode == 'historical':
        # Historical mode - get top posts from different time periods
        total_saved = 0
        subreddits_to_scrape = args.subreddits if args.subreddits else TARGET_SUBREDDITS[:20]  # Limit to first 20 for testing
        
        for subreddit in subreddits_to_scrape:
            posts = scraper.get_historical_posts(subreddit, args.posts, args.quality_threshold)
            for post in posts:
                if scraper.save_post_as_markdown(post):
                    total_saved += 1
            time.sleep(random.uniform(2, 5))
        
        print(f"🎉 Historical scraping completed: {total_saved} quality posts collected")
        
    else:
        # Standard mode
        total_posts = scraper.scrape_all_subreddits(args.posts)
        print(f"🎉 Standard scraping completed: {total_posts} posts collected")


if __name__ == "__main__":
    main()