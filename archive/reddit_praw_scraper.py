#!/usr/bin/env python3
"""
Reddit API (PRAW) Scraper with Rate Limiting
Enhanced scraping with comment collection and engagement metrics
Follows CLAUDE.md specifications
"""

import praw
import json
from datetime import datetime
import time
import random
import re
import os
from pathlib import Path
from typing import List, Dict, Optional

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

class RedditPRAWScraper:
    def __init__(self, output_dir="01-research-raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.reddit = None
        self.setup_reddit_client()
    
    def setup_reddit_client(self):
        """Initialize Reddit API client"""
        try:
            self.reddit = praw.Reddit(
                client_id=os.getenv('REDDIT_CLIENT_ID', 'your_client_id'),
                client_secret=os.getenv('REDDIT_CLIENT_SECRET', 'your_client_secret'),
                user_agent='research_bot_v1.0_by_user'
            )
            # Test connection
            self.reddit.user.me()
            print("✅ Reddit API connection successful")
        except Exception as e:
            print(f"❌ Reddit API setup failed: {e}")
            print("Please set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET environment variables")
            self.reddit = None
    
    def extract_post_details(self, submission, subreddit_name: str) -> Dict:
        """Extract comprehensive post data"""
        try:
            # Calculate engagement score
            if submission.num_comments > 0 and submission.score > 0:
                engagement_score = (submission.num_comments * 2) + submission.score
            else:
                engagement_score = submission.score
            
            return {
                'id': submission.id,
                'title': submission.title,
                'url': f"https://reddit.com{submission.permalink}",
                'author': str(submission.author) if submission.author else 'deleted',
                'score': submission.score,
                'upvote_ratio': getattr(submission, 'upvote_ratio', 0),
                'num_comments': submission.num_comments,
                'engagement_score': engagement_score,
                'created_utc': datetime.fromtimestamp(submission.created_utc).isoformat(),
                'selftext': submission.selftext,
                'subreddit': subreddit_name,
                'flair': submission.link_flair_text,
                'is_video': submission.is_video,
                'is_self': submission.is_self,
                'domain': submission.domain
            }
        except Exception as e:
            print(f"Error extracting post data: {e}")
            return None
    
    def get_top_comments(self, submission, limit: int = 5) -> List[Dict]:
        """Extract top comments from a post"""
        comments = []
        
        try:
            submission.comments.replace_more(limit=0)  # Remove "more comments"
            
            for comment in submission.comments[:limit]:
                if hasattr(comment, 'body') and comment.body != '[deleted]':
                    comments.append({
                        'author': str(comment.author) if comment.author else 'deleted',
                        'body': comment.body,
                        'score': comment.score,
                        'created_utc': datetime.fromtimestamp(comment.created_utc).isoformat()
                    })
        except Exception as e:
            print(f"Error extracting comments: {e}")
        
        return comments
    
    def analyze_post_content(self, post_data: Dict) -> Dict:
        """Analyze post for business insights and pain points"""
        title = post_data.get('title', '').lower()
        content = post_data.get('selftext', '').lower()
        combined_text = f"{title} {content}"
        
        # Business problem indicators
        problem_keywords = [
            'problem', 'issue', 'challenge', 'struggle', 'difficulty', 'help',
            'stuck', 'confused', 'lost', 'need advice', 'not working', 'failing'
        ]
        
        # Business opportunity indicators  
        opportunity_keywords = [
            'opportunity', 'market gap', 'untapped', 'new idea', 'innovation',
            'solution', 'better way', 'improve', 'disrupt', 'potential'
        ]
        
        # Business function categories
        function_categories = {
            'funding': ['funding', 'investment', 'money', 'capital', 'investor', 'loan'],
            'marketing': ['marketing', 'advertising', 'customer', 'traffic', 'leads', 'conversion'],
            'operations': ['operations', 'process', 'workflow', 'efficiency', 'automation'],
            'sales': ['sales', 'revenue', 'pricing', 'customers', 'conversion'],
            'product': ['product', 'features', 'development', 'mvp', 'user experience'],
            'legal': ['legal', 'law', 'compliance', 'contract', 'intellectual property'],
            'technology': ['technology', 'software', 'app', 'website', 'digital', 'ai', 'automation']
        }
        
        analysis = {
            'has_problem_indicators': any(keyword in combined_text for keyword in problem_keywords),
            'has_opportunity_indicators': any(keyword in combined_text for keyword in opportunity_keywords),
            'business_functions': [],
            'priority_score': 0
        }
        
        # Identify business function categories
        for category, keywords in function_categories.items():
            if any(keyword in combined_text for keyword in keywords):
                analysis['business_functions'].append(category)
        
        # Calculate priority score based on engagement and indicators
        base_score = post_data.get('engagement_score', 0)
        if analysis['has_problem_indicators']:
            base_score += 10
        if analysis['has_opportunity_indicators']:
            base_score += 15
        if len(analysis['business_functions']) > 0:
            base_score += len(analysis['business_functions']) * 5
        
        analysis['priority_score'] = base_score
        
        return analysis
    
    def generate_filename(self, post_data: Dict) -> str:
        """Generate filename following CLAUDE.md naming convention"""
        date = datetime.fromisoformat(post_data['created_utc']).strftime('%Y-%m-%d')
        
        # Generate topic keywords from title
        title_words = re.findall(r'\b\w+\b', post_data['title'].lower())
        topic_keywords = [word for word in title_words if len(word) > 3 and 
                         word not in ['with', 'from', 'that', 'this', 'have', 'been', 'your', 'what', 'how']][:3]
        topic = '-'.join(topic_keywords) if topic_keywords else 'discussion'
        
        # Determine post type
        title_lower = post_data['title'].lower()
        if any(word in title_lower for word in ['?', 'how', 'what', 'why', 'where', 'when']):
            post_type = 'question'
        elif any(word in title_lower for word in ['advice', 'help', 'need', 'looking']):
            post_type = 'advice'
        elif any(word in title_lower for word in ['story', 'experience', 'journey', 'my']):
            post_type = 'story'
        elif post_data.get('flair'):
            post_type = 'discussion'
        else:
            post_type = 'discussion'
        
        filename = f"{date}_{post_data['subreddit']}_{topic}_{post_type}_praw.md"
        filename = re.sub(r'[^\w\-_.]', '-', filename)
        return filename
    
    def create_detailed_markdown(self, post_data: Dict, comments: List[Dict], analysis: Dict) -> str:
        """Create comprehensive markdown content"""
        
        # Format comments section
        comments_section = ""
        if comments:
            comments_section = "\n## Key Comments\n"
            for i, comment in enumerate(comments, 1):
                comments_section += f"""### Comment {i} (Score: {comment['score']})
**Author**: u/{comment['author']}
**Posted**: {comment['created_utc']}

{comment['body'][:500]}{'...' if len(comment['body']) > 500 else ''}

"""
        
        # Format business functions
        functions_list = ", ".join(analysis['business_functions']) if analysis['business_functions'] else "Not identified"
        
        content = f"""# {post_data['title']}

**Source**: {post_data['url']}
**Subreddit**: r/{post_data['subreddit']}
**Date Collected**: {datetime.now().strftime('%Y-%m-%d')}
**Original Author**: u/{post_data['author']}
**Posted**: {post_data['created_utc']}
**Post ID**: {post_data['id']}

## Engagement Metrics
- **Score**: {post_data['score']} ({post_data.get('upvote_ratio', 0):.0%} upvoted)
- **Comments**: {post_data['num_comments']}
- **Engagement Score**: {post_data.get('engagement_score', 0)}
- **Priority Score**: {analysis['priority_score']}

## Post Content
{post_data['selftext'] if post_data['selftext'] else '*[Link post or image - no text content]*'}

{comments_section}

## Automated Analysis
- **Contains Problem Indicators**: {'Yes' if analysis['has_problem_indicators'] else 'No'}
- **Contains Opportunity Indicators**: {'Yes' if analysis['has_opportunity_indicators'] else 'No'}
- **Business Function Categories**: {functions_list}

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

### User Story Potential
<!-- Could this generate user stories for 10-user-stories/? -->
- User type: 
- Problem category: 
- Priority level: 

### Content Strategy Notes
<!-- How this could inform content creation -->
- Lead magnet opportunity: 
- Newsletter topic potential: 
- Handbook chapter relevance: 

---
*Collected via Reddit API (PRAW) with engagement metrics and comment analysis*
*Priority Score: {analysis['priority_score']} (Higher scores indicate better content opportunities)*
"""
        return content
    
    def scrape_subreddit_enhanced(self, subreddit_name: str, limit: int = 25, sort_method: str = 'hot') -> int:
        """Enhanced subreddit scraping with comments and analysis"""
        if not self.reddit:
            print("❌ Reddit API not available")
            return 0
        
        print(f"Scraping r/{subreddit_name} (method: {sort_method}, limit: {limit})...")
        
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            
            if sort_method == 'hot':
                posts = subreddit.hot(limit=limit)
            elif sort_method == 'top':
                posts = subreddit.top(time_filter='week', limit=limit)
            else:
                posts = subreddit.new(limit=limit)
            
            saved_count = 0
            
            for submission in posts:
                try:
                    # Extract post data
                    post_data = self.extract_post_details(submission, subreddit_name)
                    if not post_data:
                        continue
                    
                    # Skip if file already exists
                    filename = self.generate_filename(post_data)
                    filepath = self.output_dir / filename
                    if filepath.exists():
                        continue
                    
                    # Get top comments for high-engagement posts
                    comments = []
                    if post_data['num_comments'] > 5:
                        comments = self.get_top_comments(submission, limit=3)
                    
                    # Analyze content for business insights
                    analysis = self.analyze_post_content(post_data)
                    
                    # Only save posts with some business relevance or high engagement
                    if analysis['priority_score'] > 10 or post_data['engagement_score'] > 20:
                        markdown_content = self.create_detailed_markdown(post_data, comments, analysis)
                        
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(markdown_content)
                        
                        saved_count += 1
                        print(f"  ✅ Saved (Priority: {analysis['priority_score']}): {post_data['title'][:50]}...")
                    
                    # Rate limiting - Reddit allows 100 requests per minute
                    time.sleep(0.6)  # ~100 requests per minute
                    
                except Exception as e:
                    print(f"  ❌ Error processing post: {e}")
                    continue
            
            print(f"  Completed r/{subreddit_name}: {saved_count} high-priority posts saved")
            return saved_count
            
        except Exception as e:
            print(f"❌ Error accessing r/{subreddit_name}: {e}")
            return 0
    
    def scrape_all_subreddits_enhanced(self, posts_per_subreddit: int = 25):
        """Scrape all target subreddits with enhanced analysis"""
        if not self.reddit:
            print("❌ Cannot proceed without Reddit API access")
            return 0
        
        print("Starting Reddit API scraping with enhanced analysis...")
        print(f"Target subreddits: {', '.join(TARGET_SUBREDDITS)}")
        print(f"Posts per subreddit: {posts_per_subreddit}")
        print(f"Output directory: {self.output_dir}")
        print("-" * 60)
        
        total_saved = 0
        
        for subreddit in TARGET_SUBREDDITS:
            try:
                saved_count = self.scrape_subreddit_enhanced(subreddit, posts_per_subreddit)
                total_saved += saved_count
                
                # Delay between subreddits
                delay = random.uniform(3, 7)
                print(f"  ⏳ Waiting {delay:.1f}s before next subreddit...")
                time.sleep(delay)
                
            except Exception as e:
                print(f"❌ Error processing r/{subreddit}: {e}")
                continue
        
        print("-" * 60)
        print(f"✅ API scraping completed. Total high-priority posts saved: {total_saved}")
        
        self.generate_analysis_report(total_saved)
        return total_saved
    
    def generate_analysis_report(self, total_saved: int):
        """Generate detailed analysis report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / f"praw_analysis_report_{timestamp}.md"
        
        report_content = f"""# Reddit API Scraping Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- **Total subreddits processed**: {len(TARGET_SUBREDDITS)}
- **Total high-priority posts saved**: {total_saved}
- **Output directory**: {self.output_dir}
- **Scraping method**: Reddit API (PRAW) with enhanced analysis

## Features Used
- ✅ Engagement metrics (score, comments, upvote ratio)
- ✅ Top comments extraction for high-engagement posts
- ✅ Automated business insight analysis
- ✅ Priority scoring based on business relevance
- ✅ Content opportunity identification

## Subreddits Processed
{chr(10).join(f'- r/{sub}' for sub in TARGET_SUBREDDITS)}

## Analysis Capabilities
- **Problem Detection**: Identifies posts containing business problems
- **Opportunity Recognition**: Flags posts with market opportunities
- **Business Function Categorization**: Tags posts by business area
- **Priority Scoring**: Ranks posts by content creation potential

## Files Created
Enhanced markdown files with:
- Detailed engagement metrics
- Top comments from discussions
- Automated business analysis
- Manual analysis templates
- Content strategy suggestions

## Next Steps for Content Creation
1. **Review Priority Scores**: Focus on posts with scores > 25
2. **Identify Patterns**: Look for recurring themes across subreddits
3. **Extract User Stories**: Use high-scoring posts for `10-user-stories/`
4. **Content Planning**: Map insights to lead magnets and newsletters
5. **Gemini Analysis**: Use collected data for deep research reports

## Quality Filters Applied
- Only saves posts with business relevance (priority score > 10)
- Includes comments for posts with 5+ comments
- Filters out low-engagement content
- Focuses on actionable business insights

## Rate Limiting Compliance
- 0.6 second delays between requests (~100 requests/minute)
- 3-7 second delays between subreddits
- Respects Reddit API rate limits
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            print(f"📊 Detailed analysis report saved: {report_file}")
        except Exception as e:
            print(f"❌ Error saving analysis report: {e}")

def main():
    """Main execution with setup instructions"""
    scraper = RedditPRAWScraper()
    
    if not scraper.reddit:
        print("""
🔧 SETUP REQUIRED:

1. Create a Reddit application at: https://www.reddit.com/prefs/apps
2. Set environment variables:
   export REDDIT_CLIENT_ID="your_client_id"
   export REDDIT_CLIENT_SECRET="your_client_secret"
   
3. Install required package:
   pip install praw
   
4. Run script again
        """)
        return
    
    total_saved = scraper.scrape_all_subreddits_enhanced(posts_per_subreddit=25)
    
    if total_saved > 0:
        print(f"\n✅ Success! {total_saved} high-priority posts saved to {scraper.output_dir}/")
        print("📈 Posts include engagement metrics and business analysis")
        print("🎯 Focus on posts with high priority scores for content creation")
        print("🔄 Next: Use this data with Gemini for comprehensive research analysis")
    else:
        print("\n⚠️  No high-priority posts found. Check subreddit activity or lower priority threshold.")

if __name__ == "__main__":
    main()