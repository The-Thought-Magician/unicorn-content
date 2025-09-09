#!/usr/bin/env python3
"""
Data Processing and Organization Script
Processes scraped Reddit data and organizes it according to CLAUDE.md specifications
"""

import os
import re
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import Counter, defaultdict
import shutil

class RedditDataProcessor:
    def __init__(self, raw_data_dir="01-research-raw", user_stories_dir="10-user-stories"):
        self.raw_data_dir = Path(raw_data_dir)
        self.user_stories_dir = Path(user_stories_dir)
        self.user_stories_dir.mkdir(exist_ok=True)
        
        # Analysis results
        self.analysis_results = {
            'total_files': 0,
            'subreddit_breakdown': Counter(),
            'pain_points': Counter(),
            'business_functions': Counter(),
            'trending_topics': Counter(),
            'content_opportunities': [],
            'user_stories_generated': 0
        }
    
    def scan_raw_data(self) -> List[Path]:
        """Scan the raw data directory for markdown files"""
        if not self.raw_data_dir.exists():
            print(f"❌ Raw data directory not found: {self.raw_data_dir}")
            return []
        
        # Find all markdown files following CLAUDE.md naming convention
        pattern = re.compile(r'\d{4}-\d{2}-\d{2}_[^_]+_[^_]+_[^_]+\.md$')
        files = []
        
        for file_path in self.raw_data_dir.glob('*.md'):
            if pattern.match(file_path.name):
                files.append(file_path)
        
        files.sort(key=lambda x: x.name)  # Sort by date
        print(f"📁 Found {len(files)} research files to process")
        return files
    
    def extract_metadata_from_filename(self, filename: str) -> Dict:
        """Extract metadata from CLAUDE.md filename format"""
        # YYYY-MM-DD_[subreddit]_[topic-keyword]_[post-type].md
        parts = filename.replace('.md', '').split('_')
        
        if len(parts) >= 4:
            return {
                'date': parts[0],
                'subreddit': parts[1],
                'topic': parts[2],
                'post_type': parts[3],
                'scraping_method': parts[4] if len(parts) > 4 else 'unknown'
            }
        return {}
    
    def parse_markdown_content(self, file_path: Path) -> Dict:
        """Parse markdown file and extract structured data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract title
            title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
            title = title_match.group(1) if title_match else ""
            
            # Extract source URL
            source_match = re.search(r'\*\*Source\*\*: (.+)$', content, re.MULTILINE)
            source_url = source_match.group(1) if source_match else ""
            
            # Extract original author
            author_match = re.search(r'\*\*Original Author\*\*: (.+)$', content, re.MULTILINE)
            author = author_match.group(1) if author_match else ""
            
            # Extract engagement metrics if available
            score_match = re.search(r'\*\*Score\*\*: (\d+)', content)
            score = int(score_match.group(1)) if score_match else 0
            
            comments_match = re.search(r'\*\*Comments\*\*: (\d+)', content)
            comments = int(comments_match.group(1)) if comments_match else 0
            
            # Extract priority/relevance score if available
            priority_match = re.search(r'\*\*Priority Score\*\*: ([\d.]+)', content)
            relevance_match = re.search(r'\*\*Relevance Score\*\*: ([\d.]+)', content)
            priority_score = 0
            if priority_match:
                priority_score = float(priority_match.group(1))
            elif relevance_match:
                priority_score = float(relevance_match.group(1))
            
            # Extract original post content
            post_content = ""
            post_section_match = re.search(r'## Original Post\n(.*?)(?=\n## |$)', content, re.DOTALL)
            if not post_section_match:
                post_section_match = re.search(r'## Post Content\n(.*?)(?=\n## |$)', content, re.DOTALL)
            
            if post_section_match:
                post_content = post_section_match.group(1).strip()
            
            return {
                'title': title,
                'source_url': source_url,
                'author': author,
                'score': score,
                'comments': comments,
                'priority_score': priority_score,
                'content': post_content,
                'full_content': content
            }
            
        except Exception as e:
            print(f"❌ Error parsing {file_path.name}: {e}")
            return {}
    
    def identify_pain_points(self, text: str) -> List[str]:
        """Identify business pain points from text content"""
        text_lower = text.lower()
        
        pain_point_patterns = [
            # Direct problems
            r'(?:problem|issue|challenge|struggle|difficulty)(?:\s+with|\s+is|\s+in)?\s+([^.!?]{10,50})',
            # Help requests
            r'(?:need help|struggling with|can\'?t figure out|having trouble)\s+([^.!?]{10,50})',
            # Failure statements
            r'(?:not working|failing|unsuccessful|doesn\'?t work)\s+([^.!?]{10,50})',
            # Question patterns indicating problems
            r'(?:how do i|how can i|what should i do about)\s+([^.!?]{10,50})',
        ]
        
        pain_points = []
        for pattern in pain_point_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                clean_point = re.sub(r'[^a-zA-Z0-9\s]', '', match).strip()
                if len(clean_point) > 10:
                    pain_points.append(clean_point)
        
        return pain_points[:3]  # Limit to top 3
    
    def categorize_business_function(self, text: str) -> List[str]:
        """Categorize content by business function"""
        text_lower = text.lower()
        
        function_keywords = {
            'funding': ['funding', 'investment', 'money', 'capital', 'investor', 'loan', 'finance', 'raise money'],
            'marketing': ['marketing', 'advertising', 'customer acquisition', 'lead generation', 'seo', 'social media', 'branding'],
            'sales': ['sales', 'revenue', 'pricing', 'customers', 'conversion', 'closing deals', 'pipeline'],
            'operations': ['operations', 'process', 'workflow', 'efficiency', 'automation', 'scaling', 'team'],
            'product': ['product', 'features', 'development', 'mvp', 'user experience', 'design', 'roadmap'],
            'legal': ['legal', 'law', 'compliance', 'contract', 'intellectual property', 'patent', 'trademark'],
            'technology': ['technology', 'software', 'app', 'website', 'digital', 'ai', 'automation', 'saas'],
            'strategy': ['strategy', 'business model', 'competition', 'market', 'positioning', 'planning']
        }
        
        categories = []
        for category, keywords in function_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                categories.append(category)
        
        return categories
    
    def extract_trending_topics(self, text: str) -> List[str]:
        """Extract trending topics and keywords"""
        # Remove common words and extract meaningful terms
        stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'her', 'was', 'one', 'our', 'had', 'but', 'now', 'new', 'has', 'how', 'its', 'did', 'get', 'may', 'him', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use', 'will', 'with', 'have', 'this', 'that', 'they', 'been', 'what', 'when', 'where', 'why', 'from', 'there', 'here', 'like', 'just', 'make', 'need', 'want', 'work', 'time', 'good', 'much', 'more', 'than', 'some'}
        
        # Extract words (3+ characters, not stop words)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        meaningful_words = [word for word in words if word not in stop_words and len(word) > 3]
        
        # Count frequency and return top terms
        word_counts = Counter(meaningful_words)
        return [word for word, count in word_counts.most_common(5) if count > 1]
    
    def generate_user_story(self, file_data: Dict, metadata: Dict) -> str:
        """Generate user story from processed data"""
        pain_points = self.identify_pain_points(file_data.get('content', '') + ' ' + file_data.get('title', ''))
        business_functions = self.categorize_business_function(file_data.get('content', '') + ' ' + file_data.get('title', ''))
        
        if not pain_points:
            return ""
        
        # Determine user type based on subreddit and content
        user_type_mapping = {
            'business_ideas': 'aspiring-entrepreneur',
            'startups': 'startup-founder', 
            'business': 'business-owner',
            'smallbusiness': 'small-business-owner',
            'entrepreneur': 'entrepreneur',
            'marketing': 'business-owner',
            'saas': 'startup-founder'
        }
        
        user_type = user_type_mapping.get(metadata.get('subreddit', ''), 'business-owner')
        
        # Determine problem category
        problem_category = business_functions[0] if business_functions else 'general'
        
        # Determine priority based on engagement and pain point clarity
        priority = 'high' if file_data.get('priority_score', 0) > 20 else 'medium' if file_data.get('priority_score', 0) > 10 else 'low'
        
        # Generate user story filename
        date = metadata.get('date', datetime.now().strftime('%Y-%m-%d'))
        filename = f"{date}_{user_type}_{problem_category}_{priority}.md"
        
        # Create user story content
        main_pain_point = pain_points[0]
        
        user_story_content = f"""# User Story: {main_pain_point.title()}

