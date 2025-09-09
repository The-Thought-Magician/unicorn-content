#!/usr/bin/env python3
"""
Simplified Reddit Data Processor
Processes research files and generates user stories following CLAUDE.md guidelines
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class DataProcessor:
    def __init__(self, research_dir="01-research-raw", output_dir="10-user-stories"):
        self.research_dir = Path(research_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def load_research_files(self) -> List[Dict]:
        """Load all enhanced research files"""
        files = list(self.research_dir.glob("*_enhanced.md"))
        
        data = []
        for file_path in files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                metadata = self.extract_metadata(content)
                if metadata:
                    metadata['file_path'] = str(file_path)
                    metadata['content'] = content
                    data.append(metadata)
            except Exception as e:
                print(f"❌ Error loading {file_path}: {e}")
        
        return data
    
    def extract_metadata(self, content: str) -> Optional[Dict]:
        """Extract key metadata from markdown content"""
        try:
            title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
            title = title_match.group(1) if title_match else 'Untitled'
            
            score_match = re.search(r'\*\*Score\*\*: (\d+)', content)
            score = int(score_match.group(1)) if score_match else 0
            
            comments_match = re.search(r'\*\*Comments\*\*: (\d+)', content)
            comments = int(comments_match.group(1)) if comments_match else 0
            
            relevance_match = re.search(r'\*\*Relevance Score\*\*: ([\d.]+)', content)
            relevance = float(relevance_match.group(1)) if relevance_match else 0.0
            
            subreddit_match = re.search(r'\*\*Subreddit\*\*: r/(\w+)', content)
            subreddit = subreddit_match.group(1) if subreddit_match else 'unknown'
            
            return {
                'title': title,
                'score': score,
                'comments': comments,
                'relevance_score': relevance,
                'subreddit': subreddit
            }
        except Exception as e:
            print(f"❌ Error extracting metadata: {e}")
            return None
    
    def identify_pain_points(self, content: str) -> List[str]:
        """Extract pain points from content"""
        pain_indicators = [
            'problem', 'issue', 'challenge', 'difficult', 'struggle',
            'pain', 'frustrating', 'expensive', 'time-consuming'
        ]
        
        sentences = re.split(r'[.!?]+', content.lower())
        pain_points = []
        
        for sentence in sentences:
            if any(indicator in sentence for indicator in pain_indicators):
                clean_sentence = sentence.strip()
                if len(clean_sentence) > 20 and len(clean_sentence) < 200:
                    pain_points.append(clean_sentence.capitalize())
        
        return pain_points[:5]
    
    def identify_opportunities(self, content: str) -> List[str]:
        """Extract business opportunities from content"""
        opportunity_indicators = [
            'opportunity', 'market', 'demand', 'need', 'gap',
            'potential', 'idea', 'solution', 'business'
        ]
        
        sentences = re.split(r'[.!?]+', content.lower())
        opportunities = []
        
        for sentence in sentences:
            if any(indicator in sentence for indicator in opportunity_indicators):
                clean_sentence = sentence.strip()
                if len(clean_sentence) > 20 and len(clean_sentence) < 200:
                    opportunities.append(clean_sentence.capitalize())
        
        return opportunities[:3]
    
    def generate_user_story(self, data: Dict) -> str:
        """Generate user story from post data"""
        pain_points = self.identify_pain_points(data['content'])
        opportunities = self.identify_opportunities(data['content'])
        
        timestamp = datetime.now().strftime('%Y-%m-%d')
        
        story_content = f"""# User Story: {data['title']}

**Generated**: {timestamp}
**Source**: r/{data['subreddit']}
**Priority**: {'High' if data['relevance_score'] > 5.0 else 'Medium' if data['relevance_score'] > 2.0 else 'Low'}
**Engagement**: {data['score']} upvotes, {data['comments']} comments

## Problem Statement
{data['title']}

## Identified Pain Points
{chr(10).join(f'- {point}' for point in pain_points) if pain_points else '- No specific pain points identified'}

## Business Opportunities  
{chr(10).join(f'- {opp}' for opp in opportunities) if opportunities else '- No specific opportunities identified'}

## User Story
As a small business owner in the {data['subreddit']} community,
I want to solve the challenges related to {data['title'].lower()},
So that I can improve my business operations and growth.

## Acceptance Criteria
- Solution addresses the main pain points identified
- Implementation is practical for small businesses
- Provides measurable improvement in operations
- Cost-effective for the target market

## Priority Justification
**Relevance Score**: {data['relevance_score']}/10
**Community Engagement**: {data['score']} upvotes indicate community interest
**Implementation Complexity**: Medium (requires market validation)

---
*Generated from real community discussions on Reddit*
"""
        
        return story_content
    
    def process_all_files(self) -> Dict:
        """Process all research files and generate user stories"""
        print("📊 Starting data processing...")
        
        research_data = self.load_research_files()
        if not research_data:
            print("⚠️ No research files found")
            return {}
        
        print(f"📁 Loaded {len(research_data)} research files")
        
        high_priority = [d for d in research_data if d['relevance_score'] > 5.0]
        medium_priority = [d for d in research_data if 2.0 < d['relevance_score'] <= 5.0]
        
        user_stories_generated = 0
        
        for data in high_priority[:5]:
            story_content = self.generate_user_story(data)
            
            safe_title = ''.join(c for c in data['title'][:40] if c.isalnum() or c in ' -_').replace(' ', '-').lower()
            filename = f"{datetime.now().strftime('%Y-%m-%d')}_{data['subreddit']}_{safe_title}_high.md"
            file_path = self.output_dir / filename
            
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(story_content)
                user_stories_generated += 1
                print(f"✅ Generated user story: {filename}")
            except Exception as e:
                print(f"❌ Error saving user story: {e}")
        
        for data in medium_priority[:3]:
            story_content = self.generate_user_story(data)
            
            safe_title = ''.join(c for c in data['title'][:40] if c.isalnum() or c in ' -_').replace(' ', '-').lower()
            filename = f"{datetime.now().strftime('%Y-%m-%d')}_{data['subreddit']}_{safe_title}_medium.md"
            file_path = self.output_dir / filename
            
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(story_content)
                user_stories_generated += 1
                print(f"✅ Generated user story: {filename}")
            except Exception as e:
                print(f"❌ Error saving user story: {e}")
        
        results = {
            'total_files': len(research_data),
            'user_stories_generated': user_stories_generated,
            'high_priority_posts': len(high_priority),
            'medium_priority_posts': len(medium_priority),
            'content_opportunities': []
        }
        
        print(f"✅ Processing completed: {user_stories_generated} user stories generated")
        return results


def main():
    """Main execution"""
    processor = DataProcessor()
    results = processor.process_all_files()
    
    if results:
        print(f"\n📊 Processing Results:")
        print(f"   Total files: {results['total_files']}")
        print(f"   User stories: {results['user_stories_generated']}")
        print(f"   High priority: {results['high_priority_posts']}")
        print(f"   Medium priority: {results['medium_priority_posts']}")


if __name__ == "__main__":
    main()