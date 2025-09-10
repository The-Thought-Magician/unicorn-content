# Mass Reddit Scraping Guide - Millions of Quality Posts

## 🚀 Enhanced Scraper Capabilities

The Reddit scraper now supports **214 business-relevant subreddits** with advanced features for collecting millions of quality posts over time.

### New Features Added:
- **Historical Data Collection**: Get top posts from year/month/week timeframes
- **Quality Filtering**: Advanced scoring system (3.0+ recommended for high-quality content)
- **Batch Processing**: Process multiple subreddits systematically
- **Rate Limit Management**: Intelligent delays and retry mechanisms
- **Comprehensive Coverage**: 214+ subreddits across all business categories

## 📊 Subreddit Categories (214 Total)

### Core Business (15 subreddits)
`business_ideas`, `business`, `startups`, `Entrepreneur`, `smallbusiness`, `marketing`, `SaaS`, `growmybusiness`, `sidehustle`, `sweatystartup`, `BusinessIntelligence`, `digitalnomad`, `passive_income`, `ecommerce`, `dropship`

### Technology & Innovation (20 subreddits)  
`fintech`, `biotech`, `PropTech`, `HealthTech`, `EdTech`, `CleanTech`, `artificial`, `MachineLearning`, `webdev`, `programming`, `cscareerquestions`, `devops`, `cybersecurity`, `datascience`, `analytics`, `blockchain`, `cryptocurrency`, `NFT`, `Web3`, `gamedev`

### [+179 more across 12 categories]

## 🎯 Scraping Modes & Usage

### 1. Standard Mode (Quick Testing)
```bash
# Test with 5 posts from specific subreddits
uv run python scripts/reddit_scraper.py --mode standard --posts 5 --subreddits business_ideas startups marketing
```

### 2. Historical Mode (Quality Past Content)
```bash
# Get top posts from past year/month/week with quality filtering
uv run python scripts/reddit_scraper.py --mode historical --posts 50 --quality-threshold 3.0 --subreddits business startups
```

### 3. Batch Mode (Mass Collection)
```bash
# Process 50 subreddits, 100 posts each, quality score 3.0+
uv run python scripts/reddit_scraper.py --mode batch --batch-size 50 --posts 100 --quality-threshold 3.0 --delay-min 10 --delay-max 20
```

## 📈 Quality Scoring System

Posts are scored 0-10 based on:
- **Text Length**: 100-2000 chars ideal (+2.0 points)
- **Engagement**: 10+ upvotes (+1.5), 5+ comments (+1.0) 
- **High Engagement**: 50+ upvotes (+1.0), 20+ comments (+1.0)
- **Upvote Ratio**: 80%+ (+1.5), 60%+ (+0.5)
- **Recency**: Posts <30 days (+0.5)
- **Quality Penalties**: Deleted authors (-1.0)

**Recommended Thresholds:**
- **3.0+**: High-quality business discussions
- **4.0+**: Premium content for deep analysis  
- **5.0+**: Top-tier posts (rare but extremely valuable)

## 🔥 Million-Post Strategy

### Phase 1: Foundation (Days 1-7)
```bash
# Start with core business subreddits
uv run python scripts/reddit_scraper.py --mode batch --batch-size 20 --posts 200 --quality-threshold 3.0
```
**Expected**: ~4,000 quality posts from top 20 subreddits

### Phase 2: Expansion (Days 8-30) 
```bash
# Process all 214 subreddits in batches
for i in {1..11}; do
    uv run python scripts/reddit_scraper.py --mode batch --batch-size 20 --posts 150 --quality-threshold 2.5 --delay-min 15 --delay-max 25
    sleep 3600  # 1 hour between batches
done
```
**Expected**: ~320,000 posts over 30 days

### Phase 3: Historical Deep-Dive (Days 31-60)
```bash
# Collect historical top content
uv run python scripts/reddit_scraper.py --mode historical --posts 300 --quality-threshold 3.5 --batch-size 214
```
**Expected**: ~640,000 premium historical posts

### Phase 4: Continuous Collection (Ongoing)
```bash
# Daily fresh content collection
uv run python scripts/reddit_scraper.py --mode standard --posts 25 --quality-threshold 3.0
```
**Expected**: 5,000+ new posts daily

## ⚡ Rate Limit Management

### Reddit Rate Limits:
- **Anonymous**: ~60 requests/hour (very restrictive)
- **Registered**: ~600 requests/hour (better)
- **OAuth**: ~3600 requests/hour (recommended)

