#!/usr/bin/env python3
"""
Gemini Content Generator
Feeds Reddit research data to Gemini for automated content creation
"""

import os
import json
import time
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

class GeminiContentGenerator:
    def __init__(self, research_dir="01-research-raw", output_base_dir="."):
        self.research_dir = Path(research_dir)
        self.output_base_dir = Path(output_base_dir)
        
        # Content output directories
        self.lead_magnets_dir = self.output_base_dir / "03-lead-magnets"
        self.newsletters_dir = self.output_base_dir / "04-newsletters"
        self.handbooks_dir = self.output_base_dir / "05-handbooks"
        self.research_reports_dir = self.output_base_dir / "06-research-reports"
        
        # Create directories
        for dir_path in [self.lead_magnets_dir, self.newsletters_dir, 
                        self.handbooks_dir, self.research_reports_dir]:
            dir_path.mkdir(exist_ok=True)
        
        # Initialize Gemini
        self.setup_gemini()
        
    def setup_gemini(self):
        """Initialize Gemini API"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            print("❌ GEMINI_API_KEY not found in environment variables")
            print("   Set it in .env file or environment")
            self.model = None
            return
        
        try:
            genai.configure(api_key=api_key)
            
            # Configure generation settings
            self.generation_config = {
                "temperature": 0.7,
                "top_p": 0.8,
                "top_k": 40,
                "max_output_tokens": 4000,
            }
            
            # Initialize model
            self.model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                generation_config=self.generation_config
            )
            
            print("✅ Gemini API initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Gemini: {e}")
            self.model = None
    
    def load_research_data(self) -> List[Dict]:
        """Load all enhanced research files"""
        if not self.research_dir.exists():
            print(f"❌ Research directory not found: {self.research_dir}")
            return []
        
        research_files = list(self.research_dir.glob("*_enhanced.md"))
        print(f"📁 Found {len(research_files)} enhanced research files")
        
        research_data = []
        
        for file_path in research_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract metadata from enhanced files
                metadata = self.extract_file_metadata(content, file_path.name)
                if metadata:
                    research_data.append({
                        'filename': file_path.name,
                        'filepath': str(file_path),
                        'content': content,
                        **metadata
                    })
                    
            except Exception as e:
                print(f"❌ Error reading {file_path.name}: {e}")
                continue
        
        # Sort by relevance score (highest first)
        research_data.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        print(f"✅ Loaded {len(research_data)} research files")
        return research_data
    
    def extract_file_metadata(self, content: str, filename: str) -> Optional[Dict]:
        """Extract metadata from enhanced markdown files"""
        try:
            metadata = {'filename': filename}
            
            # Extract title
            title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
            metadata['title'] = title_match.group(1) if title_match else "Unknown"
            
            # Extract subreddit
            subreddit_match = re.search(r'\*\*Subreddit\*\*: r/(.+)', content)
            metadata['subreddit'] = subreddit_match.group(1) if subreddit_match else "unknown"
            
            # Extract engagement metrics
            score_match = re.search(r'\*\*Score\*\*: (\d+)', content)
            metadata['score'] = int(score_match.group(1)) if score_match else 0
            
            comments_match = re.search(r'\*\*Comments\*\*: (\d+)', content)
            metadata['comments'] = int(comments_match.group(1)) if comments_match else 0
            
            # Extract relevance score
            relevance_match = re.search(r'\*\*Business Relevance Score\*\*: ([\d.]+)', content)
            metadata['relevance_score'] = float(relevance_match.group(1)) if relevance_match else 0.0
            
            # Extract opportunity type
            opportunity_match = re.search(r'\*\*Opportunity Type\*\*: (.+)', content)
            metadata['opportunity_type'] = opportunity_match.group(1) if opportunity_match else "general"
            
            # Extract post content
            post_content_match = re.search(r'## Original Post Content\n(.*?)(?=\n## |$)', content, re.DOTALL)
            metadata['post_content'] = post_content_match.group(1).strip() if post_content_match else ""
            
            # Extract flair if available
            flair_match = re.search(r'\*\*Post Flair\*\*: (.+)', content)
            metadata['flair'] = flair_match.group(1) if flair_match else None
            
            return metadata
            
        except Exception as e:
            print(f"❌ Error extracting metadata from {filename}: {e}")
            return None
    
    def generate_research_analysis(self, research_data: List[Dict]) -> str:
        """Generate comprehensive research analysis using Gemini"""
        if not self.model or not research_data:
            return ""
        
        print("🔄 Generating comprehensive research analysis with Gemini...")
        
        # Prepare research summary for Gemini
        research_summary = self.prepare_research_summary(research_data)
        
        prompt = f"""You are a business research analyst specializing in startup and entrepreneurship insights. Analyze the following Reddit community research data to identify market opportunities, trends, and content creation strategies.

