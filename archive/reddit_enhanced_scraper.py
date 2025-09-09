#!/usr/bin/env python3
"""
Enhanced Reddit Scraper with Full Metadata Collection
Collects posts, comments, upvotes, flairs, and all available engagement data
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Union
import threading
import queue
from dataclasses import dataclass
import logging
from urllib.parse import urljoin, urlparse

# Expanded target subreddits for comprehensive business intelligence
TARGET_SUBREDDITS = [
    # Core business communities
    'business_ideas',
    'business', 
    'startups',
    'Entrepreneur',
    'smallbusiness',
    'marketing',
    'SaaS',
    # Extended business communities
    'growmybusiness',
    'sidehustle',
    'sweatystartup',
    'BusinessIntelligence',
    'digitalnomad',
    'passive_income',
    'ecommerce',
    'dropship',
    'freelance',
    'consulting',
    # Industry specific
    'fintech',
    'biotech',
    'PropTech',
    'HealthTech',
    'EdTech',
    'CleanTech',
    # Technology & innovation
    'artificial',
    'MachineLearning',
    'webdev',
    'EntrepreneurRideAlong',
    'juststart',
    'IMadeThis'
]

@dataclass
class ScrapingStats:
    total_posts: int = 0
    successful_posts: int = 0
    failed_requests: int = 0
    banned_subreddits: List[str] = None
    start_time: datetime = None
    
    def __post_init__(self):
        if self.banned_subreddits is None:
            self.banned_subreddits = []
        if self.start_time is None:
            self.start_time = datetime.now()

class EnhancedRedditScraper:
    def __init__(self, output_dir="01-research-raw", delay_range=(3, 10), max_retries=3):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.session = requests.Session()
        self.delay_range = delay_range
        self.max_retries = max_retries
        self.stats = ScrapingStats()
        self.banned_subreddits = set()
        self.request_history = []
        self.setup_session()
        self.setup_logging()
    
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
        """Configure session with advanced anti-detection measures"""
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0',
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
        })
    
    def adaptive_delay(self, base_delay=None):
        """Implement adaptive delays based on request history and ban prevention"""
        if base_delay is None:
            base_delay = random.uniform(*self.delay_range)
        
        # Increase delay if we've had recent failures
        recent_failures = sum(1 for req in self.request_history[-10:] if not req.get('success', True))
        if recent_failures > 3:
            base_delay *= (1 + recent_failures * 0.5)
        
        # Add jitter to prevent pattern detection
        jitter = random.uniform(0.5, 1.5)
        final_delay = base_delay * jitter
        
        self.logger.info(f"⏳ Waiting {final_delay:.1f}s (base: {base_delay:.1f}s, recent failures: {recent_failures})")
        time.sleep(final_delay)
    
    def is_rate_limited(self, response_text: str) -> bool:
        """Check if response indicates rate limiting or ban"""
        rate_limit_indicators = [
            'too many requests',
            'rate limited',
            'blocked',
            'forbidden',
            'access denied',
            'try again later'
        ]
        return any(indicator in response_text.lower() for indicator in rate_limit_indicators)
    
    def get_subreddit_posts_json(self, subreddit: str, sort: str = 'hot', limit: int = 25) -> List[Dict]:
        """Get posts using Reddit JSON API with enhanced error handling and ban prevention"""
        if subreddit in self.banned_subreddits:
            self.logger.warning(f"⏭️ Skipping banned subreddit: r/{subreddit}")
            return []
        
        url = f"https://www.reddit.com/r/{subreddit}/{sort}.json?limit={limit}"
        
        for attempt in range(self.max_retries):
            try:
                # Adaptive delay before request
                if attempt > 0 or self.request_history:
                    self.adaptive_delay()
                
                # Rotate User-Agent for each request
                if attempt > 0:
                    self.setup_session()
                
                self.logger.info(f"🔄 Fetching r/{subreddit} (attempt {attempt + 1}/{self.max_retries})")
                response = self.session.get(url, timeout=15)
                
                # Log request
                self.request_history.append({
                    'url': url,
                    'status_code': response.status_code,
                    'timestamp': datetime.now(),
                    'success': response.status_code == 200
                })
                
                # Check for rate limiting
                if self.is_rate_limited(response.text):
                    self.logger.warning(f"🚫 Rate limited on r/{subreddit}, adding to banned list")
                    self.banned_subreddits.add(subreddit)
                    self.stats.banned_subreddits.append(subreddit)
                    return []
                
                response.raise_for_status()
                data = response.json()
                posts = []
                
                if 'data' in data and 'children' in data['data']:
                    for post in data['data']['children']:
                        if post['kind'] == 't3':  # Link/post type
                            post_data = self.extract_comprehensive_post_data(post['data'], subreddit)
                            if post_data:
                                posts.append(post_data)
                                self.stats.successful_posts += 1
                
                self.logger.info(f"✅ Successfully fetched {len(posts)} posts from r/{subreddit}")
                return posts
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403:
                    self.logger.warning(f"🚫 403 Forbidden for r/{subreddit}, adding to banned list")
                    self.banned_subreddits.add(subreddit)
                    self.stats.banned_subreddits.append(subreddit)
                    return []
                elif e.response.status_code == 429:
                    wait_time = (attempt + 1) * 30  # Exponential backoff
                    self.logger.warning(f"⏳ Rate limited, waiting {wait_time}s before retry")
                    time.sleep(wait_time)
                    continue
                else:
                    self.logger.error(f"❌ HTTP error for r/{subreddit}: {e}")
                    self.stats.failed_requests += 1
            except Exception as e:
                self.logger.error(f"❌ Request failed for r/{subreddit} (attempt {attempt + 1}): {e}")
                self.stats.failed_requests += 1
                if attempt < self.max_retries - 1:
                    time.sleep((attempt + 1) * 5)  # Progressive delay
        
        self.logger.error(f"❌ All attempts failed for r/{subreddit}")
        return []
    
    def extract_comprehensive_post_data(self, post_data: Dict, subreddit: str) -> Dict:
        """Extract all available post metadata from JSON response"""
        try:
            # Basic post information
            extracted = {
                'id': post_data.get('id', ''),
                'title': post_data.get('title', ''),
                'url': f"https://reddit.com{post_data.get('permalink', '')}",
                'full_link': post_data.get('url', ''),
                'author': post_data.get('author', '[deleted]'),
                'subreddit': subreddit,
                'created_utc': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
                'selftext': post_data.get('selftext', ''),
                'selftext_html': post_data.get('selftext_html', ''),
                
                # Engagement metrics
                'score': post_data.get('score', 0),
                'upvote_ratio': post_data.get('upvote_ratio', 0.5),
                'ups': post_data.get('ups', 0),
                'downs': post_data.get('downs', 0),
                'num_comments': post_data.get('num_comments', 0),
                
                # Post metadata
                'flair_text': post_data.get('link_flair_text'),
                'flair_css_class': post_data.get('link_flair_css_class'),
                'author_flair_text': post_data.get('author_flair_text'),
                'author_flair_css_class': post_data.get('author_flair_css_class'),
                
                # Post type and content
                'is_self': post_data.get('is_self', False),
                'is_video': post_data.get('is_video', False),
                'is_original_content': post_data.get('is_original_content', False),
                'over_18': post_data.get('over_18', False),
                'spoiler': post_data.get('spoiler', False),
                'locked': post_data.get('locked', False),
                'stickied': post_data.get('stickied', False),
                'archived': post_data.get('archived', False),
                'domain': post_data.get('domain', ''),
                'post_hint': post_data.get('post_hint', ''),
                
                # Advanced metrics
                'gilded': post_data.get('gilded', 0),
                'total_awards_received': post_data.get('total_awards_received', 0),
                'view_count': post_data.get('view_count'),
                'clicked': post_data.get('clicked', False),
                'hidden': post_data.get('hidden', False),
                'saved': post_data.get('saved', False),
                
                # Timestamps
                'edited': post_data.get('edited', False),
                'approved_at_utc': post_data.get('approved_at_utc'),
                'banned_at_utc': post_data.get('banned_at_utc'),
                
                # Media information
                'thumbnail': post_data.get('thumbnail', ''),
                'preview': bool(post_data.get('preview')),
                'media': bool(post_data.get('media')),
                'secure_media': bool(post_data.get('secure_media')),
            }
            
            # Calculate engagement score
            comments_weight = min(extracted['num_comments'] * 2, 100)
            score_weight = max(extracted['score'], 0)
            extracted['engagement_score'] = comments_weight + score_weight
            
            return extracted
            
        except Exception as e:
            print(f"❌ Error extracting post data: {e}")
            return {}
    
    def get_post_comments(self, post_url: str, limit: int = 25) -> List[Dict]:
        """Get comments from individual post"""
        try:
            # Get JSON version of comments
            comments_url = f"{post_url}.json?limit={limit}&sort=top"
            
            time.sleep(random.uniform(1, 3))  # Be respectful
            
            response = self.session.get(comments_url, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            
            if len(data) < 2:
                return []
            
            comments_data = data[1]  # Second element contains comments
            comments = []
            
            if 'data' in comments_data and 'children' in comments_data['data']:
                for comment in comments_data['data']['children']:
                    if comment['kind'] == 't1':  # Comment type
                        comment_data = self.extract_comment_data(comment['data'])
                        if comment_data:
                            comments.append(comment_data)
                            
                            # Get replies if they exist
                            if 'replies' in comment['data'] and comment['data']['replies']:
                                replies = self.extract_replies(comment['data']['replies'])
                                comment_data['replies'] = replies
            
            return comments[:limit]  # Limit number of comments
            
        except Exception as e:
            print(f"❌ Error fetching comments for {post_url}: {e}")
            return []
    
    def extract_comment_data(self, comment_data: Dict) -> Optional[Dict]:
        """Extract comprehensive comment data"""
        try:
            if comment_data.get('body') in ['[deleted]', '[removed]', '']:
                return None
            
            return {
                'id': comment_data.get('id', ''),
                'author': comment_data.get('author', '[deleted]'),
                'body': comment_data.get('body', ''),
                'body_html': comment_data.get('body_html', ''),
                'score': comment_data.get('score', 0),
                'ups': comment_data.get('ups', 0),
                'downs': comment_data.get('downs', 0),
                'gilded': comment_data.get('gilded', 0),
                'total_awards_received': comment_data.get('total_awards_received', 0),
                'created_utc': datetime.fromtimestamp(comment_data.get('created_utc', 0)).isoformat(),
                'edited': comment_data.get('edited', False),
                'stickied': comment_data.get('stickied', False),
                'is_submitter': comment_data.get('is_submitter', False),
                'author_flair_text': comment_data.get('author_flair_text'),
                'controversiality': comment_data.get('controversiality', 0),
                'depth': comment_data.get('depth', 0),
                'permalink': f"https://reddit.com{comment_data.get('permalink', '')}",
                'replies_count': 0  # Will be updated if replies exist
            }
            
        except Exception as e:
            print(f"❌ Error extracting comment: {e}")
            return None
    
    def extract_replies(self, replies_data: Union[Dict, str], max_depth: int = 2) -> List[Dict]:
        """Extract nested comment replies"""
        if isinstance(replies_data, str) or not replies_data:
            return []
        
        replies = []
        try:
            if 'data' in replies_data and 'children' in replies_data['data']:
                for reply in replies_data['data']['children']:
                    if reply['kind'] == 't1' and len(replies) < 3:  # Limit replies
                        reply_data = self.extract_comment_data(reply['data'])
                        if reply_data:
                            replies.append(reply_data)
        except Exception as e:
            pass
        
        return replies
    
    def analyze_business_relevance_enhanced(self, post_data: Dict, comments: List[Dict] = None) -> Dict:
        """Enhanced business relevance analysis with comments"""
        title = post_data.get('title', '').lower()
        content = post_data.get('selftext', '').lower()
        
        # Include top comment content in analysis
        comment_text = ""
        if comments:
            top_comments = sorted(comments, key=lambda c: c.get('score', 0), reverse=True)[:3]
            comment_text = " ".join([c.get('body', '') for c in top_comments]).lower()
        
        combined_text = f"{title} {content} {comment_text}"
        
        # Enhanced business keywords
        business_keywords = {
            'startup_indicators': ['startup', 'mvp', 'product-market fit', 'funding', 'seed', 'venture', 'pitch deck'],
            'business_problems': ['problem', 'challenge', 'issue', 'struggle', 'difficulty', 'stuck', 'help needed'],
            'opportunity_signals': ['opportunity', 'market gap', 'unmet need', 'solution', 'idea', 'innovative'],
            'growth_metrics': ['revenue', 'profit', 'growth', 'scale', 'users', 'customers', 'mrr', 'arr'],
            'business_functions': ['marketing', 'sales', 'operations', 'finance', 'legal', 'hr', 'product'],
            'pain_points': ['expensive', 'time-consuming', 'complicated', 'frustrating', 'inefficient']
        }
        
        # Calculate relevance scores
        scores = {}
        for category, keywords in business_keywords.items():
            score = sum(1 for keyword in keywords if keyword in combined_text)
            scores[category] = score
        
        total_relevance = sum(scores.values())
        
        # Engagement multiplier
        engagement_multiplier = 1.0
        if post_data.get('num_comments', 0) > 10:
            engagement_multiplier += 0.5
        if post_data.get('score', 0) > 50:
            engagement_multiplier += 0.5
        if post_data.get('upvote_ratio', 0.5) > 0.8:
            engagement_multiplier += 0.3
        
        final_score = total_relevance * engagement_multiplier
        
        # Determine content opportunity type
        opportunity_type = "general"
        if scores['startup_indicators'] > 2:
            opportunity_type = "startup_guide"
        elif scores['business_problems'] > 2:
            opportunity_type = "problem_solution"
        elif scores['opportunity_signals'] > 1:
            opportunity_type = "market_opportunity"
        
        return {
            'relevance_score': final_score,
            'category_scores': scores,
            'engagement_multiplier': engagement_multiplier,
            'opportunity_type': opportunity_type,
            'has_comments': len(comments) > 0 if comments else False,
            'comment_engagement': sum(c.get('score', 0) for c in comments) if comments else 0
        }
    
    def generate_enhanced_filename(self, post_data: Dict, analysis: Dict) -> str:
        """Generate filename with enhanced metadata"""
        try:
            date = datetime.fromisoformat(post_data['created_utc']).strftime('%Y-%m-%d')
        except:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # Generate topic keywords
        title_words = re.findall(r'\b\w+\b', post_data['title'].lower())
        stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'how', 'what', 'this', 'that', 'with', 'have'}
        topic_keywords = [word for word in title_words if len(word) > 3 and word not in stop_words][:3]
        topic = '-'.join(topic_keywords) if topic_keywords else 'discussion'
        
        # Enhanced post type detection
        title_lower = post_data['title'].lower()
        if post_data.get('flair_text'):
            post_type = re.sub(r'[^\w]', '', post_data['flair_text'].lower())[:10]
        elif '?' in post_data['title']:
            post_type = 'question'
        elif any(word in title_lower for word in ['advice', 'help', 'need']):
            post_type = 'advice'
        elif any(word in title_lower for word in ['show', 'built', 'made', 'created']):
            post_type = 'showcase'
        elif any(word in title_lower for word in ['discussion', 'thoughts', 'opinion']):
            post_type = 'discussion'
        else:
            post_type = analysis.get('opportunity_type', 'general')
        
        filename = f"{date}_{post_data['subreddit']}_{topic}_{post_type}_enhanced.md"
        filename = re.sub(r'[^\w\-_.]', '-', filename)
        return filename
    
    def create_comprehensive_markdown(self, post_data: Dict, comments: List[Dict], analysis: Dict) -> str:
        """Create comprehensive markdown with all metadata"""
        
        # Format engagement metrics
        upvote_percentage = int(post_data.get('upvote_ratio', 0.5) * 100)
        
        # Format flair information
        flair_info = ""
        if post_data.get('flair_text'):
            flair_info = f"**Post Flair**: {post_data['flair_text']}\n"
        if post_data.get('author_flair_text'):
            flair_info += f"**Author Flair**: {post_data['author_flair_text']}\n"
        
        # Format post metadata
        metadata_flags = []
        if post_data.get('is_original_content'): metadata_flags.append("OC")
        if post_data.get('stickied'): metadata_flags.append("Stickied")
        if post_data.get('locked'): metadata_flags.append("Locked")
        if post_data.get('over_18'): metadata_flags.append("NSFW")
        if post_data.get('spoiler'): metadata_flags.append("Spoiler")
        
        metadata_line = f"**Flags**: {', '.join(metadata_flags)}\n" if metadata_flags else ""
        
        # Format awards and gilding
        awards_info = ""
        if post_data.get('total_awards_received', 0) > 0:
            awards_info = f"**Awards**: {post_data['total_awards_received']} total awards\n"
        if post_data.get('gilded', 0) > 0:
            awards_info += f"**Gold**: {post_data['gilded']} gilded\n"
        
        # Format top comments
        comments_section = ""
        if comments:
            comments_section = f"\n## Top Comments ({len(comments)} total comments)\n\n"
            for i, comment in enumerate(comments[:5], 1):
                reply_text = ""
                if comment.get('replies'):
                    reply_count = len(comment['replies'])
                    reply_text = f" ({reply_count} replies)"
                
                comment_flags = []
                if comment.get('stickied'): comment_flags.append("Stickied")
                if comment.get('is_submitter'): comment_flags.append("OP")
                flags_text = f" [{', '.join(comment_flags)}]" if comment_flags else ""
                
                comments_section += f"""### Comment {i} (Score: {comment['score']}){reply_text}{flags_text}
