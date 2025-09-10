# Scripts Directory - Enhanced Content Pipeline

## Purpose
Production-ready automation scripts for mass data collection, AI-powered analysis, and comprehensive content generation across all formats.

## 🚀 Main Pipeline Scripts

### Core Pipeline Orchestration
- **`pipeline_master.py`** - Master pipeline orchestrator (handles all phases)
- **`run_pipeline.py`** - Main entry point with argument parsing
- **`start.sh`** - Simple bash wrapper for quick execution

### Enhanced Data Collection  
- **`reddit_scraper.py`** - Mass Reddit scraping with quality filtering (214+ subreddits)
- **`business_analyzer.py`** - Business relevance scoring and analysis
- **`scraper_stats.py`** - Statistics tracking and reporting

### AI Analysis & Intelligence
- **`gemini_enhanced_analyzer.py`** - Multi-stage AI analysis pipeline
- **`comprehensive_report_generator.py`** - Comprehensive business intelligence reports
- **`data_processor.py`** - Data processing and user story generation

### Content Generation
- **`content_generator.py`** - Standard content generation (lead magnets, newsletters)
- **`enhanced_content_generator.py`** - All content types including video/audio/infographics
- **`content_templates.py`** - Template management and loading

### Utility Scripts
- **`setup.sh`** - Environment setup and dependency installation
- **`set_credentials.sh`** - API key configuration helper

## 📊 Current Capabilities

### Data Collection Scale
```bash
# Mass scraping with quality filtering
uv run python scripts/reddit_scraper.py --mode batch --batch-size 50 --posts 100 --quality-threshold 3.0

# Historical data collection (top posts from past year/month/week)
uv run python scripts/reddit_scraper.py --mode historical --posts 200 --quality-threshold 3.5

# Standard scraping mode
uv run python scripts/reddit_scraper.py --mode standard --posts 25
```

**Features**:
- **214+ Business Subreddits**: Comprehensive coverage across all industries
- **Quality Scoring**: Advanced filtering (0-10 scale, 3.0+ recommended)
- **Rate Limit Management**: Intelligent delays and ban prevention
- **Historical Access**: Top posts from year/month/week timeframes
- **Batch Processing**: Mass collection for million-post capability

### Content Generation
```bash
# Generate all content types
uv run python scripts/enhanced_content_generator.py --mode all

# Specific content types
uv run python scripts/enhanced_content_generator.py --mode video
uv run python scripts/enhanced_content_generator.py --mode audio
uv run python scripts/enhanced_content_generator.py --mode infographic

# Traditional content
uv run python scripts/content_generator.py
```

**Output Types**:
- **Lead Magnets**: High-value guides and frameworks
- **Newsletters**: Business intelligence digests
- **Handbooks**: Comprehensive business guides  
- **Research Reports**: Strategic analysis and insights
- **Video Scripts**: YouTube/social media with timing cues
- **Audio Scripts**: Podcasts/voice-overs with direction notes
- **Infographic Prompts**: Design specifications and layouts

### AI Analysis Pipeline
```bash
# Comprehensive analysis
uv run python scripts/gemini_enhanced_analyzer.py --research-dir 01-research-raw --output-dir .

# Generate business intelligence report
uv run python scripts/comprehensive_report_generator.py
```

**Analysis Stages**:
- Market trends and opportunity identification
- Competitive landscape and positioning analysis  
- Solution frameworks and implementation strategies
- Content strategy and distribution planning
- Business validation and testing methodologies

## 🎯 Production Workflow

### Phase 1: Mass Data Collection
```bash
# Start with small test batch
uv run python scripts/reddit_scraper.py --mode batch --batch-size 5 --posts 20 --quality-threshold 2.5

# Scale to full collection
uv run python scripts/reddit_scraper.py --mode batch --batch-size 214 --posts 500 --quality-threshold 3.0
```

### Phase 2: AI Analysis
```bash
# Generate comprehensive business intelligence
uv run python scripts/comprehensive_report_generator.py --research-dir 01-research-raw --output-dir 06-research-reports
```

### Phase 3: Content Generation
```bash
# Generate all content types
uv run python scripts/enhanced_content_generator.py --mode all --research-dir 01-research-raw
```

### Phase 4: Complete Pipeline
```bash
# Single command execution
./start.sh full     # Complete pipeline from scraping to content generation
./start.sh quick    # Use existing data for analysis and content generation
./start.sh analysis # Analysis and content generation only
```

