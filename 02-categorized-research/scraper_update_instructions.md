# Scraper Update Instructions

To organize future scraped data by subreddit, modify the reddit_scraper.py to:

1. Create subreddit-specific folders in 01-research-raw/
2. Save files in pattern: 01-research-raw/{subreddit}/YYYY-MM-DD_title_category_enhanced.md

## Implementation Example:
```python
# In reddit_scraper.py, modify save_enhanced_post method:
subreddit_dir = Path("01-research-raw") / post['subreddit']
subreddit_dir.mkdir(exist_ok=True)
filename = subreddit_dir / f"{post['date']}_{post['title']}_enhanced.md"
```

This will automatically organize new scraping by subreddit folders.