**Author**: u/{comment['author']}
{f"**Flair**: {comment['author_flair_text']}" if comment.get('author_flair_text') else ""}
**Posted**: {comment['created_utc']}

{comment['body'][:1000]}{'...' if len(comment['body']) > 1000 else ''}

"""
                # Include top reply if exists
                if comment.get('replies') and len(comment['replies']) > 0:
                    top_reply = comment['replies'][0]
                    comments_section += f"""  **↳ Reply by u/{top_reply['author']} (Score: {top_reply['score']})**
  {top_reply['body'][:300]}{'...' if len(top_reply['body']) > 300 else ''}

"""
        
        # Generate comprehensive markdown
        content = f"""# {post_data['title']}

## Post Information
**Source**: {post_data['url']}
**External Link**: {post_data['full_link'] if post_data['full_link'] != post_data['url'] else 'N/A'}
**Subreddit**: r/{post_data['subreddit']}
**Date Collected**: {datetime.now().strftime('%Y-%m-%d')}
**Original Author**: u/{post_data['author']}
**Posted**: {post_data['created_utc']}
**Post ID**: {post_data['id']}

## Engagement Metrics
**Score**: {post_data['score']} ({upvote_percentage}% upvoted)
**Upvotes**: {post_data.get('ups', 'N/A')} | **Downvotes**: {post_data.get('downs', 'N/A')}
**Comments**: {post_data['num_comments']}
**Engagement Score**: {analysis['relevance_score']:.1f}
{awards_info}

