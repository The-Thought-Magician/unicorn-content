# Unicorn Content: AI-Powered Content Creation System

A comprehensive AI-powered system for transforming Reddit community insights into high-value content across multiple formats and channels. Features mass data collection from 214+ business communities, advanced quality filtering, and automated generation of lead magnets, newsletters, video scripts, audio content, and infographics.

## Table of Contents
- [🚀 Quick Start](#-quick-start)
- [⚙️ Setup & Configuration](#️-setup--configuration)
- [📊 System Overview](#-system-overview)
- [Content Types](#content-types)
- [Production Workflow](#production-workflow)
- [Distribution Strategy](#distribution-strategy)
- [Implementation Roadmap](#implementation-roadmap)

## 🚀 Quick Start

Get started with automated Reddit content research in 5 minutes:

```bash
# 1. Install uv (modern Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clone and setup
git clone <your-repo>
cd unicorn-content
uv sync  # Install dependencies

# 3. Configure API keys
echo "GEMINI_API_KEY=your_api_key_here" >> .env

# 4. Run the complete pipeline
./start.sh quick    # Quick start with existing data
./start.sh full     # Full pipeline with fresh scraping
```

That's it! Check `01-research-raw/` for collected research files.

## ⚙️ Setup & Configuration

### Prerequisites
- **Python 3.8+** 
- **uv package manager** (automatically manages virtual environment)
- **Internet connection** for Reddit scraping

### Installation

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   # OR: pip install uv
   ```

2. **Run setup script**:
   ```bash
   ./scripts/setup.sh
   ```
   This will:
   - Create virtual environment (`.venv/`)
   - Install all dependencies via `uv sync`
   - Set up directory structure
   - Test basic functionality

### API Keys & Configuration

#### Reddit API (Recommended for enhanced data)
1. Go to [Reddit Apps](https://www.reddit.com/prefs/apps)
2. Create "personal use script" application
3. Copy Client ID and Client Secret
4. Add to `.env`:
   ```bash
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_client_secret
   ```

#### Gemini API (For deep research analysis)
1. Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Add to `.env`:
   ```bash
   GEMINI_API_KEY=your_gemini_key
   ```

#### OpenAI API (For content generation)
1. Get API key from [OpenAI Platform](https://platform.openai.com/api-keys)
2. Add to `.env`:
   ```bash
   OPENAI_API_KEY=your_openai_key
   ```

**Note**: All APIs are optional! The system works with zero-cost methods (RSS feeds + web scraping) by default.

### Environment Configuration

Copy and customize the environment file:
```bash
cp .env.example .env
```

Key settings:
- `POSTS_PER_SUBREDDIT`: How many posts to collect (default: 25)
- `PRIORITY_THRESHOLD`: Minimum score for saving posts (default: 10)
- `CLEANUP_DAYS`: Auto-delete files older than X days (default: 30)

## 📊 System Overview

![Unicorn Content Workflow](./workflow.png)

The diagram above shows the end-to-end flow from community data collection to finished content artifacts.


### Architecture
```
Reddit Communities → Automated Scraping → AI Analysis → Content Creation
     ↓                       ↓                ↓             ↓
Business Forums    RSS/API/Web Scraping   Gemini Pro    Lead Magnets
   r/startups      Priority Scoring       Research      Newsletters  
   r/business      User Story Gen         Reports       Handbooks
```

### Data Flow
1. **Collection**: RSS feeds + Reddit API + Web scraping fallback
2. **Processing**: Business relevance scoring, pain point extraction
3. **Analysis**: User story generation, content opportunity mapping
4. **Organization**: Priority-based file structure, automated reports

### Target Communities
- r/business_ideas, r/business, r/startups
- r/Entrepreneur, r/smallbusiness, r/marketing, r/SaaS
- Focus: Problem identification → Solution content creation

## Content Types

### 1. Reddit Page Content
**Purpose**: Community-driven content inspiration
- **Description**: Identify trending discussions and questions in relevant subreddits
- **Method**: Scrape, copy-paste, or summarize posts
- **Output**: Blog posts, tweets, carousels, or videos based on real community problems
- **Value**: Addresses actual user pain points and questions

### 2. Lead Magnets
**Purpose**: Lead generation and email list building
- **Description**: Create free, high-value resources in exchange for contact information
- **Examples**: 
  - "10-Step Guide to [Topic]"
  - "Free Template for [Niche]"
  - Checklists and toolkits
- **Goal**: Grow email list and nurture potential customers

### 3. Newsletters
**Purpose**: Regular audience engagement and nurturing
- **Frequency**: Weekly or biweekly digest
- **Content Mix**:
  - Reddit insights
  - Lead magnet highlights
  - Research summaries
  - Industry news and updates
- **Platform**: Substack, Mailchimp, or CRM integration

### 4. Handbooks
**Purpose**: Authority building and premium content
- **Description**: In-depth educational PDFs or guides (mini-courses)
- **Format**: Step-by-step processes, frameworks, or comprehensive toolkits
- **Use Case**: Position as industry authority and offer as premium content

### 5. Audio Content (Podcasts/Voice-over)
**Purpose**: Content accessibility and reach expansion
- **Description**: Professional audio scripts for podcasts, voice-overs, and radio ads
- **Formats**: Interview-style podcasts, solo commentary, explainer voice-overs, meditation/guided audio
- **Templates**: Business interview scripts, 30-minute episodes, product demos, audio ads
- **Output**: Ready-to-record scripts with timing cues and direction notes

### 6. Research Reports
**Purpose**: Thought leadership and credibility
- **Description**: Data-driven reports on industry trends and case studies
- **Value**: Establish credibility and thought leadership
- **Repurposing**: Transform into infographics, blogs, or PR pitches

### 7. Video Scripts
**Purpose**: Visual learning and social media engagement
- **Formats**: 10-minute YouTube explainers, 60-second TikTok/Instagram Reels, tutorial videos, live streams
- **Features**: Timestamp markers, visual cues, engagement hooks, call-to-action segments
- **Templates**: Educational series, step-by-step tutorials, Q&A sessions, product demonstrations
- **Output**: Production-ready scripts with editing notes and visual direction

### 8. Infographic Design Prompts
**Purpose**: Visual content creation and social media sharing
- **Types**: Statistical infographics, process flows, before/after comparisons, decision trees
- **Platforms**: LinkedIn carousels, Instagram posts, Pinterest graphics, website visuals  
- **Specifications**: Color schemes, typography, layout guidelines, Canva-ready instructions
- **Output**: Detailed design briefs with specifications for designers or tools

### 9. PRD (Product Requirements Document) Generation
**Purpose**: Personal knowledge repository and future content planning
- **Description**: Systematically collect and document user pain points, problems, and feature requests as structured user stories
- **Content Sources**:
  - Reddit discussions and comments
  - Social media feedback
  - Customer support tickets
  - Community forums and Q&A sites
- **Format**: Structured user stories following "As a [user type], I want [goal] so that [benefit]" format
- **Storage**: Personal database or knowledge management system (Notion, Airtable, or custom solution)
- **Benefits**:
  - Create a repository of validated problems for future product development
  - Generate content ideas based on real user needs
  - Build empathy maps and user personas
  - Identify recurring themes and market gaps
- **Use Cases**:
  - Content inspiration for blogs, videos, and tutorials
  - Product feature prioritization
  - Market research validation
  - Customer journey mapping

## Production Workflow

### Content Creation Phases
1. **Research Phase**
   - Reddit scraping and market study
   - Trend analysis and competitor research
   - Pain point collection for PRD database

2. **Content Creation Phase**
   - Lead magnets development
   - Newsletter drafting
   - Handbook creation
   - User story documentation

3. **Repurposing Phase**
   - Podcast recording
   - Video production
   - Infographic design
   - PRD insights into content ideas

4. **Distribution Phase**
   - Social media posting
   - Blog publishing
   - Email campaigns

### Weekly Routine
| Day | Primary Tasks |
|-----|---------------|
| **Monday** | Research & Reddit content scraping + PRD pain point collection |
| **Tuesday** | Draft newsletters & blog posts + Update user story database |
| **Wednesday** | Record podcast/video content |
| **Thursday** | Design visuals & post on social media |
| **Friday** | Publish & promote lead magnets + Analyze PRD themes |
| **Saturday** | Repurpose content into Shorts/Reels |
| **Sunday** | Review analytics & plan next week + PRD insights review |

## Distribution Strategy

### Platform-Specific Content Strategy

#### YouTube
- **Content**: Tutorials, explainer videos, long-form authority content
- **Goal**: Build subscriber base and establish expertise

#### Instagram / TikTok
- **Content**: Short-form Reels, trending hooks, behind-the-scenes
- **Goal**: Viral reach and engagement

#### LinkedIn
- **Content**: Professional updates, research highlights, industry insights
- **Goal**: B2B networking and professional credibility

#### Twitter (X)
- **Content**: Quick takes, threads, engagement with trending topics
- **Goal**: Real-time engagement and thought leadership

#### Medium / Substack / Personal Blog
- **Content**: Long-form blogs, thought leadership articles
- **Goal**: SEO and in-depth content showcase

#### Website
- **Content**: Hub for all content, SEO-focused pages, lead magnet downloads
- **Goal**: Central conversion point and brand authority

## Implementation Roadmap

### Phase 1: Foundation (Weeks 1-2)
- [ ] Set up content calendar and tools
- [ ] Identify target subreddits for research
- [ ] Create content templates and frameworks
- [ ] Set up PRD database/knowledge management system (Notion, Airtable, etc.)
- [ ] Create user story templates and pain point collection workflow

### Phase 2: Content Creation (Weeks 3-6)
- [ ] Develop first lead magnet
- [ ] Launch newsletter setup
- [ ] Begin regular Reddit research routine

### Phase 3: Expansion (Weeks 7-10)
- [ ] Create first handbook
- [ ] Launch podcast/video content
- [ ] Optimize distribution workflow

### Phase 4: Scale (Weeks 11-12)
- [ ] Automate routine processes
- [ ] Analyze performance metrics
- [ ] Refine and optimize strategy

---

## Success Metrics
- Email list growth rate
- Social media engagement rates
- Website traffic and conversion rates
- Content repurposing efficiency
- Revenue from premium content

**Strategy Summary**: Start with one content source (Reddit insights) → repurpose into multiple formats (PDFs, newsletters, podcasts, videos) → distribute across all channels for maximum reach and impact.

## 30-Day Execution Calendar

### Week 1: Setup & Foundation
- **Day 1-2**: Set up tools (Substack/Mailchimp, content calendar, Reddit monitoring)
- **Day 3-4**: Identify 10-15 target subreddits in your niche
- **Day 5-7**: Create content templates and first lead magnet outline

### Week 2: Content Research & Planning
- **Day 8-10**: Begin daily Reddit research routine (30 min/day)
- **Day 11-12**: Analyze trending topics and create content ideas list
- **Day 13-14**: Write first newsletter draft and plan blog post topics

### Week 3: Production Launch
- **Day 15-17**: Complete and publish first lead magnet
- **Day 18-19**: Launch newsletter with initial subscriber base
- **Day 20-21**: Create first batch of social media content

### Week 4: Scale & Optimize
- **Day 22-24**: Record first podcast episode or video content
- **Day 25-26**: Repurpose content across all platforms
- **Day 27-30**: Analyze metrics, gather feedback, and plan next month

## 🛠️ Technical Documentation

### Available Scripts

All scripts run with `uv run python scripts/[script_name].py`:

| Script | Purpose | Usage |
|--------|---------|-------|
| `reddit_rss_scraper.py` | RSS feed scraping (zero setup) | Always works, ~25 posts per subreddit |
| `reddit_praw_scraper.py` | Enhanced API scraping | Needs Reddit API keys, includes comments |
| `reddit_web_scraper.py` | Fallback web scraping | Anti-detection, business relevance scoring |
| `data_processor.py` | Analyze and organize data | Generates user stories and reports |
| `daily_reddit_automation.py` | Complete automation | Orchestrates entire workflow |

### Daily Automation

**Manual run**:
```bash
source .venv/bin/activate
python scripts/daily_reddit_automation.py
```

**Scheduled run** (crontab):
```bash
0 9 * * * cd /path/to/unicorn-content && source .venv/bin/activate && python scripts/daily_reddit_automation.py
```

### File Structure

After running automation:
```
unicorn-content/
├── 01-research-raw/           # Collected Reddit posts
│   ├── high-priority/         # Priority score > 20
│   ├── medium-priority/       # Priority score 10-20  
│   └── low-priority/          # Priority score < 10
├── 02-content-templates/      # AI prompt templates
├── 03-lead-magnets/          # Generated lead magnets
├── 04-newsletters/           # Newsletter content
├── 05-handbooks/            # Comprehensive guides
├── 10-user-stories/         # Generated PRDs
└── scripts/                 # Automation scripts
```

### Output Files

**Research Files** (01-research-raw/):
- Format: `YYYY-MM-DD_subreddit_topic_type.md`
- Contains: Post content, engagement metrics, analysis templates
- Organized by priority level automatically

**User Stories** (10-user-stories/):
- Format: `YYYY-MM-DD_user-type_problem-category_priority.md`
- Contains: Structured PRDs with content opportunities
- Generated from high-priority posts automatically

**Reports**:
- `data_analysis_report_*.md`: Comprehensive insights and trends
- `daily_summary_*.md`: Daily automation results
- `scraping_report_*.md`: Collection session details

## 🔄 Workflow Integration

### Phase 1: Automated Research (Daily)
```bash
# Run automation (5-10 minutes)
uv run python scripts/daily_reddit_automation.py

# Check results
ls -la 01-research-raw/high-priority/  # Focus here first
ls -la 10-user-stories/               # Generated PRDs
```

### Phase 2: Content Creation (Weekly)
```bash
# Use generated templates and user stories
# Focus on files in high-priority/ folder
# Use pain points for lead magnet creation
# Reference user stories for newsletter topics
```

### Phase 3: AI Analysis (Bi-weekly)
```bash
# Feed analysis reports into Gemini Pro
# Use research-deep-dive.md templates
# Generate comprehensive market insights
```

## 📈 Success Metrics

### Automation Performance
- **Posts collected per day**: Target 50-100 across all subreddits
- **High-priority posts**: Target 10-20 per day (priority score > 20)
- **User stories generated**: Target 5-10 per day from high-priority posts
- **Content opportunities identified**: Track recurring themes and pain points

### Content Creation
- **Lead magnet ideas**: Generated from user stories and pain points
- **Newsletter topics**: Weekly themes from trending discussions  
- **Authority content**: Monthly handbooks from analysis reports
- **Problem-solution fit**: Measure content engagement against source pain points

## 🚨 Troubleshooting

### Common Issues

**"uv not found"**:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc  # or restart terminal
```

**"No posts collected"**:
- Check subreddit activity (try different times of day)
- Verify internet connection
- Lower `PRIORITY_THRESHOLD` in .env

**"API errors"**:
- Verify Reddit API credentials in .env
- Check rate limiting (script handles this automatically)
- RSS feeds work without API keys

**"Import errors"**:
```bash
uv sync  # Reinstall dependencies
```

## 📚 Advanced Usage

### Custom Subreddits
Edit `TARGET_SUBREDDITS` in script files to monitor different communities.

### Enhanced Processing
Install optional dependencies for advanced features:
```bash
uv sync --extra enhanced
```

### Custom Analysis
Modify `data_processor.py` to customize:
- Business function categorization
- Pain point detection patterns
- Priority scoring algorithms
- Content opportunity mapping

### Template Loading (Prompts)
- Prompt templates are sourced directly from `02-content-templates/`.
- The loader supports these placeholders in templates:
   - `{RESEARCH_DATA}` or `{data}`: injects research/context text
   - `{TITLE}` or `{title}`: injects a derived title where needed
   - Extra styles supported: `{{key}}`, `<<KEY>>`, `[[KEY]]`, `%KEY%`, `$KEY$`
- If a template omits a required placeholder, the loader appends a short "Context" section so no input is lost.

Run the complete pipeline:
- Quick: `python run_pipeline.py --mode quick`
- Full: `python run_pipeline.py --mode full`

---

*This system transforms community insights into systematic, high-value content creation using modern Python tooling and AI-powered analysis.*
