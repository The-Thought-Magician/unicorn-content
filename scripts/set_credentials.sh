#!/bin/bash

# Quick Reddit API Credentials Setup
# Run this to easily set your Reddit API credentials

echo "🔐 Reddit API Credentials Setup"
echo "==============================="
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
fi

echo "1. Go to https://www.reddit.com/prefs/apps"
echo "2. Click 'Create App' or 'Create Another App'"
echo "3. Choose 'personal use script'"
echo "4. Fill in name and description"
echo "5. Copy the credentials below:"
echo ""

read -p "Enter your Reddit Client ID: " CLIENT_ID
read -p "Enter your Reddit Client Secret: " CLIENT_SECRET
read -p "Enter your username (for user agent): " USERNAME

# Update .env file
if grep -q "REDDIT_CLIENT_ID=" .env; then
    # Replace existing
    sed -i "s/REDDIT_CLIENT_ID=.*/REDDIT_CLIENT_ID=$CLIENT_ID/" .env
    sed -i "s/REDDIT_CLIENT_SECRET=.*/REDDIT_CLIENT_SECRET=$CLIENT_SECRET/" .env
    sed -i "s/REDDIT_USER_AGENT=.*/REDDIT_USER_AGENT=content_research_bot_v1.0_by_$USERNAME/" .env
else
    # Add new
    echo "REDDIT_CLIENT_ID=$CLIENT_ID" >> .env
    echo "REDDIT_CLIENT_SECRET=$CLIENT_SECRET" >> .env
    echo "REDDIT_USER_AGENT=content_research_bot_v1.0_by_$USERNAME" >> .env
fi

# Export for current session
export REDDIT_CLIENT_ID="$CLIENT_ID"
export REDDIT_CLIENT_SECRET="$CLIENT_SECRET"
export REDDIT_USER_AGENT="content_research_bot_v1.0_by_$USERNAME"

echo ""
echo "✅ Credentials saved to .env file!"
echo "✅ Exported for current session!"
echo ""
echo "🧪 Testing Reddit API connection..."

# Test the connection
if uv run python -c "
import praw, os
r = praw.Reddit(
    client_id=os.getenv('REDDIT_CLIENT_ID'),
    client_secret=os.getenv('REDDIT_CLIENT_SECRET'), 
    user_agent=os.getenv('REDDIT_USER_AGENT')
)
print('✅ Reddit API connection successful!')
" 2>/dev/null; then
    echo "🎉 Setup complete! You can now run the enhanced scraper."
    echo ""
    echo "Try: uv run python scripts/reddit_praw_scraper.py"
else
    echo "❌ Connection failed. Please check your credentials."
    echo "Make sure you copied the Client ID and Secret correctly."
fi