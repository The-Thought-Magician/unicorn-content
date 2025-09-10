#!/usr/bin/env python3
"""
Comprehensive Report Generator
Synthesizes research data into comprehensive business intelligence reports
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import logging
import google.generativeai as genai


class ComprehensiveReportGenerator:
    def __init__(self, research_dir="01-research-raw", output_dir="06-research-reports"):
        self.research_dir = Path(research_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.setup_gemini()
        
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def setup_gemini(self):
        """Initialize Gemini Pro model"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            self.logger.error("❌ GEMINI_API_KEY not found")
            self.model = None
            return
            
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name='gemini-1.5-pro',
            generation_config={
                "temperature": 0.7,
                "top_p": 0.8,
                "max_output_tokens": 4000,
            }
        )
        self.logger.info("✅ Gemini 1.5 Pro model initialized")
        
    def load_research_files(self) -> List[str]:
        """Load all research files"""
        if not self.research_dir.exists():
            self.logger.error(f"❌ Research directory not found: {self.research_dir}")
            return []
            
        files = list(self.research_dir.glob("*.md"))
        files = [f for f in files if not f.name.startswith('enhanced_scraping_report')]
        
        research_data = []
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    research_data.append(content)
            except Exception as e:
                self.logger.warning(f"⚠️ Could not read {file}: {e}")
                
        self.logger.info(f"📊 Loaded {len(research_data)} research files")
        return research_data
        
    def chunk_research_data(self, data: List[str], max_chunk_size: int = 20000) -> List[str]:
        """Split research data into manageable chunks"""
        chunks = []
        current_chunk = ""
        
        for content in data:
            if len(current_chunk) + len(content) > max_chunk_size:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = content
                else:
                    chunks.append(content[:max_chunk_size])
            else:
                current_chunk += "\n\n" + content
                
        if current_chunk:
            chunks.append(current_chunk)
            
        self.logger.info(f"📦 Created {len(chunks)} data chunks")
        return chunks
        
    def analyze_chunk(self, chunk: str, focus: str) -> str:
        """Analyze a single chunk of data"""
        if not self.model:
            return ""
            
        prompt = f"""Analyze this business research data focusing on {focus}:

{chunk}

Provide detailed analysis covering:
- Key trends and patterns
- Business opportunities identified
- Pain points and challenges
- Market insights and implications
- Actionable recommendations

Focus specifically on {focus} aspects. Be comprehensive but concise."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"❌ Error analyzing chunk: {e}")
            return ""
            
    def generate_market_analysis(self, chunks: List[str]) -> str:
        """Generate comprehensive market analysis"""
        self.logger.info("🔄 Generating market trend analysis...")
        
        analyses = []
        for i, chunk in enumerate(chunks, 1):
            self.logger.info(f"   Processing chunk {i}/{len(chunks)}")
            result = self.analyze_chunk(chunk, "market trends and opportunities")
            if result:
                analyses.append(result)
                
        combined = "\n\n".join(analyses)
        return self.synthesize_analysis(combined, "Market Trends Analysis")
        
    def generate_competitive_analysis(self, chunks: List[str]) -> str:
        """Generate competitive landscape analysis"""
        self.logger.info("🔄 Generating competitive analysis...")
        
        analyses = []
        for i, chunk in enumerate(chunks, 1):
            result = self.analyze_chunk(chunk, "competitive landscape and positioning")
            if result:
                analyses.append(result)
                
        combined = "\n\n".join(analyses)
        return self.synthesize_analysis(combined, "Competitive Analysis")
        
    def generate_solution_frameworks(self, chunks: List[str]) -> str:
        """Generate solution frameworks"""
        self.logger.info("🔄 Generating solution frameworks...")
        
        analyses = []
        for i, chunk in enumerate(chunks, 1):
            result = self.analyze_chunk(chunk, "solution frameworks and implementation strategies")
            if result:
                analyses.append(result)
                
        combined = "\n\n".join(analyses)
        return self.synthesize_analysis(combined, "Solution Frameworks")
        
    def synthesize_analysis(self, content: str, title: str) -> str:
        """Synthesize multiple analysis results"""
        if not self.model or not content:
            return ""
            
        prompt = f"""Synthesize this analysis into a coherent {title} section:

