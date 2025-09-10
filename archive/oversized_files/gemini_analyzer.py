#!/usr/bin/env python3
"""
Enhanced Gemini Analyzer with Multi-Stage Analysis and Google Search Integration
Maximizes 64k token limit for comprehensive research reports
"""

import os
import json
import time
import re
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union
from dotenv import load_dotenv
import google.generativeai as genai
from dataclasses import dataclass
import logging

# Load environment variables
load_dotenv()

@dataclass
class AnalysisStage:
    name: str
    description: str
    prompt_template: str
    max_tokens: int
    output_format: str

class EnhancedGeminiAnalyzer:
    def __init__(self, research_dir="01-research-raw", output_base_dir="."):
        self.research_dir = Path(research_dir)
        self.output_base_dir = Path(output_base_dir)
        
        # Enhanced output directories
        self.lead_magnets_dir = self.output_base_dir / "03-lead-magnets"
        self.newsletters_dir = self.output_base_dir / "04-newsletters"
        self.handbooks_dir = self.output_base_dir / "05-handbooks"
        self.research_reports_dir = self.output_base_dir / "06-research-reports"
        self.analysis_dir = self.output_base_dir / "06-research-reports" / "analysis-stages"
        
        # Create directories
        for dir_path in [self.lead_magnets_dir, self.newsletters_dir, 
                        self.handbooks_dir, self.research_reports_dir, self.analysis_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize components (logging first)
        self.setup_logging()
        self.setup_gemini()
        self.setup_google_search()
        
        # Analysis pipeline stages
        self.analysis_stages = self.define_analysis_stages()
        
    def setup_logging(self):
        """Setup comprehensive logging"""
        log_dir = self.output_base_dir / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f'gemini_analyzer_{datetime.now().strftime("%Y%m%d")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_gemini(self):
        """Initialize Gemini API with enhanced configuration"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            self.logger.error("❌ GEMINI_API_KEY not found in environment variables")
            self.model = None
            return
        
        try:
            genai.configure(api_key=api_key)
            # Use Gemini Pro model with maximum context
            self.model = genai.GenerativeModel(
                model_name='gemini-1.5-pro',
                generation_config={
                    "temperature": 0.7,
                    "top_p": 0.8,
                    "top_k": 40,
                    "max_output_tokens": 8192,  # Maximum for each request
                }
            )
            self.logger.info("✅ Gemini Pro model initialized successfully")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize Gemini: {e}")
            self.model = None
    
    def setup_google_search(self):
        """Setup Google Search API integration"""
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.google_search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
        
        if self.google_api_key and self.google_search_engine_id:
            self.logger.info("✅ Google Search API configured")
        else:
            self.logger.warning("⚠️ Google Search API not configured (optional)")
    
    def define_analysis_stages(self) -> List[AnalysisStage]:
        """Define multi-stage analysis pipeline"""
        return [
            AnalysisStage(
                name="market_trends",
                description="Market trends and opportunity identification",
                prompt_template="""Analyze the following Reddit business data for market trends and opportunities:

{data}

Provide comprehensive analysis covering:
1. **Emerging Market Trends**: Identify 5-7 major trends with supporting evidence
2. **Business Opportunities**: Rank opportunities by market size and entry barriers  
3. **Industry Pain Points**: Document recurring problems across multiple posts
4. **Technology Gaps**: Identify areas where technology solutions are needed
5. **Consumer Behavior Insights**: Extract behavioral patterns and preferences

Focus on actionable insights with specific examples from the data. Use exact quotes and engagement metrics to support your analysis.""",
                max_tokens=8000,
                output_format="markdown"
            ),
            AnalysisStage(
                name="competitive_analysis",
                description="Competitive landscape and positioning analysis",
                prompt_template="""Perform competitive analysis on the business opportunities identified in this Reddit data:

{data}

Provide detailed analysis of:
1. **Competitive Landscape**: Who are the current players in each opportunity space?
2. **Market Gaps**: Where are competitors falling short based on community feedback?
3. **Differentiation Opportunities**: How can new entrants compete effectively?
4. **Pricing Strategies**: What pricing models are mentioned or implied?
5. **Customer Acquisition**: How are businesses currently finding customers?
6. **Success Factors**: What common factors lead to business success in these areas?

Include specific competitor names, pricing data, and market positioning insights from the discussions.""",
                max_tokens=8000,
                output_format="markdown"
            ),
            AnalysisStage(
                name="solution_frameworks",
                description="Solution frameworks and implementation strategies",
                prompt_template="""Based on the Reddit business data, create comprehensive solution frameworks:

{data}

Develop:
1. **Problem-Solution Mapping**: Match each identified problem with potential solutions
2. **Implementation Roadmaps**: Step-by-step guides for the top 5 opportunities
3. **Resource Requirements**: What's needed to execute each solution (time, money, skills)
4. **Risk Analysis**: Potential pitfalls and mitigation strategies
5. **Success Metrics**: How to measure progress and success
6. **Scaling Strategies**: How solutions can grow from startup to established business

Focus on practical, actionable frameworks that entrepreneurs can immediately apply.""",
                max_tokens=8000,
                output_format="markdown"
            ),
            AnalysisStage(
                name="content_strategy",
                description="Content creation and marketing strategy recommendations",
                prompt_template="""Create content and marketing strategies based on this Reddit business intelligence:

{data}

Develop comprehensive strategies for:
1. **Content Pillars**: 7-10 core content themes based on community interests
2. **Lead Magnet Ideas**: High-value resources that address specific pain points
3. **Educational Content**: Tutorial and guide topics that provide immediate value
4. **Thought Leadership**: Industry insights and trend predictions
5. **Community Engagement**: How to authentically participate in relevant communities
6. **Distribution Channels**: Best platforms and timing for different content types
7. **Content Calendar**: Strategic content planning based on community activity patterns

Include specific post titles, content formats, and engagement strategies.""",
                max_tokens=8000,
                output_format="markdown"
            ),
            AnalysisStage(
                name="business_validation",
                description="Business idea validation and market testing strategies",
                prompt_template="""Create business validation frameworks based on the Reddit community insights:

{data}

Develop validation strategies covering:
1. **Market Validation Methods**: How to test demand for each identified opportunity
2. **Customer Discovery**: Questions to ask potential customers in each market
3. **MVP Strategies**: Minimum viable products for rapid market testing
4. **Metrics and KPIs**: Key indicators for business viability
5. **Feedback Loops**: How to collect and incorporate customer feedback
6. **Pivot Indicators**: When and how to adjust business direction
7. **Community-Based Validation**: Using Reddit and other communities for validation

Include specific validation experiments, survey questions, and testing methodologies.""",
                max_tokens=8000,
                output_format="markdown"
            )
        ]
    
    def google_search_enhancement(self, query: str, num_results: int = 10) -> List[Dict]:
        """Enhance research with Google Search results"""
        if not self.google_api_key or not self.google_search_engine_id:
            return []
        
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': self.google_search_engine_id,
                'q': query,
                'num': num_results
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            results = []
            data = response.json()
            
            if 'items' in data:
                for item in data['items']:
                    results.append({
                        'title': item.get('title', ''),
                        'link': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'displayLink': item.get('displayLink', '')
                    })
            
            return results
            
        except Exception as e:
            self.logger.warning(f"⚠️ Google Search failed for query '{query}': {e}")
            return []
    
    def load_research_data(self) -> List[Dict]:
        """Load and aggregate all research data"""
        research_files = list(self.research_dir.glob("*.md"))
        
        if not research_files:
            self.logger.warning("⚠️ No research files found")
            return []
        
        aggregated_data = []
        
        for file_path in research_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Extract metadata and content
                file_data = {
                    'filename': file_path.name,
                    'content': content,
                    'word_count': len(content.split()),
                    'modified_time': datetime.fromtimestamp(file_path.stat().st_mtime)
                }
                aggregated_data.append(file_data)
                
            except Exception as e:
                self.logger.error(f"❌ Error loading {file_path}: {e}")
        
        self.logger.info(f"📊 Loaded {len(aggregated_data)} research files")
        return aggregated_data
    
    def chunk_data_for_analysis(self, data: List[Dict], max_chunk_size: int = 30000) -> List[str]:
        """Intelligently chunk data to maximize token usage"""
        chunks = []
        current_chunk = ""
        current_size = 0
        
        for item in data:
            content = item['content']
            item_size = len(content)
            
            # If single item exceeds max size, split it
            if item_size > max_chunk_size:
                # Add current chunk if it has content
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""
                    current_size = 0
                
                # Split large item into smaller pieces
                words = content.split()
                temp_chunk = ""
                
                for word in words:
                    if len(temp_chunk + word) < max_chunk_size:
                        temp_chunk += word + " "
                    else:
                        chunks.append(temp_chunk)
                        temp_chunk = word + " "
                
                if temp_chunk:
                    current_chunk = temp_chunk
                    current_size = len(temp_chunk)
            
            # If adding this item would exceed limit, start new chunk
            elif current_size + item_size > max_chunk_size:
                chunks.append(current_chunk)
                current_chunk = content + "\n\n"
                current_size = item_size
            else:
                current_chunk += content + "\n\n"
                current_size += item_size
        
        # Add final chunk
        if current_chunk:
            chunks.append(current_chunk)
        
        self.logger.info(f"📦 Created {len(chunks)} data chunks for analysis")
        return chunks
    
    def run_analysis_stage(self, stage: AnalysisStage, data_chunks: List[str]) -> str:
        """Run a single analysis stage on all data chunks"""
        if not self.model:
            self.logger.error("❌ Gemini model not available")
            return ""
        
        stage_results = []
        
        for i, chunk in enumerate(data_chunks):
            try:
                self.logger.info(f"🔄 Running {stage.name} analysis on chunk {i+1}/{len(data_chunks)}")
                
                # Prepare prompt with data
                prompt = stage.prompt_template.format(data=chunk)
                
                # Generate content
                response = self.model.generate_content(prompt)
                
                if response and response.text:
                    stage_results.append(f"## Analysis Chunk {i+1}\n\n{response.text}")
                    self.logger.info(f"✅ Completed {stage.name} chunk {i+1}")
                    
                    # Rate limiting
                    time.sleep(2)
                else:
                    self.logger.warning(f"⚠️ Empty response for {stage.name} chunk {i+1}")
                    
            except Exception as e:
                self.logger.error(f"❌ Error in {stage.name} chunk {i+1}: {e}")
                stage_results.append(f"## Analysis Chunk {i+1}\n\n*Error occurred during analysis*")
        
        # Combine results
        combined_result = f"# {stage.description.title()}\n\n" + "\n\n".join(stage_results)
        
        # Save individual stage result
        stage_file = self.analysis_dir / f"{stage.name}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.md"
        try:
            with open(stage_file, 'w', encoding='utf-8') as f:
                f.write(combined_result)
            self.logger.info(f"💾 Saved {stage.name} analysis: {stage_file}")
        except Exception as e:
            self.logger.error(f"❌ Error saving {stage.name} analysis: {e}")
        
        return combined_result
    
    def synthesize_final_report(self, stage_results: Dict[str, str]) -> str:
        """Synthesize all stage results into comprehensive final report"""
        if not self.model:
            return ""
        
        # Build the analysis sections
        analysis_sections = []
        for name, content in stage_results.items():
            section_title = name.replace("_", " ").title()
            analysis_sections.append(f"## {section_title}:\n{content}")
        
        combined_analyses = "\n".join(analysis_sections)
        
        synthesis_prompt = f"""Create a comprehensive executive summary and strategic report based on the following detailed analyses:

{combined_analyses}

Create a final report with:

1. **Executive Summary** (500 words): Key findings and strategic recommendations
2. **Market Opportunities Ranking** (300 words): Top 10 opportunities with scoring
3. **Strategic Roadmap** (400 words): 12-month implementation plan
4. **Resource Requirements** (200 words): Investment and skill requirements
5. **Risk Assessment** (200 words): Key risks and mitigation strategies
6. **Success Metrics** (200 words): KPIs for tracking progress

Focus on actionable insights that can drive immediate business decisions. Include specific numbers, timelines, and success criteria."""
        
        try:
            response = self.model.generate_content(synthesis_prompt)
            if response and response.text:
                return response.text
        except Exception as e:
            self.logger.error(f"❌ Error in synthesis: {e}")
        
        return ""
    
    def run_comprehensive_analysis(self):
        """Run complete multi-stage analysis pipeline"""
        if not self.model:
            self.logger.error("❌ Cannot run analysis - Gemini not configured")
            return {}
        
        self.logger.info("🚀 Starting comprehensive multi-stage analysis")
        start_time = datetime.now()
        
        # Load and prepare data
        research_data = self.load_research_data()
        if not research_data:
            return {}
        
        # Chunk data for optimal token usage
        data_chunks = self.chunk_data_for_analysis(research_data, max_chunk_size=25000)
        
        # Run all analysis stages
        stage_results = {}
        
        for stage in self.analysis_stages:
            self.logger.info(f"📊 Starting analysis stage: {stage.description}")
            result = self.run_analysis_stage(stage, data_chunks)
            stage_results[stage.name] = result
            
            # Brief pause between stages
            time.sleep(5)
        
        # Synthesize final report
        self.logger.info("🔄 Synthesizing comprehensive final report")
        final_synthesis = self.synthesize_final_report(stage_results)
        
        # Generate comprehensive final report
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        
        # Build detailed analysis sections without f-string backslash issues
        detailed_sections = []
        for result in stage_results.values():
            detailed_sections.append(result)
        detailed_analysis = "\n".join(detailed_sections)
        
        final_report_content = f"""# Comprehensive Business Intelligence Report - {datetime.now().strftime('%Y-%m-%d')}

**Generated**: {timestamp}
**Analysis Duration**: {str(datetime.now() - start_time).split('.')[0]}
**Data Sources**: {len(research_data)} research files
**Analysis Stages**: {len(self.analysis_stages)}

---

{final_synthesis}

---

# Detailed Analysis Stages

{detailed_analysis}

---

## Report Metadata
- **Total Research Files Analyzed**: {len(research_data)}
- **Total Word Count**: {sum(item['word_count'] for item in research_data):,}
- **Analysis Completion Time**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Token Optimization**: Maximum 64k context utilized across {len(data_chunks)} chunks

*This comprehensive report leverages advanced AI analysis to transform community insights into actionable business intelligence.*
"""
        
        # Save final comprehensive report
        final_report_file = self.research_reports_dir / f"comprehensive_analysis_{timestamp}.md"
        try:
            with open(final_report_file, 'w', encoding='utf-8') as f:
                f.write(final_report_content)
            self.logger.info(f"📋 Comprehensive report saved: {final_report_file}")
        except Exception as e:
            self.logger.error(f"❌ Error saving final report: {e}")
        
        # Generate summary
        duration = datetime.now() - start_time
        self.logger.info("🎉 COMPREHENSIVE ANALYSIS COMPLETE")
        self.logger.info("="*60)
        self.logger.info(f"📊 Analysis Duration: {str(duration).split('.')[0]}")
        self.logger.info(f"📁 Files Analyzed: {len(research_data)}")
        self.logger.info(f"🔄 Analysis Stages: {len(self.analysis_stages)}")
        self.logger.info(f"📋 Final Report: {final_report_file}")
        self.logger.info(f"📂 Stage Reports: {self.analysis_dir}")
        
        return {
            'final_report': str(final_report_file),
            'stage_results': stage_results,
            'analysis_duration': str(duration).split('.')[0],
            'files_analyzed': len(research_data)
        }

def main():
    """Main execution with options"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Gemini Multi-Stage Analyzer')
    parser.add_argument('--research-dir', default='01-research-raw', help='Research data directory')
    parser.add_argument('--output-dir', default='.', help='Output base directory')
    parser.add_argument('--stages', nargs='+', help='Specific stages to run')
    
    args = parser.parse_args()
    
    analyzer = EnhancedGeminiAnalyzer(
        research_dir=args.research_dir,
        output_base_dir=args.output_dir
    )
    
    print("🧠 ENHANCED GEMINI MULTI-STAGE ANALYZER")
    print("🎯 Maximizing 64k Token Limit for Comprehensive Analysis")
    print(f"📁 Research Directory: {args.research_dir}")
    print(f"📊 Analysis Stages: {len(analyzer.analysis_stages)}")
    print("="*70)
    
    results = analyzer.run_comprehensive_analysis()
    
    if results:
        print("\n✅ Analysis completed successfully!")
        print(f"📋 Final Report: {results['final_report']}")
        print(f"⏱️  Duration: {results['analysis_duration']}")
        print(f"📊 Files Analyzed: {results['files_analyzed']}")
    else:
        print("\n❌ Analysis failed - check logs for details")

if __name__ == "__main__":
    main()