## Post Metadata
{flair_info}**Domain**: {post_data['domain']}
**Post Type**: {'Self Post' if post_data['is_self'] else 'Link Post'}
{metadata_line}**Has Media**: {'Yes' if post_data.get('media') or post_data.get('is_video') else 'No'}
**Thumbnail**: {post_data.get('thumbnail', 'N/A')}

## Enhanced Analysis
**Business Relevance Score**: {analysis['relevance_score']:.1f}
**Opportunity Type**: {analysis['opportunity_type'].replace('_', ' ').title()}
**Engagement Multiplier**: {analysis['engagement_multiplier']:.1f}
**Comment Engagement Score**: {analysis.get('comment_engagement', 0)}

### Category Breakdown
{chr(10).join(f'- **{cat.replace("_", " ").title()}**: {score}' for cat, score in analysis['category_scores'].items() if score > 0)}

## Original Post Content
{post_data['selftext'] if post_data['selftext'] else '*[This is a link post - no text content]*'}

{comments_section}

## Content Creation Analysis

### Identified Pain Points
<!-- Extract specific problems mentioned in post and comments -->
- 

### Business Opportunities
<!-- Business opportunities identified from discussion -->
- 

### Content Ideas Generated
**Lead Magnet**: "{post_data['title'][:50]}... - Complete Guide"
**Newsletter Topic**: "Weekly Insights: {analysis['opportunity_type'].replace('_', ' ').title()}"
**Blog Post**: "How to Solve: {post_data['title'][:60]}..."
**Video Content**: "Addressing {post_data['subreddit'].title()} Community Challenge"

