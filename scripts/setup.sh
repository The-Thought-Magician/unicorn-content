#!/bin/bash

# Reddit Scraping Setup Script
# Sets up the environment for automated Reddit data collection

echo "🚀 Setting up Reddit scraping environment..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv not found. Please install uv first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "   OR: pip install uv"
    exit 1
fi

echo "✅ uv found: $(uv --version)"

# Check Python version
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Python 3 found: $python_version"
else
    echo "❌ Python 3 not found. Please install Python 3.8 or higher"
    exit 1
fi

# Go to project root
cd "$(dirname "$0")/.." || exit 1

# Initialize virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Initializing Python virtual environment..."
    uv venv
else
    echo "✅ Virtual environment already exists"
fi

# Install/sync dependencies
echo "📦 Installing Python packages with uv..."
uv sync

# Check if Reddit credentials are set
if [ -z "$REDDIT_CLIENT_ID" ] || [ -z "$REDDIT_CLIENT_SECRET" ]; then
    echo ""
    echo "⚠️  Reddit API credentials not found"
    echo "To enable enhanced scraping with the Reddit API:"
    echo ""
    echo "1. Go to https://www.reddit.com/prefs/apps"
    echo "2. Create a new 'personal use script' application"
    echo "3. Set environment variables:"
    echo "   export REDDIT_CLIENT_ID=\"your_client_id\""
    echo "   export REDDIT_CLIENT_SECRET=\"your_client_secret\""
    echo ""
    echo "📝 Add these to your ~/.bashrc or ~/.zshrc for persistence"
    echo ""
    echo "🔄 RSS and web scraping will work without API credentials"
else
    echo "✅ Reddit API credentials found"
fi

# Create necessary directories
echo "📁 Creating directory structure..."
mkdir -p ../01-research-raw/logs
mkdir -p ../01-research-raw/high-priority
mkdir -p ../01-research-raw/medium-priority
mkdir -p ../01-research-raw/low-priority
mkdir -p ../10-user-stories

# Make scripts executable
echo "🔧 Setting script permissions..."
chmod +x scripts/*.py
chmod +x scripts/setup.sh

# Test basic functionality
echo "🧪 Testing basic functionality..."
uv run python -c "import requests, bs4, feedparser; print('✅ All basic dependencies working')" 2>/dev/null || echo "❌ Some dependencies missing"

# Test Reddit API if credentials available
if [ ! -z "$REDDIT_CLIENT_ID" ] && [ ! -z "$REDDIT_CLIENT_SECRET" ]; then
    uv run python -c "import praw; r = praw.Reddit(client_id='$REDDIT_CLIENT_ID', client_secret='$REDDIT_CLIENT_SECRET', user_agent='test'); print('✅ Reddit API connection successful')" 2>/dev/null || echo "❌ Reddit API test failed"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Available scripts (run with 'uv run python scripts/[script]'):"
echo "  scripts/reddit_rss_scraper.py        - RSS feed scraping (always works)"
echo "  scripts/reddit_praw_scraper.py       - Reddit API scraping (needs credentials)"
echo "  scripts/reddit_web_scraper.py        - Web scraping fallback"
echo "  scripts/data_processor.py            - Process and analyze collected data"
echo "  scripts/daily_reddit_automation.py   - Complete automation workflow"
echo ""
echo "🚀 Quick start:"
echo "  uv run python scripts/daily_reddit_automation.py --dry-run    # See what it will do"
echo "  uv run python scripts/daily_reddit_automation.py              # Run full automation"
echo ""
echo "📅 For daily automation, add to crontab:"
echo "  0 9 * * * cd $(pwd) && source .venv/bin/activate && python scripts/daily_reddit_automation.py"
echo ""
echo "💡 Remember to activate the virtual environment when running manually:"
echo "  source .venv/bin/activate"