{content}

Create a comprehensive summary that:
- Identifies key themes and patterns
- Ranks opportunities by importance
- Provides actionable insights
- Includes specific recommendations
- Maintains business intelligence focus

Make it professional and strategic."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"❌ Error synthesizing {title}: {e}")
            return ""
            
    def create_comprehensive_report(self, market_analysis: str, competitive_analysis: str, solution_frameworks: str) -> str:
        """Create final comprehensive report"""
        if not self.model:
            return ""
            
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        prompt = f"""Create a comprehensive business intelligence report based on this analysis:

MARKET ANALYSIS:
{market_analysis}

COMPETITIVE ANALYSIS:
{competitive_analysis}

SOLUTION FRAMEWORKS:
{solution_frameworks}

Structure the report as:

# Comprehensive Business Intelligence Report - {datetime.now().strftime('%Y-%m-%d')}

**Generated**: {datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}
**Analysis Duration**: [calculated]
**Data Sources**: [number] research files
**Analysis Stages**: 3

---

## Executive Summary
[500-word strategic overview with key findings and recommendations]

## Market Opportunities Ranking
[Table with top 10 opportunities, scored by market size, entry barriers, and potential impact]

## Strategic Roadmap (12-Month Implementation Plan)
[Quarterly breakdown of recommended actions]

## Key Findings
[Bullet points of critical insights]

## Detailed Analysis
[In-depth sections covering all aspects]

## Risk Assessment
[Potential challenges and mitigation strategies]

## Next Steps
[Immediate actions and long-term strategy]

---

Make it professional, actionable, and comprehensive like a consulting report."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"❌ Error creating comprehensive report: {e}")
            return ""
            
    def generate_report(self) -> bool:
        """Generate complete comprehensive report"""
        start_time = datetime.now()
        self.logger.info("🚀 Starting comprehensive report generation")
        
        # Load research data
        research_data = self.load_research_files()
        if not research_data:
            return False
            
        # Chunk data for processing
        chunks = self.chunk_research_data(research_data)
        
        # Generate analysis sections
        market_analysis = self.generate_market_analysis(chunks)
        competitive_analysis = self.generate_competitive_analysis(chunks)
        solution_frameworks = self.generate_solution_frameworks(chunks)
        
        # Create comprehensive report
        self.logger.info("🔄 Creating comprehensive report...")
        final_report = self.create_comprehensive_report(market_analysis, competitive_analysis, solution_frameworks)
        
        if not final_report:
            self.logger.error("❌ Failed to generate comprehensive report")
            return False
            
        # Save report
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        duration = datetime.now() - start_time
        
        # Add metadata to report
        metadata = f"""**Analysis Duration**: {str(duration).split('.')[0]}
**Data Sources**: {len(research_data)} research files
**Analysis Stages**: 3"""

        final_report = final_report.replace("[calculated]", str(duration).split('.')[0])
        final_report = final_report.replace("[number]", str(len(research_data)))
        
        output_file = self.output_dir / f"comprehensive_analysis_{timestamp}.md"
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(final_report)
            
            self.logger.info(f"✅ Comprehensive report saved: {output_file}")
            self.logger.info(f"📊 Analysis completed in {str(duration).split('.')[0]}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error saving report: {e}")
            return False


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate comprehensive business intelligence report')
    parser.add_argument('--research-dir', default='01-research-raw', help='Research data directory')
    parser.add_argument('--output-dir', default='06-research-reports', help='Output directory')
    
    args = parser.parse_args()
    
    generator = ComprehensiveReportGenerator(args.research_dir, args.output_dir)
    success = generator.generate_report()
    
    if success:
        print("🎉 Comprehensive report generation completed successfully!")
    else:
        print("❌ Comprehensive report generation failed")
        exit(1)


if __name__ == "__main__":
    main()