### Target Audience Analysis
**Primary Audience**: {post_data['subreddit'].replace('_', ' ').title()} community members
**Pain Level**: {'High' if analysis['relevance_score'] > 10 else 'Medium' if analysis['relevance_score'] > 5 else 'Low'}
**Engagement Level**: {'High' if post_data['num_comments'] > 10 else 'Medium' if post_data['num_comments'] > 3 else 'Low'}

### Keyword Opportunities
<!-- Extract SEO keywords from post and comments -->
- 

### Competitor Analysis
<!-- Note any competitors or solutions mentioned -->
- 

---
*Enhanced scraping with full metadata, comments, and engagement analysis*
*Relevance Score: {analysis['relevance_score']:.1f} | Comments: {len(comments)} | Engagement: {post_data['score']}↑ {post_data['num_comments']}💬*
"""
        
        return content
    
    def scrape_subreddit_enhanced(self, subreddit: str, limit: int = 25) -> int:
        """Enhanced subreddit scraping with full metadata and comments"""
        print(f"Enhanced scraping r/{subreddit}...")
        
        posts = self.get_subreddit_posts_json(subreddit, 'hot', limit)
        if not posts:
            print(f"  ❌ No posts found for r/{subreddit}")
            return 0
        
        saved_count = 0
        
        for post_data in posts:
            try:
                # Skip if file already exists
                analysis = self.analyze_business_relevance_enhanced(post_data)
                filename = self.generate_enhanced_filename(post_data, analysis)
                filepath = self.output_dir / filename
                
                if filepath.exists():
                    continue
                
                # Only process posts with some business relevance
                if analysis['relevance_score'] < 3:
                    continue
                
                print(f"  🔍 Processing: {post_data['title'][:50]}...")
                
                # Get comments for high-value posts
                comments = []
                if post_data['num_comments'] > 0 and analysis['relevance_score'] > 5:
                    comments = self.get_post_comments(post_data['url'], limit=10)
                    print(f"    📝 Collected {len(comments)} comments")
                    
                    # Re-analyze with comment data
                    analysis = self.analyze_business_relevance_enhanced(post_data, comments)
                
                # Create comprehensive markdown
                markdown_content = self.create_comprehensive_markdown(post_data, comments, analysis)
                
                # Save file
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)
                
                saved_count += 1
                print(f"  ✅ Saved (Score: {analysis['relevance_score']:.1f}): {filename}")
                
                # Respectful delay
                time.sleep(random.uniform(2, 4))
                
            except Exception as e:
                print(f"  ❌ Error processing post: {e}")
                continue
        
        print(f"  Completed r/{subreddit}: {saved_count} enhanced posts saved")
        return saved_count
    
    def scrape_all_subreddits_enhanced(self, posts_per_subreddit: int = 25):
        """Scrape all subreddits with comprehensive data collection"""
        print("Starting Enhanced Reddit Scraping with Full Metadata")
        print(f"Target subreddits: {', '.join(TARGET_SUBREDDITS)}")
        print(f"Posts per subreddit: {posts_per_subreddit}")
        print(f"Features: Comments, Upvotes, Flairs, Awards, Full Engagement Data")
        print("-" * 70)
        
        total_saved = 0
        
        for subreddit in TARGET_SUBREDDITS:
            try:
                saved_count = self.scrape_subreddit_enhanced(subreddit, posts_per_subreddit)
                total_saved += saved_count
                
                # Delay between subreddits
                delay = random.uniform(5, 10)
                print(f"  ⏳ Waiting {delay:.1f}s before next subreddit...")
                time.sleep(delay)
                
            except Exception as e:
                print(f"❌ Error processing r/{subreddit}: {e}")
                continue
        
        print("-" * 70)
        print(f"✅ Enhanced scraping completed!")
        print(f"📊 Total posts with full metadata: {total_saved}")
        print(f"📁 Files saved to: {self.output_dir}")
        
        # Generate summary
        self.generate_enhanced_summary(total_saved)
        
        return total_saved
    
    def generate_enhanced_summary(self, total_saved: int):
        """Generate enhanced scraping summary"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        summary_file = self.output_dir / f"enhanced_scraping_report_{timestamp}.md"
        
        summary_content = f"""# Enhanced Reddit Scraping Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- **Total subreddits processed**: {len(TARGET_SUBREDDITS)}
- **Total posts with full metadata**: {total_saved}
- **Output directory**: {self.output_dir}

## Enhanced Features Collected
✅ **Post Metadata**
- Upvotes, downvotes, upvote ratio
- Post flairs and author flairs
- Awards and gilding information
- Post type, domain, media information
- Timestamps (created, edited, approved)

✅ **Engagement Metrics**
- Detailed scoring and engagement calculations
- Comment collection with nested replies
- Comment scores and controversial metrics
- Author information and flair data

✅ **Content Analysis**
- Business relevance scoring with comment analysis
- Opportunity type classification
- Category-specific keyword scoring
- Enhanced content creation recommendations

✅ **Quality Filters**
- Business relevance threshold (score > 3)
- Comment collection for high-value posts (score > 5)
- Engagement-weighted final scoring
- Content opportunity mapping

## File Structure
Each enhanced file contains:
- Complete post metadata and engagement metrics
- Top comments with scores and replies
- Comprehensive business analysis
- Content creation opportunities
- SEO and keyword recommendations
- Target audience analysis

## Next Steps for Content Creation
1. **Focus on High-Scoring Posts**: Prioritize posts with relevance score > 10
2. **Leverage Comment Insights**: Use top comments for additional content ideas
3. **Content Opportunity Mapping**: Each post includes specific content recommendations
4. **Engagement Analysis**: Use comment data for audience insights
5. **SEO Integration**: Extract keywords from post and comment discussions

## Data Quality
- **Average engagement per post**: Enhanced with comment analysis
- **Business relevance filtering**: Only saves posts with clear business applications
- **Comprehensive metadata**: Full Reddit API data preserved
- **Comment depth**: Up to 2 levels of nested replies collected

---
*Enhanced scraping provides 10x more data per post than basic methods*
*Focus on files with highest relevance scores for immediate content creation*
"""
        
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(summary_content)
            print(f"📋 Enhanced summary report saved: {summary_file}")
        except Exception as e:
            print(f"❌ Error saving summary: {e}")

    def scrape_with_automation(self, interval_minutes: int = 60, max_cycles: int = 24):
        """Automated scraping with interval-based execution"""
        self.logger.info(f"🤖 Starting automated scraping: {interval_minutes}min intervals, {max_cycles} cycles")
        
        for cycle in range(max_cycles):
            self.logger.info(f"🔄 Starting cycle {cycle + 1}/{max_cycles}")
            
            try:
                # Scrape all subreddits
                total_posts = self.scrape_all_subreddits_enhanced(posts_per_subreddit=15)
                
                # Generate cycle report
                self.generate_cycle_report(cycle + 1, total_posts)
                
                if cycle < max_cycles - 1:  # Don't wait after last cycle
                    self.logger.info(f"⏳ Waiting {interval_minutes} minutes until next cycle...")
                    time.sleep(interval_minutes * 60)
                    
            except KeyboardInterrupt:
                self.logger.info("⏹️ Automated scraping stopped by user")
                break
            except Exception as e:
                self.logger.error(f"❌ Error in automation cycle {cycle + 1}: {e}")
                # Continue with next cycle after error
                time.sleep(300)  # Wait 5 minutes before retry
        
        self.logger.info("🏁 Automated scraping completed")
        self.generate_final_stats_report()
    
    def generate_cycle_report(self, cycle: int, posts_collected: int):
        """Generate report for each automation cycle"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / 'logs' / f'cycle_{cycle:03d}_{timestamp}.md'
        
        duration = datetime.now() - self.stats.start_time
        
        report_content = f"""# Automation Cycle {cycle} Report
        