## 📁 Generated Output Structure

```
unicorn-content/
├── 01-research-raw/              # Collected Reddit posts with metadata
├── 02-content-templates/          # Templates for all content types
├── 03-lead-magnets/              # Generated lead generation content
├── 04-newsletters/               # Weekly business intelligence digests
├── 05-handbooks/                # Comprehensive business guides
├── 06-research-reports/          # Strategic business intelligence
│   ├── comprehensive_analysis_*.md
│   └── analysis-stages/          # Individual analysis stage reports
├── 07-video-scripts/            # YouTube and social media scripts
├── 08-audio-scripts/            # Podcast and voice-over scripts
├── 09-infographics/             # Visual content design prompts
└── logs/                        # Execution logs and monitoring
```

## 🛠 Technical Implementation

### Quality Scoring System
Posts are scored 0-10 based on:
- **Text Quality**: Length, readability, depth (100-2000 chars ideal)
- **Engagement**: Upvotes (10+ gets 1.5 points, 50+ gets bonus)
- **Discussion**: Comments (5+ gets 1.0 point, 20+ gets bonus)  
- **Community Reception**: Upvote ratio (80%+ gets 1.5 points)
- **Recency**: Posts <30 days get 0.5 bonus points
- **Quality Penalties**: Deleted/removed content loses 1.0 point

**Recommended Thresholds**:
- **3.0+**: High-quality business discussions
- **4.0+**: Premium content for deep analysis
- **5.0+**: Top-tier posts (rare but extremely valuable)

### Rate Limit Management
- **Conservative**: 10-20 second delays (recommended)
- **Aggressive**: 5-10 second delays (higher risk)  
- **Safe**: 30-60 second delays (overnight runs)
- **Adaptive**: Automatic adjustment based on response patterns

### Template System
Templates are loaded from `02-content-templates/` with support for:
- `{RESEARCH_DATA}`: Injects research content
- `{TARGET_AUDIENCE}`: Audience specification
- `{PAIN_POINT}`: Problem being addressed
- `{BRAND_VOICE}`: Tone and style guidelines
- `{CONTENT_GOAL}`: Primary objective

## 🚀 Advanced Features

### Mass Collection Strategy
For million-post collection over 60 days:
1. **Foundation** (Days 1-7): Core 20 subreddits, ~4K quality posts
2. **Expansion** (Days 8-30): All 214 subreddits, ~320K posts  
3. **Historical** (Days 31-60): Premium historical content, ~640K posts
4. **Continuous**: Daily fresh content collection, 5K+ posts/day

### Automation & Monitoring
- **Real-time logging**: Comprehensive execution tracking
- **Error recovery**: Automatic retry with exponential backoff
- **Performance metrics**: Collection rates, quality scores, success rates
- **Ban prevention**: Rotating user agents, adaptive delays, pattern detection

### Content Quality Assurance
- **Template validation**: Ensure proper placeholder replacement
- **Output verification**: Check generated content completeness
- **Brand consistency**: Maintain voice and tone across all content
- **Format compliance**: Proper markdown structure and metadata

## 📈 Success Metrics

### Data Collection Performance
- **Collection Rate**: 1000+ quality posts per day target
- **Success Rate**: >95% successful requests
- **Quality Distribution**: 15% scoring 3.0+, 5% scoring 4.0+
- **Coverage**: All 214 business-relevant subreddits

### Content Generation Quality
- **Output Completeness**: All requested content types generated
- **Template Utilization**: Proper placeholder replacement
- **Content Length**: Meeting minimum quality thresholds
- **Format Compliance**: Proper structure and metadata

## 🔧 Troubleshooting

### Common Issues
- **Rate Limiting**: Increase delays, use conservative settings
- **Quality Threshold Too High**: Lower to 2.0-2.5 for testing
- **Missing Content**: Check template loading from 02-content-templates/
- **API Errors**: Verify GEMINI_API_KEY in .env file

### Monitoring Commands
```bash
# Check collection progress
ls -la 01-research-raw/ | wc -l

# Monitor quality distribution  
grep -r "Business Relevance:" 01-research-raw/ | wc -l

# Check storage usage
du -sh 01-research-raw/

# View recent logs
tail -f logs/pipeline_master_*.log
```

This enhanced script collection provides a complete production-ready system for transforming Reddit community insights into comprehensive, multi-format content across all major channels.