RESEARCH DATA:
{research_summary}

Please provide a comprehensive analysis covering:

1. **Market Opportunity Analysis**
   - Top 5 business opportunities identified
   - Market size and potential for each opportunity
   - Target audience for each opportunity
   - Competition analysis and market gaps

2. **Pain Point Analysis** 
   - Most frequently mentioned business problems
   - Severity and frequency of each problem
   - Currently available solutions and their limitations
   - Underserved market segments

3. **Content Strategy Recommendations**
   - High-priority content topics based on engagement data
   - Content format recommendations (guides, courses, tools)
   - Lead magnet opportunities with highest potential
   - Newsletter themes that would resonate with audience

4. **Business Function Insights**
   - Most discussed business areas (marketing, sales, operations, etc.)
   - Emerging trends in each business function
   - Technology adoption patterns in small businesses
   - Skill gaps and education opportunities

5. **Implementation Roadmap**
   - Immediate content creation priorities (next 30 days)
   - Medium-term content strategy (next 3 months)
   - Long-term authority building approach (next 12 months)
   - Success metrics and KPIs to track

6. **Actionable Insights**
   - Specific content ideas with target audience
   - Revenue opportunities identified from the research
   - Partnership and collaboration possibilities
   - Tools and resources needed to capitalize on opportunities

Format your response as a detailed business report with clear sections, bullet points, and actionable recommendations. Focus on insights that can directly inform content creation and business strategy decisions.
"""
        
        try:
            response = self.model.generate_content(prompt)
            analysis = response.text
            
            # Save analysis report
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            report_file = self.research_reports_dir / f"gemini_market_analysis_{timestamp}.md"
            
            report_content = f"""# Gemini Market Analysis Report - {datetime.now().strftime('%Y-%m-%d')}

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Data Sources**: {len(research_data)} enhanced Reddit posts
**Total Engagement**: {sum(d.get('score', 0) for d in research_data)} upvotes, {sum(d.get('comments', 0) for d in research_data)} comments
**Average Relevance Score**: {sum(d.get('relevance_score', 0) for d in research_data) / len(research_data):.1f}

---

{analysis}

---

## Source Data Summary
**Subreddits Analyzed**: {', '.join(set(d.get('subreddit', '') for d in research_data))}
**Date Range**: {min(d.get('filename', '')[:10] for d in research_data)} to {max(d.get('filename', '')[:10] for d in research_data)}
**High-Priority Posts**: {len([d for d in research_data if d.get('relevance_score', 0) > 10])}

*This analysis was generated using Gemini AI based on enhanced Reddit community research data.*
"""
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
                
            print(f"✅ Research analysis saved: {report_file}")
            return str(report_file)
            
        except Exception as e:
            print(f"❌ Error generating analysis: {e}")
            return ""
    
    def prepare_research_summary(self, research_data: List[Dict]) -> str:
        """Prepare research data summary for Gemini input"""
        summary_parts = []
        
        for i, data in enumerate(research_data[:15], 1):  # Limit to top 15 posts
            summary = f"""
POST {i}: {data.get('title', 'Unknown')}
- Subreddit: r/{data.get('subreddit', 'unknown')}
- Engagement: {data.get('score', 0)} upvotes, {data.get('comments', 0)} comments
- Relevance Score: {data.get('relevance_score', 0):.1f}
- Opportunity Type: {data.get('opportunity_type', 'general')}
- Flair: {data.get('flair', 'None')}

Content Preview:
{data.get('post_content', '')[:800]}{'...' if len(data.get('post_content', '')) > 800 else ''}
"""
            summary_parts.append(summary)
        
        return "\n".join(summary_parts)
    
    def generate_lead_magnet(self, research_data: List[Dict], topic: str = None) -> str:
        """Generate a lead magnet based on research data"""
        if not self.model or not research_data:
            return ""
        
        print(f"🔄 Generating lead magnet{f' on {topic}' if topic else ''}...")
        
        # Select relevant research data
        if topic:
            relevant_data = [d for d in research_data if topic.lower() in d.get('title', '').lower() or 
                           topic.lower() in d.get('post_content', '').lower()][:5]
        else:
            relevant_data = research_data[:5]  # Top 5 by relevance
        
        research_summary = self.prepare_research_summary(relevant_data)
        primary_topic = topic or relevant_data[0].get('title', 'Business Strategy')
        
        prompt = f"""Create a high-value lead magnet based on this Reddit community research. The lead magnet should solve a real problem identified in the community discussions.