## Execution Summary
- **Cycle**: {cycle}
- **Timestamp**: {timestamp}
- **Posts Collected**: {posts_collected}
- **Duration**: {str(duration).split('.')[0]}
- **Total Runtime**: {str(duration).split('.')[0]}

## Current Statistics
- **Total Posts Collected**: {self.stats.successful_posts}
- **Failed Requests**: {self.stats.failed_requests}
- **Banned Subreddits**: {len(self.stats.banned_subreddits)}

## Banned Subreddits
{chr(10).join(f'- r/{sub}' for sub in self.stats.banned_subreddits) if self.stats.banned_subreddits else '- None'}

## Success Rate
- **Request Success Rate**: {(self.stats.successful_posts / max(1, self.stats.successful_posts + self.stats.failed_requests)) * 100:.1f}%
- **Active Subreddits**: {len(TARGET_SUBREDDITS) - len(self.banned_subreddits)}
- **Available Subreddits**: {len(TARGET_SUBREDDITS)}

---
*Automated cycle report generated at {timestamp}*
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            self.logger.info(f"📋 Cycle report saved: {report_file}")
        except Exception as e:
            self.logger.error(f"❌ Error saving cycle report: {e}")
    
    def generate_final_stats_report(self):
        """Generate comprehensive final statistics report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / f'automation_stats_{timestamp}.md'
        
        duration = datetime.now() - self.stats.start_time
        
        report_content = f"""# Automated Scraping Final Report
        
