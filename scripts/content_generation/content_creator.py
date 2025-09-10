#!/usr/bin/env python3
# Content Creator - Generate lead magnets, newsletters, handbooks from case studies

import os
import time
import random
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()

class ContentCreator:
    def __init__(self, case_studies_dir="08-case-studies", output_dir="10-content-output"):
        self.case_studies_dir = Path(case_studies_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.setup_gemini()
        
    def retry_with_backoff(self, func, *args, max_retries=3, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                self.logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {wait_time:.1f}s...")
                time.sleep(wait_time)
        return None
        
    def setup_logging(self):
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def setup_gemini(self):
        try:
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                self.logger.error("GEMINI_API_KEY not found")
                self.model = None
                return
                
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name='gemini-2.5-pro',
                generation_config={
                    "temperature": 0.5,
                    "top_p": 0.9,
                    "max_output_tokens": 8000,
                }
            )
            self.logger.info("Gemini 2.5 Pro initialized for content creation")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
            
    def load_case_studies(self) -> List[Dict]:
        if not self.case_studies_dir.exists():
            self.logger.error(f"Case studies directory not found: {self.case_studies_dir}")
            return []
            
        case_studies = []
        files = list(self.case_studies_dir.glob("case_study_*.md"))
        
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                parts = file.stem.split('_')
                if len(parts) >= 4:
                    category = parts[2]
                    angle = parts[3]
                    
                    case_studies.append({
                        'filename': file.name,
                        'category': category,
                        'angle': angle,
                        'content': content,
                        'path': str(file)
                    })
                    
            except Exception as e:
                self.logger.warning(f"Could not process {file}: {e}")
                
        self.logger.info(f"Loaded {len(case_studies)} case studies")
        return case_studies
        
    def generate_lead_magnet(self, case_study: Dict) -> str:
        if not self.model:
            return ""
            
        prompt = f"""Transform this case study into a comprehensive lead magnet guide.

SOURCE CASE STUDY:
{case_study['content'][:30000]}

Create a lead magnet titled: "The {case_study['category'].replace('_', ' ').title()} Opportunity Guide: {case_study['angle'].replace('_', ' ').title()}"

Structure:
**1. EXECUTIVE OVERVIEW (200 words)**
- Key market opportunities identified
- Why this matters now
- What readers will gain

**2. THE 5 CRITICAL INSIGHTS (400 words)**
- Extract the 5 most actionable insights from the case study
- Present as numbered insights with specific examples
- Focus on implementable strategies

**3. OPPORTUNITY FRAMEWORK (300 words)**
- Step-by-step framework based on findings
- Actionable steps readers can take immediately
- Specific tools and resources mentioned

**4. SUCCESS METRICS & KPIs (200 words)**
- How to measure progress
- Key performance indicators to track
- Benchmarks for success

**5. IMPLEMENTATION CHECKLIST (150 words)**
- Practical checklist format
- Immediate action items
- 30/60/90 day milestones

**6. ADDITIONAL RESOURCES (100 words)**
- Recommended tools and platforms
- Further reading suggestions
- Community resources

Write in an engaging, authoritative tone that positions the reader as capable of implementing these strategies. Include specific data points and examples from the research."""

        return self.retry_with_backoff(lambda: self.model.generate_content(prompt).text)
            
    def generate_newsletter(self, case_studies: List[Dict]) -> str:
        if not self.model:
            return ""
            
        combined_content = ""
        for study in case_studies[:3]:
            combined_content += f"\n\n## {study['category']} - {study['angle']}\n"
            combined_content += study['content'][:8000]
            
        prompt = f"""Create a comprehensive newsletter from these business intelligence case studies.

NEWSLETTER TITLE: "Business Intelligence Weekly: Market Opportunities & Strategic Insights"

CASE STUDIES DATA:
{combined_content[:35000]}

Newsletter Structure:

**📊 MARKET INTELLIGENCE BRIEF**
- 3-sentence summary of this week's key findings
- Most significant market opportunity identified

**🎯 SPOTLIGHT: [Category] OPPORTUNITIES**
- Deep dive into one category's key opportunities
- Specific market gaps and how to capitalize on them
- Include data points and real examples

**💡 STRATEGIC INSIGHTS**
- 3 actionable insights from across all case studies
- Cross-industry patterns and trends
- What successful businesses are doing differently

**🚀 IMPLEMENTATION FOCUS**
- One specific strategy readers can implement this week
- Step-by-step action plan
- Expected outcomes and timeline

**📈 MARKET TRENDS TO WATCH**
- Emerging trends across categories
- Early indicators of market shifts
- Opportunities for early movers

**🔧 TOOLS & RESOURCES**
- Recommended tools mentioned in research
- Free resources and platforms
- Community recommendations

**📅 NEXT WEEK PREVIEW**
- What we're researching next
- Categories to be analyzed
- Reader feedback and requests

Write in an authoritative but accessible tone. Include specific examples and data points from the case studies. Make it actionable for business owners and entrepreneurs."""

        return self.retry_with_backoff(lambda: self.model.generate_content(prompt).text)
            
    def generate_handbook(self, case_studies: List[Dict]) -> str:
        if not self.model:
            return ""
            
        category_content = {}
        for study in case_studies:
            category = study['category']
            if category not in category_content:
                category_content[category] = []
            category_content[category].append(study['content'][:10000])
            
        combined_insights = ""
        for category, contents in category_content.items():
            combined_insights += f"\n\n### {category.replace('_', ' ').title()}\n"
            combined_insights += "\n".join(contents)
            
        prompt = f"""Create a comprehensive business handbook from these case study insights.

HANDBOOK TITLE: "The Modern Business Intelligence Handbook: Market Opportunities & Strategic Frameworks"

CASE STUDY INSIGHTS:
{combined_insights[:40000]}

Handbook Structure:

**INTRODUCTION & METHODOLOGY**
- How this research was conducted
- Why community-driven intelligence matters
- How to use this handbook

**PART I: MARKET LANDSCAPE OVERVIEW**
- Current state of business opportunities
- Major trends across industries
- Key challenges facing entrepreneurs

**PART II: CATEGORY DEEP DIVES**
For each business category covered:
- Market opportunity analysis
- Competitive landscape insights
- Customer behavior patterns
- Revenue optimization strategies

**PART III: STRATEGIC FRAMEWORKS**
- Universal business principles identified
- Cross-category success patterns
- Implementation methodologies
- Risk mitigation strategies

**PART IV: ACTIONABLE PLAYBOOKS**
- Step-by-step implementation guides
- Tool and resource recommendations
- Success metrics and KPIs
- Common pitfalls to avoid

**PART V: FUTURE OPPORTUNITIES**
- Emerging trends and technologies
- Underserved market segments
- Strategic positioning for growth
- Long-term market predictions

**APPENDICES**
- Tool and platform directory
- Resource library
- Community connections
- Further reading

Write as a comprehensive reference guide that entrepreneurs and business leaders can return to repeatedly. Include specific frameworks, checklists, and actionable strategies throughout."""

        return self.retry_with_backoff(lambda: self.model.generate_content(prompt).text)
            
    def generate_user_stories(self, case_studies: List[Dict]) -> str:
        if not self.model:
            return ""
            
        user_contexts = ""
        for study in case_studies[:3]:
            user_contexts += f"\n\nCategory: {study['category']}\n"
            user_contexts += study['content'][:8000]
            
        prompt = f"""Extract and create detailed user stories from these business case studies.

CASE STUDY DATA:
{user_contexts[:30000]}

Generate comprehensive user stories in this format:

**USER STORY COLLECTION: Business Intelligence Insights**

For each major user persona identified:

**PERSONA: [User Type]**
- **Background**: Who they are, experience level, current situation
- **Core Story**: As a [user type], I want [goal] so that [benefit]
- **Pain Points**: Current frustrations and barriers
- **Success Criteria**: What success looks like for them
- **User Journey**: Step-by-step process they need to follow
- **Tools Needed**: Specific tools and resources required
- **Acceptance Criteria**: Measurable outcomes

**EXAMPLE USER STORIES:**

**Story 1: Early-Stage E-commerce Entrepreneur**
- As a first-time e-commerce founder with limited budget
- I want an affordable, all-in-one platform solution
- So that I can test my business idea without high upfront costs
- Success criteria: Launch store for under $100/month, process first sale within 30 days

**Story 2: B2B Product Founder**
- As a B2B software founder with unvalidated idea
- I want access to my target audience for feedback
- So that I can validate demand before building the product
- Success criteria: Get feedback from 50+ target users, validate problem/solution fit

Extract 5-8 distinct user stories from the case study data, focusing on the most common user types and their specific needs identified in the research."""

        return self.retry_with_backoff(lambda: self.model.generate_content(prompt).text)
            
    def save_content(self, content: str, content_type: str, category: str = "") -> str:
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        
        if category:
            filename = f"{content_type}_{category}_{timestamp}.md"
        else:
            filename = f"{content_type}_{timestamp}.md"
            
        file_path = self.output_dir / filename
        
        header = f"""# {content_type.replace('_', ' ').title()}

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Source**: Business Intelligence Case Studies  
**Content Type**: {content_type.replace('_', ' ').title()}  

---

{content}

---

*Generated from comprehensive business intelligence research and case study analysis*
"""
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(header)
            self.logger.info(f"Content saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error saving content: {e}")
            return ""
            
    def create_all_content(self) -> Dict[str, List[str]]:
        case_studies = self.load_case_studies()
        if not case_studies:
            return {}
            
        generated_content = {}
        
        # Generate lead magnets for each case study
        self.logger.info("Generating lead magnets...")
        generated_content['lead_magnets'] = []
        for study in case_studies:
            content = self.generate_lead_magnet(study)
            if content:
                file_path = self.save_content(content, "lead_magnet", f"{study['category']}_{study['angle']}")
                if file_path:
                    generated_content['lead_magnets'].append(file_path)
            time.sleep(3 + random.uniform(0, 2))
            
        # Generate newsletter
        self.logger.info("Generating newsletter...")
        newsletter_content = self.generate_newsletter(case_studies)
        if newsletter_content:
            file_path = self.save_content(newsletter_content, "newsletter")
            generated_content['newsletter'] = [file_path] if file_path else []
        time.sleep(2)
        
        # Generate handbook
        self.logger.info("Generating handbook...")
        handbook_content = self.generate_handbook(case_studies)
        if handbook_content:
            file_path = self.save_content(handbook_content, "handbook")
            generated_content['handbook'] = [file_path] if file_path else []
        time.sleep(2)
        
        # Generate user stories
        self.logger.info("Generating user stories...")
        user_stories_content = self.generate_user_stories(case_studies)
        if user_stories_content:
            file_path = self.save_content(user_stories_content, "user_stories")
            generated_content['user_stories'] = [file_path] if file_path else []
            
        return generated_content

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Create content from case studies')
    parser.add_argument('--case-studies-dir', default='08-case-studies', help='Case studies directory')
    parser.add_argument('--output-dir', default='10-content-output', help='Output directory')
    
    args = parser.parse_args()
    
    creator = ContentCreator(args.case_studies_dir, args.output_dir)
    results = creator.create_all_content()
    
    total_content = sum(len(items) for items in results.values())
    
    if total_content > 0:
        print(f"Generated {total_content} content pieces!")
        for content_type, files in results.items():
            print(f"  {content_type}: {len(files)} files")
    else:
        print("No content generated")
        exit(1)

if __name__ == "__main__":
    main()