**Date Collected**: {date}
**Source**: {file_data.get('source_url', '')}
**User Type**: {user_type}
**Problem Category**: {problem_category}
**Priority**: {priority.title()}

## User Story
As a {user_type.replace('-', ' ')}, I want to solve {main_pain_point} so that I can grow my business effectively.

## Problem Context
{file_data.get('content', '')[:500]}{'...' if len(file_data.get('content', '')) > 500 else ''}

## Current Pain Points
{chr(10).join(f'- {point}' for point in pain_points)}

## Business Function Impact
{chr(10).join(f'- {func.title()}' for func in business_functions)}

## Engagement Data
- **Original Post Score**: {file_data.get('score', 0)}
- **Comments**: {file_data.get('comments', 0)}
- **Priority Score**: {file_data.get('priority_score', 0)}

## Content Opportunities Generated
- **Lead Magnet**: "How to Solve {main_pain_point.title()}: A Step-by-Step Guide"
- **Newsletter Topic**: "{main_pain_point.title()} - Weekly Solutions and Tips"
- **Handbook Chapter**: "Overcoming {main_pain_point.title()} in {problem_category.title()} Operations"

## Research Questions Generated
- What are the root causes of {main_pain_point}?
- What tools or strategies successfully address this issue?
- How do successful businesses handle {main_pain_point}?
- What's the market size for solutions addressing {main_pain_point}?