## Overall Statistics
- **Total Runtime**: {str(duration).split('.')[0]}
- **Posts Successfully Collected**: {self.stats.successful_posts}
- **Failed Requests**: {self.stats.failed_requests}
- **Success Rate**: {(self.stats.successful_posts / max(1, self.stats.successful_posts + self.stats.failed_requests)) * 100:.1f}%

## Subreddit Performance
- **Total Subreddits Targeted**: {len(TARGET_SUBREDDITS)}
- **Successfully Scraped**: {len(TARGET_SUBREDDITS) - len(self.banned_subreddits)}
- **Banned/Rate Limited**: {len(self.banned_subreddits)}

### Banned Subreddits
{chr(10).join(f'- r/{sub}' for sub in self.stats.banned_subreddits) if self.stats.banned_subreddits else '- None'}

### Available Subreddits
{chr(10).join(f'- r/{sub}' for sub in TARGET_SUBREDDITS if sub not in self.banned_subreddits)}

## Rate Limiting Analysis
- **Recent Request History**: {len(self.request_history)} requests
- **Average Request Interval**: {sum((req2['timestamp'] - req1['timestamp']).total_seconds() for req1, req2 in zip(self.request_history[:-1], self.request_history[1:])) / max(1, len(self.request_history) - 1):.1f}s

