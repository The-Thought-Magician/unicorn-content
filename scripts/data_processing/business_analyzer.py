#!/usr/bin/env python3
# Business Relevance Analysis for Reddit Posts

from datetime import datetime
from typing import Dict, List, Optional

class BusinessRelevanceAnalyzer:
    def __init__(self):
        self.business_keywords = {
            'startup_indicators': ['startup', 'founder', 'entrepreneur', 'funding', 'investor', 'pitch'],
            'business_problems': ['problem', 'challenge', 'issue', 'difficult', 'struggle', 'pain'],
            'opportunity_signals': ['opportunity', 'market', 'demand', 'need', 'gap', 'potential'],
            'growth_metrics': ['revenue', 'profit', 'growth', 'scale', 'users', 'customers', 'mrr', 'arr'],
            'business_functions': ['marketing', 'sales', 'operations', 'finance', 'legal', 'hr', 'product'],
            'pain_points': ['expensive', 'time-consuming', 'complicated', 'frustrating', 'inefficient']
        }
    
    def analyze_business_relevance(self, post_data: Dict, comments: Optional[List] = None) -> Dict:
        # Analyze business relevance and generate scoring
        combined_text = (post_data.get('title', '') + ' ' + 
                        post_data.get('selftext', '')).lower()
        
        if comments:
            comment_text = ' '.join([c.get('body', '') for c in comments if c.get('body')])
            combined_text += ' ' + comment_text.lower()
        
        scores = {}
        for category, keywords in self.business_keywords.items():
            score = sum(1 for keyword in keywords if keyword in combined_text)
            scores[category] = score
        
        total_relevance = sum(scores.values())
        
        engagement_multiplier = 1.0
        if post_data.get('num_comments', 0) > 10:
            engagement_multiplier += 0.5
        if post_data.get('score', 0) > 50:
            engagement_multiplier += 0.5
        if post_data.get('upvote_ratio', 0.5) > 0.8:
            engagement_multiplier += 0.3
        
        final_score = total_relevance * engagement_multiplier
        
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
    
    def generate_filename(self, post_data: Dict, analysis: Dict) -> str:
        # Generate filename with metadata
        try:
            date = datetime.fromisoformat(post_data['created_utc']).strftime('%Y-%m-%d')
        except:
            date = datetime.now().strftime('%Y-%m-%d')
        
        title = post_data.get('title', 'untitled')
        topic_keywords = []
        
        for word in title.lower().split()[:5]:
            if word.isalpha() and len(word) > 3:
                topic_keywords.append(word[:8])
        
        topic = '-'.join(topic_keywords[:3]) if topic_keywords else 'general'
        subreddit = post_data.get('subreddit', 'unknown')
        flair = post_data.get('flair_text', '')
        
        if flair:
            flair_clean = ''.join(c for c in flair.lower()[:10] if c.isalnum())
        else:
            flair_clean = 'general'
        
        return f"{date}_{subreddit}_{topic}_{flair_clean}_enhanced.md"