## Market Opportunity Assessment
- **Frequency**: Based on recurring appearance in community discussions
- **Severity**: {priority.title()} impact on business operations
- **Solution Gap**: Current availability of solutions needs research
- **Content Potential**: {priority.title()} potential for educational content creation

---
*Generated from Reddit community research - Original post by u/{file_data.get('author', 'unknown')}*
*Automated analysis on {datetime.now().strftime('%Y-%m-%d')}*
"""
        
        return user_story_content, filename
    
    def process_all_files(self) -> Dict:
        """Process all files and generate analysis"""
        files = self.scan_raw_data()
        if not files:
            return self.analysis_results
        
        print(f"🔄 Processing {len(files)} research files...")
        
        high_priority_posts = []
        
        for file_path in files:
            try:
                # Extract metadata from filename
                metadata = self.extract_metadata_from_filename(file_path.name)
                if not metadata:
                    continue
                
                # Parse file content
                file_data = self.parse_markdown_content(file_path)
                if not file_data:
                    continue
                
                # Update counters
                self.analysis_results['total_files'] += 1
                self.analysis_results['subreddit_breakdown'][metadata['subreddit']] += 1
                
                # Extract insights
                pain_points = self.identify_pain_points(file_data.get('content', '') + ' ' + file_data.get('title', ''))
                business_functions = self.categorize_business_function(file_data.get('content', '') + ' ' + file_data.get('title', ''))
                trending_topics = self.extract_trending_topics(file_data.get('content', '') + ' ' + file_data.get('title', ''))
                
                # Update analysis
                for point in pain_points:
                    self.analysis_results['pain_points'][point] += 1
                
                for func in business_functions:
                    self.analysis_results['business_functions'][func] += 1
                
                for topic in trending_topics:
                    self.analysis_results['trending_topics'][topic] += 1
                
                # Generate user story for high-priority posts
                if file_data.get('priority_score', 0) > 15 or file_data.get('score', 0) > 50:
                    user_story_result = self.generate_user_story(file_data, metadata)
                    if user_story_result:
                        story_content, story_filename = user_story_result
                        story_path = self.user_stories_dir / story_filename
                        
                        if not story_path.exists():
                            with open(story_path, 'w', encoding='utf-8') as f:
                                f.write(story_content)
                            self.analysis_results['user_stories_generated'] += 1
                            print(f"  ✅ Generated user story: {story_filename}")
                
                # Track high-priority posts for content opportunities
                if file_data.get('priority_score', 0) > 20:
                    high_priority_posts.append({
                        'title': file_data.get('title', ''),
                        'subreddit': metadata.get('subreddit', ''),
                        'priority': file_data.get('priority_score', 0),
                        'functions': business_functions,
                        'pain_points': pain_points
                    })
                
            except Exception as e:
                print(f"❌ Error processing {file_path.name}: {e}")
                continue
        
        # Generate content opportunities from high-priority posts
        self.generate_content_opportunities(high_priority_posts)
        
        return self.analysis_results
    
    def generate_content_opportunities(self, high_priority_posts: List[Dict]):
        """Generate content opportunities based on analysis"""
        if not high_priority_posts:
            return
        
        # Group by business function
        function_groups = defaultdict(list)
        for post in high_priority_posts:
            for func in post['functions']:
                function_groups[func].append(post)
        
        # Generate opportunities
        for func, posts in function_groups.items():
            if len(posts) >= 2:  # Need at least 2 posts for a content opportunity
                common_themes = []
                for post in posts:
                    common_themes.extend(post['pain_points'])
                
                theme_counts = Counter(common_themes)
                top_theme = theme_counts.most_common(1)[0][0] if theme_counts else f"{func} challenges"
                
                opportunity = {
                    'content_type': 'lead_magnet',
                    'title': f"Solving {top_theme.title()} in {func.title()}",
                    'business_function': func,
                    'supporting_posts': len(posts),
                    'priority_score': sum(post['priority'] for post in posts) / len(posts)
                }
                
                self.analysis_results['content_opportunities'].append(opportunity)
    
    def generate_analysis_report(self) -> str:
        """Generate comprehensive analysis report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_path = self.raw_data_dir / f"data_analysis_report_{timestamp}.md"
        
        # Calculate timeframe
        files = self.scan_raw_data()
        if files:
            dates = [self.extract_metadata_from_filename(f.name).get('date', '') for f in files]
            dates = [d for d in dates if d]
            if dates:
                date_range = f"{min(dates)} to {max(dates)}"
            else:
                date_range = "Unknown"
        else:
            date_range = "No data"
        
        # Build content opportunities section
        opportunities_section = ""
        for i, opp in enumerate(self.analysis_results['content_opportunities'][:5]):
            opportunities_section += f"""### {i+1}. {opp['title']}
- **Type**: {opp['content_type'].replace('_', ' ').title()}
- **Business Function**: {opp['business_function'].title()}
- **Supporting Evidence**: {opp['supporting_posts']} high-priority posts
- **Average Priority Score**: {opp['priority_score']:.1f}

"""

        report_content = f"""# Reddit Data Analysis Report
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Data Period**: {date_range}
**Total Posts Analyzed**: {self.analysis_results['total_files']}

## Executive Summary
This report analyzes Reddit community discussions from business-focused subreddits to identify content creation opportunities and market insights.

## Subreddit Breakdown
{chr(10).join(f'- **r/{sub}**: {count} posts' for sub, count in self.analysis_results['subreddit_breakdown'].most_common())}

## Top Business Pain Points
{chr(10).join(f'- {point} ({count} mentions)' for point, count in self.analysis_results['pain_points'].most_common(10))}

## Business Function Analysis
{chr(10).join(f'- **{func.title()}**: {count} posts' for func, count in self.analysis_results['business_functions'].most_common())}

## Trending Topics
{chr(10).join(f'- {topic} ({count} mentions)' for topic, count in self.analysis_results['trending_topics'].most_common(15))}

## Content Creation Opportunities
{opportunities_section}

## User Stories Generated
- **Total User Stories Created**: {self.analysis_results['user_stories_generated']}
- **Location**: `{self.user_stories_dir}/`
- **Format**: Following CLAUDE.md specifications

## Recommendations for Content Strategy

### Immediate Opportunities (Next 2 Weeks)
1. **Lead Magnets**: Focus on top 3 pain points with multiple mentions
2. **Newsletter Topics**: Address trending topics from multiple subreddits
3. **Social Content**: Create quick tips around frequently mentioned challenges

### Medium-term Content (Next Month)
1. **Comprehensive Handbooks**: Develop guides for business functions with 5+ posts
2. **Research Reports**: Analyze trends and provide market insights
3. **Video Content**: Create tutorials addressing top pain points

### Long-term Strategy (Next Quarter)
1. **Content Series**: Develop systematic approaches to recurring problems
2. **Community Engagement**: Create content that resonates with identified pain points
3. **Authority Building**: Position as expert in high-frequency problem areas

## Data Quality Insights
- **High-Priority Posts**: {len([post for post in self.analysis_results.get('high_priority_posts', []) if post.get('priority', 0) > 20])} posts with priority score > 20
- **Business Relevance**: Focus on posts with clear business applications
- **Community Validation**: Prioritize solutions to frequently mentioned problems

## Next Steps
1. **Review User Stories**: Examine generated user stories in `{self.user_stories_dir}/`
2. **Content Calendar**: Plan content creation around identified opportunities
3. **Gemini Analysis**: Use this data for deep research with AI tools
4. **Performance Tracking**: Monitor content success against identified pain points

---
*This analysis identifies genuine business problems from community discussions for ethical content creation focused on providing value and solutions.*
"""
        
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            print(f"📊 Analysis report generated: {report_path}")
            return str(report_path)
        except Exception as e:
            print(f"❌ Error generating report: {e}")
            return ""
    
    def organize_files_by_priority(self):
        """Organize files into subdirectories by priority level"""
        priority_dirs = {
            'high-priority': self.raw_data_dir / 'high-priority',
            'medium-priority': self.raw_data_dir / 'medium-priority', 
            'low-priority': self.raw_data_dir / 'low-priority'
        }
        
        for dir_path in priority_dirs.values():
            dir_path.mkdir(exist_ok=True)
        
        files = self.scan_raw_data()
        moved_count = 0
        
        for file_path in files:
            try:
                file_data = self.parse_markdown_content(file_path)
                priority_score = file_data.get('priority_score', 0)
                
                if priority_score > 20:
                    target_dir = priority_dirs['high-priority']
                elif priority_score > 10:
                    target_dir = priority_dirs['medium-priority']
                else:
                    target_dir = priority_dirs['low-priority']
                
                target_path = target_dir / file_path.name
                if not target_path.exists():
                    shutil.move(str(file_path), str(target_path))
                    moved_count += 1
                    
            except Exception as e:
                print(f"❌ Error organizing {file_path.name}: {e}")
                continue
        
        print(f"📁 Organized {moved_count} files by priority level")