TOPIC FOCUS: {primary_topic}

RESEARCH DATA:
{research_summary}

Create a comprehensive lead magnet with the following structure:

**LEAD MAGNET TITLE**: Create a compelling title (10-15 words) that promises a specific outcome

**LEAD MAGNET TYPE**: Choose the most appropriate format:
- Step-by-step guide
- Checklist/toolkit  
- Template collection
- Mini-course/framework

**CONTENT STRUCTURE**:

1. **Introduction & Problem Definition** (200-300 words)
   - Hook with a compelling statistic or insight
   - Define the problem this lead magnet solves
   - Explain why this problem matters to the target audience

2. **Main Content** (1500-2000 words)
   - Provide actionable, step-by-step solutions
   - Include specific examples from the research
   - Add templates, checklists, or frameworks
   - Address common obstacles and how to overcome them

3. **Implementation Guide** (300-400 words)  
   - Clear next steps for readers
   - Timeline for implementation
   - Success metrics to track
   - Common mistakes to avoid

4. **Resources & Tools** (200-300 words)
   - Recommended tools and software
   - Additional reading and resources
   - Templates and worksheets (describe what to include)

5. **Next Steps & Call-to-Action** (100-200 words)
   - What to do after completing the guide
   - Invitation to newsletter for advanced strategies
   - Community or support resources

**REQUIREMENTS**:
- Provide immediate, actionable value
- Include specific examples from the research data
- Make it implementable within 7-14 days
- Target audience: {relevant_data[0].get('subreddit', 'business').replace('_', ' ').title()} community members
- Tone: Professional but accessible, encouraging

Generate the complete lead magnet content ready for formatting as a PDF.
"""
        
        try:
            response = self.model.generate_content(prompt)
            lead_magnet_content = response.text
            
            # Generate filename
            safe_title = re.sub(r'[^\w\-_.]', '-', primary_topic.lower())[:30]
            timestamp = datetime.now().strftime('%Y-%m-%d')
            filename = f"{timestamp}_{safe_title}_lead-magnet.md"
            file_path = self.lead_magnets_dir / filename
            
            # Create complete lead magnet file
            complete_content = f"""# Lead Magnet: {primary_topic}

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Source**: {len(relevant_data)} high-engagement Reddit posts
**Target Audience**: {relevant_data[0].get('subreddit', 'business').replace('_', ' ').title()} community

---

{lead_magnet_content}

---

## Source Research Summary
{chr(10).join(f'- {d.get("title", "Unknown")} (Score: {d.get("score", 0)}, Comments: {d.get("comments", 0)})' for d in relevant_data)}

*This lead magnet was generated using Gemini AI based on real community problems and discussions.*
"""
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(complete_content)
            
            print(f"✅ Lead magnet saved: {file_path}")
            return str(file_path)
            
        except Exception as e:
            print(f"❌ Error generating lead magnet: {e}")
            return ""
    
    def generate_newsletter_content(self, research_data: List[Dict]) -> str:
        """Generate newsletter content based on research"""
        if not self.model or not research_data:
            return ""
        
        print("🔄 Generating newsletter content...")
        
        # Get recent data (last week)
        recent_data = research_data[:10]  # Top 10 by relevance
        research_summary = self.prepare_research_summary(recent_data)
        
        prompt = f"""Create a weekly newsletter based on the latest business community discussions and insights from Reddit.

LATEST COMMUNITY RESEARCH:
{research_summary}

Create a comprehensive newsletter with the following structure:

**SUBJECT LINE OPTIONS** (3 compelling options):
- Option 1: News/trend focused
- Option 2: Problem/solution focused  
- Option 3: Insight/opportunity focused

**NEWSLETTER CONTENT**:

1. **Opening Hook** (100-150 words)
   - Start with an intriguing question or statistic from the research
   - Connect to current business trends
   - Preview the value readers will get

2. **Main Feature: Community Insights** (400-500 words)
   - Highlight the most interesting discussion or trend
   - Provide analysis and commentary
   - Extract actionable insights
   - Include specific examples and data points

3. **Quick Insights Roundup** (300-350 words)
   - 3-4 brief insights from different discussions
   - "What I'm seeing in the [business] community this week"
   - Emerging patterns and trends
   - Brief analysis of each insight

4. **Community Spotlight** (200-250 words)  
   - Highlight an interesting business problem or solution
   - Anonymous case study from the research
   - Ask readers a related question for engagement

5. **Resources & Recommendations** (150-200 words)
   - 3-4 valuable resources discovered from the discussions
   - Mix of free and premium tools/content
   - Brief explanation of value for each

6. **Next Week Preview & CTA** (100-150 words)
   - Tease upcoming content or focus areas
   - Encourage engagement and replies
   - Promote relevant lead magnet or resource

