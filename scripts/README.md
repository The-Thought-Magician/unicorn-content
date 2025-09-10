# Scripts Directory

## Organization

Scripts are organized into functional groups:

### data_processing/
- `research_categorizer.py` - Organizes research files into business categories
- `business_analyzer.py` - Business relevance analysis for posts
- `data_processor.py` - Data processing utilities

### research_analysis/
- `case_study_generator.py` - Generates case studies from categorized research
- `academic_research_validator.py` - Validates research with academic papers
- `academic_paper_search.py` - Academic paper search functionality
- `academic_report_generator.py` - Academic validation report generation

### content_generation/
- `content_creator.py` - Creates marketing content from case studies
- `content_generator.py` - Standard content generation
- `content_templates.py` - Template management

## Core Scripts
- `pipeline_master.py` - Main pipeline orchestrator
- `scraper_stats.py` - Statistics tracking and reporting
- `requirements.txt` - Python dependencies
- `setup.sh` - Environment setup
- `set_credentials.sh` - API key configuration

## Usage

```bash
# Categorize research data
uv run python scripts/data_processing/research_categorizer.py

# Generate case studies
uv run python scripts/research_analysis/case_study_generator.py

# Create marketing content
uv run python scripts/content_generation/content_creator.py
```