def main():
    """Main execution function"""
    processor = RedditDataProcessor()
    
    print("🔄 Starting Reddit data analysis and processing...")
    
    # Process all files
    results = processor.process_all_files()
    
    if results['total_files'] > 0:
        print(f"\n📊 Analysis Complete!")
        print(f"- **Total Files Processed**: {results['total_files']}")
        print(f"- **User Stories Generated**: {results['user_stories_generated']}")
        print(f"- **Content Opportunities Identified**: {len(results['content_opportunities'])}")
        print(f"- **Top Business Functions**: {', '.join([func for func, count in results['business_functions'].most_common(3)])}")
        
        # Generate comprehensive report
        report_path = processor.generate_analysis_report()
        if report_path:
            print(f"📋 Detailed report saved: {report_path}")
        
        # Organize files by priority
        processor.organize_files_by_priority()
        
        print(f"\n✅ Processing complete! Check:")
        print(f"- User stories: {processor.user_stories_dir}/")
        print(f"- Analysis report: {processor.raw_data_dir}/")
        print(f"- Organized files: {processor.raw_data_dir}/[priority-level]/")
        
        print(f"\n🎯 Next Steps:")
        print("1. Review generated user stories for content planning")
        print("2. Use analysis report for Gemini deep-research prompts")
        print("3. Focus on high-priority files for immediate content creation")
        
    else:
        print("⚠️  No files found to process. Run scraping scripts first.")

if __name__ == "__main__":
    main()