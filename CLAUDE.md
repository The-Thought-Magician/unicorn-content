# CLAUDE.md

## Important Guidelines to Strictly Follow When Working with Codebase
1. Always use proper naming convention, dont use terms like revised, fixed or anything else. If say Something is x file name, it should remain x file name. 
2. Ensure the codebase is always structured. No unorganized or messy code should be committed. 
3. Each file should contain not more than 300 lines of code.
4. Write clear and concise commit messages that accurately describe the changes made.
5. Dont use comments more than one line - example " this is a comment about code below" 
6. The code must never be overengineered. Think Simple. 
7. Never use subagents unless asked to/ 
8. Use descriptive variable and function names.
9. Design first then implement. 
10. Always ensure that we dont have unnecessary files in our codebase such as old code, unused files. If required for safekeeping keep them in a separate directory called old_code or archive. Make sure that we store any output content/data in the appropriate directory. They must not be lost or scattered around. 

# VERY IMPORTANT - NEVER USE FAKE DATA OR FALSE INFORMATION TO MAKE CODE WORK. Always work with real data even if the backend doesnt exist yet. 
# THERE IS NO NEED TO RUN THE APPLICATION OR TEST IT UNLESS ASKED TO. 


This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is an AI-powered content creation and distribution system focused on transforming community-sourced business insights into high-value content across multiple formats and channels. The repository uses systematic research, AI-generated content, and structured workflows to create authoritative business content.

## New Directory Structure (Workflow-Based)

### Research & Foundation
- **`01-research-raw/`** - Raw community research and problem identification from Reddit and business forums
- **`02-content-templates/`** - AI prompt templates for Gemini and other content generation tools
- **`10-user-stories/`** - Structured PRDs and user pain points for future content planning

### Content Production (Numbered by Creation Order)
- **`03-lead-magnets/`** - High-value free resources for lead generation and list building
- **`04-newsletters/`** - Weekly digest content and email marketing materials  
- **`05-handbooks/`** - Comprehensive 30-50 page guides for authority building
- **`06-research-reports/`** - Data-driven industry reports for thought leadership
- **`07-video-content/`** - All video formats (YouTube tutorials, social media shorts)
- **`08-audio-content/`** - Podcasts and audiobook adaptations
- **`09-infographics/`** - Visual content for social sharing and presentations

### Support Infrastructure
- **`scripts/`** - Automation scripts for content generation and API integration
- **`docs/`** - Strategy documentation, workflows, and implementation guides

## AI-First Content Strategy

### Core Workflow
1. **Community Research** (Manual/Semi-automated) → `01-research-raw/`
2. **Deep Analysis** (Gemini Pro) → Comprehensive research reports
3. **Content Generation** (AI + Templates) → Multiple content formats
4. **Quality Control** (Human oversight) → Publication-ready materials

### Primary AI Tools
- **Gemini Pro**: Deep research, market analysis, HTML generation
- **GPT-4/Claude**: Content creation, editing, and optimization
- **Specialized Tools**: Design, video, and platform-specific content

### Target Communities
- r/business_ideas, r/business, r/startups, r/Entrepreneur
- r/smallbusiness, r/marketing, r/SaaS
- Focus on problem identification, not content copying

## Key Strategies & Principles

### Legal & Ethical Framework
- **Problem-First Approach**: Focus on solving problems, not copying content
- **Proper Attribution**: Always link back to original sources
- **Community Respect**: Maintain positive relationships with target communities
- **Original Value Creation**: Add unique insights and solutions beyond source material

### Content Quality Standards
- All content must provide immediate actionable value
- Include original research and analysis from multiple sources
- Maintain consistent brand voice across all formats
- Fact-check AI-generated claims and statistics

### Workflow Efficiency
- Use numbered directories to maintain logical content flow
- Standardized naming conventions across all content types
- Template-driven content creation for consistency
- Automation where possible, human oversight where critical

## File Naming Conventions

### Research Files
```
YYYY-MM-DD_[subreddit]_[topic-keyword]_[post-type].md
Example: 2024-09-03_business-ideas_ai-automation_discussion.md
```

### Content Files
```
YYYY-MM-DD_[content-type]_[topic]_[priority].md
Example: 2024-09-03_lead-magnet_startup-funding_high.md
```

### User Stories
```
YYYY-MM-DD_[user-type]_[problem-category]_[priority].md
Example: 2024-09-03_startup-founder_funding-challenges_high.md
```

## Content Creation Process

### Phase 1: Research Collection (Weekly)
- Monitor target Reddit communities for business problems
- Document pain points using standardized templates
- Identify trends and recurring challenges
- Generate 10-15 documented problem areas per week

### Phase 2: AI Research Analysis (Bi-weekly)
- Use Gemini deep-research prompts on collected data
- Generate comprehensive 3000+ word analysis reports
- Validate findings with market data and competitor research
- Create content strategy recommendations

### Phase 3: Content Production (Ongoing)
- **Week 1-2**: Lead magnet creation using AI templates
- **Week 3**: Newsletter content and email sequences
- **Monthly**: Comprehensive handbook development
- **Ongoing**: Supporting content (videos, audio, infographics)

### Phase 4: Quality Control & Distribution
- Human review of all AI-generated content
- Fact-checking and source verification
- Brand voice consistency checks
- Multi-platform distribution preparation

## Alternative Research Methods

### Automated Discovery (Recommended)
- Reddit RSS feeds for daily monitoring
- Google Alerts for targeted keyword discovery  
- Official Reddit API (PRAW) for systematic sampling
- Pushshift API for historical analysis

### Manual Methods (Current)
- Daily community browsing and problem identification
- Manual copy-paste using structured templates
- Focus on high-engagement discussions
- Quality over quantity approach

## Success Metrics

### Content Performance
- Lead magnet download and conversion rates
- Newsletter engagement and subscriber growth
- Handbook distribution and authority building metrics
- Research report citations and industry recognition

### Research Effectiveness  
- Problem identification accuracy and relevance
- Trend prediction success rate
- Content-market fit indicators
- Community feedback and engagement

## Development Tasks

### Content Management
- Maintain proper directory organization and file naming
- Update AI prompt templates based on performance data
- Ensure content flows through systematic workflow
- Track content performance and optimization opportunities

### Automation Development
- Build scripts for research monitoring and analysis
- Develop API integration for content generation
- Create quality control and review workflows
- Implement distribution and publishing automation

### Strategy Evolution
- Analyze performance data to refine content strategy
- Expand to additional communities and content formats
- Optimize AI prompts based on output quality
- Scale successful processes while maintaining quality standards

This repository transforms community insights into systematic, high-value content creation using AI tools while maintaining legal compliance and audience value focus.