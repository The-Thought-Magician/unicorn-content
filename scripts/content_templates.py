#!/usr/bin/env python3
"""
Content Generation Templates
Simplified prompt templates for Gemini content generation
"""

from datetime import datetime


class ContentTemplates:
    @staticmethod
    def get_analysis_prompt(data: str) -> str:
        """Template for market analysis"""
        return f"""Analyze this Reddit business data for market opportunities:

{data}

Provide analysis covering:
1. **Market Trends**: 3-5 key trends with evidence
2. **Business Opportunities**: Top opportunities ranked by potential
3. **Pain Points**: Common problems across discussions
4. **Solutions**: Potential business solutions

Focus on actionable insights with specific examples."""
    
    @staticmethod
    def get_lead_magnet_prompt(data: str, title: str) -> str:
        """Template for lead magnet generation"""
        return f"""Create a comprehensive lead magnet based on this business problem:

Title: {title}
Data: {data}

Generate a complete guide with:

**TITLE**: Create an engaging title for the lead magnet

**1. Introduction (200 words)**
- Problem definition and impact
- Why this matters for small businesses
- What readers will learn

**2. Main Content (1200 words)**
- Step-by-step solution framework
- Practical implementation guide
- Real-world examples and case studies
- Tools and resources needed

**3. Implementation Guide (300 words)**
- Next steps and timeline
- Success metrics
- Common pitfalls to avoid

**4. Resources & Tools (200 words)**
- Recommended tools and platforms
- Additional reading
- Templates and worksheets

Focus on immediate actionable value and practical implementation."""
    
    @staticmethod
    def get_newsletter_prompt(data: str) -> str:
        """Template for newsletter content"""
        return f"""Create weekly newsletter content from these business discussions:

{data}

Generate newsletter with:

**SUBJECT LINES** (3 options):
- News/trend focused option
- Problem/solution focused option  
- Insight/opportunity focused option

**CONTENT STRUCTURE**:

1. **Opening Hook** (100 words): Key insight from the week

2. **Main Feature** (300 words): Deep dive into top opportunity/trend

3. **Quick Insights** (200 words): 3-4 bite-sized insights

4. **Community Spotlight** (150 words): Highlight interesting discussion

5. **Action Items** (100 words): What subscribers should do this week

Keep tone conversational and insights actionable."""


class ContentFormatter:
    @staticmethod
    def format_lead_magnet(title: str, content: str, source_summary: str) -> str:
        """Format lead magnet with proper structure"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return f"""# Lead Magnet: {title}

**Generated**: {timestamp}
**Source**: Reddit business community discussions
**Target Audience**: Small business owners and entrepreneurs

---

{content}

---

## Source Research Summary
{source_summary}

*This lead magnet was generated using Gemini AI based on real community problems and discussions.*
"""
    
    @staticmethod
    def format_newsletter(content: str, source_count: int) -> str:
        """Format newsletter with proper structure"""
        timestamp = datetime.now().strftime('%Y-%m-%d')
        
        return f"""# Weekly Business Newsletter - {timestamp}

**Generated**: {timestamp}
**Source Data**: {source_count} community discussions
**Focus**: Business insights and market opportunities

---

{content}

---

*This newsletter was curated from real business community discussions and enhanced with AI analysis.*
"""
    
    @staticmethod
    def format_analysis(content: str, file_count: int, total_engagement: int) -> str:
        """Format market analysis with proper structure"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return f"""# Gemini Market Analysis Report - {timestamp}

**Generated**: {timestamp}
**Data Sources**: {file_count} research files
**Total Community Engagement**: {total_engagement} interactions
**Analysis Focus**: Market opportunities and business trends

---

{content}

---

*This analysis was generated using Gemini AI to transform community insights into actionable business intelligence.*
"""