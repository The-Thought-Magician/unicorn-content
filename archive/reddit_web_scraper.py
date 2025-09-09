#!/usr/bin/env python3
"""
Reddit Web Scraper (Fallback Method)
Browser-based scraping for when RSS and API are insufficient
Follows CLAUDE.md specifications with anti-detection measures
"""

import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import time
import random
import re
import os
from pathlib import Path
from typing import List, Dict, Optional
import urllib.parse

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

class RedditWebScraper:
    def __init__(self, output_dir="01-research-raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Configure session with anti-detection measures"""
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_subreddit_posts(self, subreddit: str, sort: str = 'hot') -> List[Dict]:
        """Scrape posts from old.reddit.com for better parsing"""
        url = f"https://old.reddit.com/r/{subreddit}/{sort}.json"
        
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            posts = []
            
            if 'data' in data and 'children' in data['data']:
                for post in data['data']['children']:
                    post_data = post['data']
                    
                    # Skip stickied posts
                    if post_data.get('stickied', False):
                        continue
                    
                    # Skip removed/deleted posts
                    if post_data.get('removed_by_category'):
                        continue
                    
                    posts.append(self.extract_post_data(post_data, subreddit))
            
            return posts
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching r/{subreddit}: {e}")
            # Fallback to HTML scraping
            return self.scrape_html_fallback(subreddit, sort)
        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error for r/{subreddit}: {e}")
            return self.scrape_html_fallback(subreddit, sort)
    
    def scrape_html_fallback(self, subreddit: str, sort: str = 'hot') -> List[Dict]:
        """Fallback HTML scraping when JSON fails"""
        url = f"https://old.reddit.com/r/{subreddit}/{sort}"
        
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            posts = []
            
            for post_element in soup.find_all('div', class_='thing'):
                try:
                    post_data = self.extract_html_post_data(post_element, subreddit)
                    if post_data:
                        posts.append(post_data)
                except Exception as e:
                    continue
            
            return posts
            
        except Exception as e:
            print(f"❌ HTML scraping failed for r/{subreddit}: {e}")
            return []
    
    def extract_post_data(self, post_data: Dict, subreddit: str) -> Dict:
        """Extract data from Reddit JSON API response"""
        return {
            'id': post_data.get('id', ''),
            'title': post_data.get('title', ''),
            'url': f"https://reddit.com{post_data.get('permalink', '')}",
            'author': post_data.get('author', 'unknown'),
            'score': post_data.get('score', 0),
            'upvote_ratio': post_data.get('upvote_ratio', 0),
            'num_comments': post_data.get('num_comments', 0),
            'created_utc': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
            'selftext': post_data.get('selftext', ''),
            'subreddit': subreddit,
            'flair': post_data.get('link_flair_text'),
            'domain': post_data.get('domain', ''),
            'is_self': post_data.get('is_self', False),
            'over_18': post_data.get('over_18', False)
        }
    
    def extract_html_post_data(self, post_element, subreddit: str) -> Optional[Dict]:
        """Extract data from HTML elements"""
        try:
            # Get basic elements
            title_element = post_element.find('a', class_='title')
            if not title_element:
                return None
            
            title = title_element.get_text(strip=True)
            post_url = title_element.get('href', '')
            
            # Make URL absolute if relative
            if post_url.startswith('/'):
                post_url = f"https://reddit.com{post_url}"
            
            # Extract post ID from URL
            post_id_match = re.search(r'/comments/([a-z0-9]+)/', post_url)
            post_id = post_id_match.group(1) if post_id_match else ''
            
            # Get score
            score_element = post_element.find('div', class_='score')
            score = 0
            if score_element:
                score_text = score_element.get('title', '0')
                try:
                    score = int(score_text.replace(',', ''))
                except:
                    score = 0
            
            # Get comment count
            comments_element = post_element.find('a', class_='comments')
            num_comments = 0
            if comments_element:
                comment_text = comments_element.get_text()
                comment_match = re.search(r'(\d+)', comment_text.replace(',', ''))
                if comment_match:
                    num_comments = int(comment_match.group(1))
            
            # Get author
            author_element = post_element.find('a', class_='author')
            author = author_element.get_text(strip=True) if author_element else 'unknown'
            
            # Get timestamp
            time_element = post_element.find('time')
            created_utc = datetime.now().isoformat()
            if time_element and time_element.get('datetime'):
                created_utc = time_element.get('datetime')
            
            return {
                'id': post_id,
                'title': title,
                'url': post_url,
                'author': author,
                'score': score,
                'upvote_ratio': 0.5,  # Not available in HTML
                'num_comments': num_comments,
                'created_utc': created_utc,
                'selftext': '',  # Need separate request to get content
                'subreddit': subreddit,
                'flair': None,
                'domain': '',
                'is_self': '/comments/' in post_url,
                'over_18': False
            }
            
        except Exception as e:
            return None
    
    def get_post_content(self, post_url: str) -> str:
        """Get full post content from individual post page"""
        try:
            # Convert to old.reddit for easier parsing
            if 'reddit.com' in post_url:
                post_url = post_url.replace('www.reddit.com', 'old.reddit.com')
            
            response = self.session.get(post_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the post content
            content_element = soup.find('div', class_='usertext-body')
            if content_element:
                # Get text content and clean it up
                content = content_element.get_text(strip=True)
                return content
            
            return ""
            
        except Exception as e:
            return ""
    
    def analyze_business_relevance(self, post_data: Dict) -> Dict:
        """Analyze post for business relevance and priority"""
        title = post_data.get('title', '').lower()
        content = post_data.get('selftext', '').lower()
        combined_text = f"{title} {content}"
        
        # Business keywords for relevance scoring
        business_keywords = {
            'high_value': ['startup', 'business', 'entrepreneur', 'funding', 'investment', 'revenue', 'profit'],
            'medium_value': ['marketing', 'sales', 'customer', 'product', 'service', 'strategy'],
            'problem_indicators': ['problem', 'issue', 'challenge', 'help', 'stuck', 'need advice', 'struggling'],
            'opportunity_indicators': ['opportunity', 'idea', 'new', 'innovative', 'solution', 'market gap']
        }
        
        relevance_score = 0
        
        # Calculate relevance score
        for keyword in business_keywords['high_value']:
            if keyword in combined_text:
                relevance_score += 3
        
        for keyword in business_keywords['medium_value']:
            if keyword in combined_text:
                relevance_score += 2
        
        for keyword in business_keywords['problem_indicators']:
            if keyword in combined_text:
                relevance_score += 2
        
        for keyword in business_keywords['opportunity_indicators']:
            if keyword in combined_text:
                relevance_score += 3
        
        # Boost score based on engagement
        engagement_boost = min(post_data.get('score', 0) / 10, 10) + min(post_data.get('num_comments', 0) / 5, 10)
        relevance_score += engagement_boost
        
        return {
            'relevance_score': relevance_score,
            'has_business_keywords': relevance_score > 0,
            'engagement_level': 'high' if engagement_boost > 10 else 'medium' if engagement_boost > 5 else 'low'
        }
    
    def generate_filename(self, post_data: Dict) -> str:
        """Generate filename following CLAUDE.md naming convention"""
        try:
            date = datetime.fromisoformat(post_data['created_utc']).strftime('%Y-%m-%d')
        except:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # Generate topic keywords from title
        title_words = re.findall(r'\b\w+\b', post_data['title'].lower())
        stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'her', 'was', 'one', 'our', 'had', 'but', 'now', 'new', 'has', 'how', 'its', 'did', 'get', 'may', 'him', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use'}
        
        topic_keywords = [word for word in title_words if len(word) > 3 and word not in stop_words][:3]
        topic = '-'.join(topic_keywords) if topic_keywords else 'discussion'
        
        # Determine post type
        title_lower = post_data['title'].lower()
        if '?' in post_data['title'] or any(word in title_lower for word in ['how', 'what', 'why', 'where', 'when']):
            post_type = 'question'
        elif any(word in title_lower for word in ['advice', 'help', 'need', 'looking']):
            post_type = 'advice'
        elif any(word in title_lower for word in ['story', 'experience', 'journey', 'my']):
            post_type = 'story'
        else:
            post_type = 'discussion'
        
        filename = f"{date}_{post_data['subreddit']}_{topic}_{post_type}_web.md"
        filename = re.sub(r'[^\w\-_.]', '-', filename)
        return filename
    
    def create_markdown_content(self, post_data: Dict, analysis: Dict) -> str:
        """Create markdown content following CLAUDE.md template"""
        content = f"""# {post_data['title']}

**Source**: {post_data['url']}
**Subreddit**: r/{post_data['subreddit']}
**Date Collected**: {datetime.now().strftime('%Y-%m-%d')}
**Original Author**: u/{post_data['author']}
**Posted**: {post_data['created_utc']}
**Post ID**: {post_data['id']}

## Engagement Metrics
- **Score**: {post_data['score']}
- **Comments**: {post_data['num_comments']}
- **Upvote Ratio**: {post_data.get('upvote_ratio', 'N/A')}
- **Domain**: {post_data.get('domain', 'reddit.com')}

## Web Scraping Analysis
- **Business Relevance Score**: {analysis['relevance_score']:.1f}
- **Has Business Keywords**: {'Yes' if analysis['has_business_keywords'] else 'No'}
- **Engagement Level**: {analysis['engagement_level'].title()}

## Original Post
{post_data['selftext'] if post_data['selftext'] else '*[Link post or content requires separate fetch]*'}

## Manual Analysis (Fill in during review)

### Pain Points Identified
<!-- Extract specific problems mentioned -->
- 

### Business Challenges Highlighted  
<!-- Note business challenges discussed -->
- 

### Market Opportunities
<!-- Business or content opportunities identified -->
- 

### Potential Content Ideas
<!-- What content could address these issues -->
- 

### Research Questions Generated
<!-- What needs deeper investigation -->
- 

### Content Strategy Notes
<!-- How this could inform content creation -->
- Lead magnet opportunity: 
- Newsletter topic potential: 
- Handbook chapter relevance: 

---
*Collected via web scraping with business relevance analysis*
*Relevance Score: {analysis['relevance_score']:.1f} (Higher scores indicate better content opportunities)*
*Note: This method is used as fallback when RSS and API are insufficient*
"""
        return content
    
    def scrape_subreddit(self, subreddit: str, limit: int = 25) -> int:
        """Scrape a single subreddit with business relevance filtering"""
        print(f"Web scraping r/{subreddit}...")
        
        posts = self.get_subreddit_posts(subreddit, 'hot')
        saved_count = 0
        
        for post_data in posts[:limit]:
            try:
                # Skip if file already exists
                filename = self.generate_filename(post_data)
                filepath = self.output_dir / filename
                if filepath.exists():
                    continue
                
                # Analyze business relevance
                analysis = self.analyze_business_relevance(post_data)
                
                # Only save posts with business relevance
                if analysis['relevance_score'] > 5:
                    # Get full content for self posts if needed
                    if post_data['is_self'] and not post_data['selftext']:
                        post_data['selftext'] = self.get_post_content(post_data['url'])
                        time.sleep(random.uniform(1, 3))  # Extra delay for content fetch
                    
                    markdown_content = self.create_markdown_content(post_data, analysis)
                    
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(markdown_content)
                    
                    saved_count += 1
                    print(f"  ✅ Saved (Relevance: {analysis['relevance_score']:.1f}): {post_data['title'][:50]}...")
                
            except Exception as e:
                print(f"  ❌ Error processing post: {e}")
                continue
        
        print(f"  Completed r/{subreddit}: {saved_count} relevant posts saved")
        return saved_count
    
    def scrape_all_subreddits(self, posts_per_subreddit: int = 25):
        """Scrape all target subreddits with anti-detection measures"""
        print("Starting Reddit web scraping (fallback method)...")
        print(f"Target subreddits: {', '.join(TARGET_SUBREDDITS)}")
        print(f"Posts per subreddit: {posts_per_subreddit}")
        print(f"Output directory: {self.output_dir}")
        print("⚠️  Using anti-detection measures and respectful delays")
        print("-" * 60)
        
        total_saved = 0
        
        for i, subreddit in enumerate(TARGET_SUBREDDITS):
            try:
                # Rotate User-Agent occasionally
                if i % 2 == 0:
                    self.setup_session()
                
                saved_count = self.scrape_subreddit(subreddit, posts_per_subreddit)
                total_saved += saved_count
                
                # Variable delay between subreddits (3-10 seconds)
                delay = random.uniform(3, 10)
                print(f"  ⏳ Waiting {delay:.1f}s before next subreddit...")
                time.sleep(delay)
                
            except Exception as e:
                print(f"❌ Error processing r/{subreddit}: {e}")
                continue
        
        print("-" * 60)
        print(f"✅ Web scraping completed. Total relevant posts saved: {total_saved}")
        
        self.generate_scraping_report(total_saved)
        return total_saved
    
    def generate_scraping_report(self, total_saved: int):
        """Generate web scraping report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / f"web_scraping_report_{timestamp}.md"
        
        report_content = f"""# Reddit Web Scraping Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- **Total subreddits processed**: {len(TARGET_SUBREDDITS)}
- **Total relevant posts saved**: {total_saved}
- **Output directory**: {self.output_dir}
- **Scraping method**: Web scraping (HTML + JSON fallback)

## Anti-Detection Measures
- ✅ Rotating User-Agents
- ✅ Random delays (3-10 seconds between subreddits)
- ✅ Respectful request timing
- ✅ JSON API preferred, HTML fallback

## Business Relevance Filtering
- **Relevance Score Calculation**: Based on business keywords + engagement
- **Minimum Score**: 5.0 (only saves business-relevant posts)
- **Keyword Categories**: High-value, medium-value, problems, opportunities

## Subreddits Processed
{chr(10).join(f'- r/{sub}' for sub in TARGET_SUBREDDITS)}

## Features
- Business relevance scoring
- Engagement level analysis  
- Full content extraction for self-posts
- Template structure for manual analysis

## Usage Notes
- This is a **fallback method** - use RSS and API first when possible
- Posts include business relevance scores for prioritization
- Higher relevance scores indicate better content opportunities
- Manual analysis templates included in each file

## Next Steps
1. Review posts with relevance scores > 10
2. Look for recurring business themes
3. Extract high-value insights for content creation
4. Use data for Gemini deep-research analysis

## Compliance Notes
- Respectful scraping with appropriate delays
- Uses publicly available data only
- Includes proper attribution and source links
- Focused on problem identification, not content copying
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            print(f"📊 Web scraping report saved: {report_file}")
        except Exception as e:
            print(f"❌ Error saving report: {e}")

def main():
    """Main execution function"""
    print("🕷️  Reddit Web Scraper (Fallback Method)")
    print("Use this when RSS feeds and API are insufficient")
    print()
    
    scraper = RedditWebScraper()
    total_saved = scraper.scrape_all_subreddits(posts_per_subreddit=25)
    
    if total_saved > 0:
        print(f"\n✅ Success! {total_saved} business-relevant posts saved to {scraper.output_dir}/")
        print("📊 Posts include business relevance scores for prioritization")
        print("🎯 Focus on posts with relevance scores > 10 for content creation")
        print("🔄 Next: Use this data with Gemini for comprehensive research analysis")
        print("\n💡 Recommendation: Use RSS or API methods for regular collection")
    else:
        print("\n⚠️  No relevant posts found. Check subreddit activity or lower relevance threshold.")

if __name__ == "__main__":
    main()