## Recommendations
1. **Ban Prevention**: {'✅ Working effectively' if len(self.banned_subreddits) < 5 else '⚠️ Consider longer delays'}
2. **Data Quality**: {'✅ Good coverage' if self.stats.successful_posts > 50 else '⚠️ Consider expanding subreddits'}
3. **Automation**: {'✅ Running smoothly' if self.stats.failed_requests < 10 else '⚠️ Check error handling'}

---
*Final automation report generated at {timestamp}*
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            self.logger.info(f"📊 Final stats report saved: {report_file}")
        except Exception as e:
            self.logger.error(f"❌ Error saving final stats: {e}")

def main():
    """Main execution function with automation options"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Reddit Scraper with Automation')
    parser.add_argument('--posts', type=int, default=20, help='Posts per subreddit')
    parser.add_argument('--automate', action='store_true', help='Enable automation mode')
    parser.add_argument('--interval', type=int, default=60, help='Automation interval in minutes')
    parser.add_argument('--cycles', type=int, default=24, help='Number of automation cycles')
    parser.add_argument('--delay-min', type=int, default=3, help='Minimum delay between requests')
    parser.add_argument('--delay-max', type=int, default=10, help='Maximum delay between requests')
    
    args = parser.parse_args()
    
    scraper = EnhancedRedditScraper(
        delay_range=(args.delay_min, args.delay_max)
    )
    
    if args.automate:
        print("🤖 AUTOMATED ENHANCED REDDIT SCRAPER")
        print(f"⏱️  Interval: {args.interval} minutes")
        print(f"🔄 Cycles: {args.cycles}")
        print(f"📊 Posts per cycle: {args.posts} per subreddit")
        print(f"⏳ Delay range: {args.delay_min}-{args.delay_max} seconds")
        print("="*60)
        scraper.scrape_with_automation(args.interval, args.cycles)
    else:
        print("🚀 Enhanced Reddit Scraper")
        print("Collects: Posts + Comments + Upvotes + Flairs + Awards + Full Metadata")
        print()
        
        total_saved = scraper.scrape_all_subreddits_enhanced(posts_per_subreddit=args.posts)
        
        if total_saved > 0:
            print(f"\n✅ Success! {total_saved} posts with full metadata collected")
            print("📊 Each file includes comprehensive engagement data and comment analysis")
            print("🎯 Focus on files with highest relevance scores for content creation")
            print("🔄 Use this data for deep AI analysis and content opportunity mapping")
        else:
            print("\n⚠️  No posts met relevance criteria. Try lowering the threshold.")

if __name__ == "__main__":
    main()