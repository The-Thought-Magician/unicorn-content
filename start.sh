#!/bin/bash
# Complete Content Pipeline Startup Script
# Quick access to the AI-powered business intelligence pipeline

echo "🚀 AI-POWERED CONTENT PIPELINE"
echo "================================"
echo "Available execution modes:"
echo ""
echo "1. QUICK (uses existing data):    ./start.sh quick"
echo "2. FULL (fresh scraping):         ./start.sh full" 
echo "3. AUTOMATED (continuous):        ./start.sh auto"
echo "4. ANALYSIS ONLY:                 ./start.sh analysis"
echo ""

MODE=${1:-quick}

case $MODE in
    "quick")
        echo "🏃 Running QUICK mode (existing data)..."
        uv run python run_pipeline.py --mode quick
        ;;
    "full")
        echo "🔄 Running FULL mode (fresh scraping)..."
        uv run python run_pipeline.py --mode full --fresh-start
        ;;
    "auto")
        echo "🤖 Running AUTOMATED mode (continuous scraping)..."
        uv run python run_pipeline.py --mode automated --automate-scraping --cycles 12
        ;;
    "analysis")
        echo "🧠 Running ANALYSIS ONLY mode..."
        uv run python run_pipeline.py --mode analysis --skip-scraping
        ;;
    *)
        echo "❌ Invalid mode: $MODE"
        echo "Use: quick, full, auto, or analysis"
        exit 1
        ;;
esac