**REQUIREMENTS**:
- Tone: {recent_data[0].get('subreddit', 'business').replace('_', ' ').title()} community insider, knowledgeable but approachable
- Include specific data points and engagement metrics
- Focus on actionable insights, not just information
- Encourage community building and engagement
- Total length: 1200-1500 words

Generate newsletter content ready for email distribution.
"""
        
        try:
            response = self.model.generate_content(prompt)
            newsletter_content = response.text
            
            # Save newsletter
            timestamp = datetime.now().strftime('%Y-%m-%d')
            filename = f"{timestamp}_weekly-business-newsletter.md"
            file_path = self.newsletters_dir / filename
            
            complete_content = f"""# Weekly Business Newsletter - {datetime.now().strftime('%Y-%m-%d')}

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Source Data**: {len(recent_data)} recent community discussions
**Total Community Engagement**: {sum(d.get('score', 0) for d in recent_data)} upvotes, {sum(d.get('comments', 0) for d in recent_data)} comments

---

{newsletter_content}

---

## This Week's Data Sources
{chr(10).join(f'- r/{d.get("subreddit", "unknown")}: {d.get("title", "Unknown")[:60]}... ({d.get("score", 0)}↑ {d.get("comments", 0)}💬)' for d in recent_data)}

*Newsletter content generated using Gemini AI based on real-time business community insights.*
"""
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(complete_content)
            
            print(f"✅ Newsletter saved: {file_path}")
            return str(file_path)
            
        except Exception as e:
            print(f"❌ Error generating newsletter: {e}")
            return ""
    
    def run_full_content_generation(self) -> Dict[str, str]:
        """Run complete content generation pipeline"""
        if not self.model:
            print("❌ Gemini not available - check API key")
            return {}
        
        print("🚀 Starting Gemini Content Generation Pipeline")
        print(f"📁 Research directory: {self.research_dir}")
        print(f"📁 Output base directory: {self.output_base_dir}")
        print("-" * 60)
        
        # Load research data
        research_data = self.load_research_data()
        if not research_data:
            print("❌ No research data found")
            return {}
        
        results = {}
        
        try:
            # Generate comprehensive market analysis
            print("=" * 40)
            print("PHASE 1: Market Analysis")
            print("=" * 40)
            analysis_file = self.generate_research_analysis(research_data)
            if analysis_file:
                results['market_analysis'] = analysis_file
            
            time.sleep(2)  # Rate limiting
            
            # Generate lead magnet based on top opportunity
            print("=" * 40)
            print("PHASE 2: Lead Magnet Creation")
            print("=" * 40)
            top_topic = research_data[0].get('title', '') if research_data else None
            lead_magnet_file = self.generate_lead_magnet(research_data, top_topic)
            if lead_magnet_file:
                results['lead_magnet'] = lead_magnet_file
            
            time.sleep(2)  # Rate limiting
            
            # Generate newsletter content
            print("=" * 40)
            print("PHASE 3: Newsletter Content")
            print("=" * 40)
            newsletter_file = self.generate_newsletter_content(research_data)
            if newsletter_file:
                results['newsletter'] = newsletter_file
            
            print("=" * 40)
            print("CONTENT GENERATION COMPLETE")
            print("=" * 40)
            
            if results:
                print("✅ Generated content:")
                for content_type, file_path in results.items():
                    print(f"   📄 {content_type.replace('_', ' ').title()}: {file_path}")
                
                print("\n🎯 Next steps:")
                print("1. Review generated content for accuracy and brand voice")
                print("2. Edit and customize content as needed")
                print("3. Format lead magnet as PDF")
                print("4. Set up newsletter for distribution")
                print("5. Use market analysis for strategic planning")
            else:
                print("⚠️  No content generated - check API key and research data")
            
            return results
            
        except Exception as e:
            print(f"❌ Error in content generation pipeline: {e}")
            return {}

def main():
    """Main execution function"""
    generator = GeminiContentGenerator()
    
    if not generator.model:
        print("\n🔧 SETUP REQUIRED:")
        print("1. Get Gemini API key from: https://makersuite.google.com/app/apikey")
        print("2. Add to .env file: GEMINI_API_KEY=your_api_key_here")
        print("3. Run enhanced Reddit scraping first to collect data")
        return
    
    results = generator.run_full_content_generation()
    
    if results:
        print(f"\n🎉 Content generation completed successfully!")
        print(f"📊 Generated {len(results)} content pieces")
        print("🔄 Ready for review and distribution")
    else:
        print("\n⚠️  Content generation completed with issues")

if __name__ == "__main__":
    main()