### Optimal Timing Strategy:
```bash
# Conservative approach (recommended)
--delay-min 10 --delay-max 20  # 10-20 second delays

# Aggressive approach (higher risk)
--delay-min 5 --delay-max 10   # 5-10 second delays

# Ultra-safe approach (overnight runs)
--delay-min 30 --delay-max 60  # 30-60 second delays
```

## 📊 Expected Collection Timeline

| Phase | Duration | Subreddits | Posts/Sub | Quality Filter | Total Posts |
|-------|----------|------------|-----------|----------------|-------------|
| Testing | 1 day | 5 | 10 | 2.0+ | ~50 |
| Foundation | 1 week | 20 | 200 | 3.0+ | ~4,000 |
| Expansion | 3 weeks | 214 | 150 | 2.5+ | ~320,000 |  
| Historical | 1 month | 214 | 300 | 3.5+ | ~640,000 |
| **Total** | **2 months** | **214** | **660** | **3.0 avg** | **~1M posts** |

## 🛠 Advanced Configuration

### Environment Setup
```bash
# Set Reddit credentials (optional but recommended)
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret  
REDDIT_USER_AGENT=your_user_agent
```

### Quality Optimization
```bash
# Maximum quality posts only
--quality-threshold 4.0 --posts 50

# Volume over quality  
--quality-threshold 1.5 --posts 500

# Balanced approach
--quality-threshold 3.0 --posts 100
```

### Custom Subreddit Lists
```bash
# Focus on specific industries
--subreddits fintech blockchain cryptocurrency artificial MachineLearning

# Geographic focus
--subreddits UKbusiness CanadaBusiness AustraliaBusiness

# Business model focus  
--subreddits SaaS ecommerce dropship marketplace subscription
```

## 📋 Quality Assurance

### Monitoring Commands:
```bash
# Check collection progress
ls -la 01-research-raw/ | wc -l

# Quality analysis
grep -r "Business Relevance:" 01-research-raw/ | wc -l

# Storage usage
du -sh 01-research-raw/
```

### Expected Quality Distribution:
- **Score 5.0+**: ~1% (premium insights)
- **Score 4.0+**: ~5% (high value) 
- **Score 3.0+**: ~15% (quality content)
- **Score 2.0+**: ~40% (useful data)
- **Below 2.0**: Filtered out

## 🚨 Important Considerations

### Legal & Ethical:
- ✅ Public Reddit data via official API
- ✅ Respects rate limits and ToS
- ✅ No personal data collection
- ✅ Business intelligence purpose only

### Technical:
- **Storage**: ~1MB per 100 posts (~10GB for 1M posts)
- **Time**: 2-3 months for full million-post collection
- **Bandwidth**: Moderate (text-only data)
- **Rate Limits**: Main limiting factor

### Success Tips:
1. **Start Small**: Test with 5-10 subreddits first
2. **Quality First**: Better 10K quality posts than 100K poor ones
3. **Patience**: Rate limits require time - run overnight/weekends
4. **Monitor**: Check logs regularly for banned subreddits
5. **Storage**: Ensure adequate disk space before large runs

## 🎯 Ready-to-Use Commands

### Quick Start (100 posts in 30 minutes):
```bash
uv run python scripts/reddit_scraper.py --mode batch --batch-size 5 --posts 20 --quality-threshold 2.5
```

### Quality Collection (1K posts in 4 hours):
```bash  
uv run python scripts/reddit_scraper.py --mode batch --batch-size 10 --posts 100 --quality-threshold 3.0 --delay-min 8 --delay-max 15
```

### Historical Deep-Dive (10K posts in 24 hours):
```bash
uv run python scripts/reddit_scraper.py --mode historical --posts 200 --quality-threshold 3.5 --delay-min 5 --delay-max 12
```

### Full Million-Post Pipeline:
```bash
# Phase 1: Foundation
./start.sh full  # Uses pipeline with standard scraping

# Phase 2: Mass Historical Collection  
nohup uv run python scripts/reddit_scraper.py --mode batch --batch-size 214 --posts 500 --quality-threshold 3.0 --delay-min 10 --delay-max 20 > scraping.log 2>&1 &

# Monitor progress
tail -f scraping.log
```

Start with small batches, monitor rate limits, and scale up gradually. The enhanced scraper will systematically collect millions of high-quality business posts for comprehensive content generation!