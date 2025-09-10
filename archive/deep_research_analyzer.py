#!/usr/bin/env python3
"""
Deep Research Analyzer using Gemini 2.5 Pro
Enhanced research capabilities with multi-round analysis and web search integration
"""

import os
import json
import time
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()


class DeepResearchAnalyzer:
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
        """Initialize Gemini 2.5 Pro with Deep Research capabilities"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            self.logger.error("❌ GEMINI_API_KEY not found")
            self.model = None
            return
            
        genai.configure(api_key=api_key)
        
        # Use Gemini 2.5 Pro for enhanced reasoning
        try:
            self.model = genai.GenerativeModel(
                model_name='gemini-2.5-pro',
                generation_config={
                    "temperature": 0.3,
                    "top_p": 0.8,
                    "max_output_tokens": 8000,
                }
            )
            self.logger.info("✅ Gemini 2.5 Pro initialized successfully")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize Gemini 2.5 Pro: {e}")
            self.model = None
            
    def load_research_data(self) -> List[str]:
        """Load all research files"""
        if not self.research_dir.exists():
            self.logger.error(f"❌ Research directory not found: {self.research_dir}")
            return []
            
        files = list(self.research_dir.glob("*_enhanced.md"))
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
        
    def chunk_data(self, data: List[str], max_chunk_size: int = 50000) -> List[str]:
        """Chunk data for optimal processing with 1M token context"""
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
        
    def deep_research_analysis(self, research_topic: str, data_chunk: str) -> str:
        """Perform deep research analysis on a specific topic"""
        if not self.model:
            return ""
            
        deep_research_prompt = f"""
As a deep research analyst with access to comprehensive business intelligence data, perform an in-depth multi-layered analysis on: {research_topic}

RESEARCH DATA TO ANALYZE:
{data_chunk}

DEEP RESEARCH METHODOLOGY:
1. HYPOTHESIS GENERATION: Develop multiple hypotheses about market opportunities
2. EVIDENCE ANALYSIS: Extract supporting and contradicting evidence from the data
3. PATTERN RECOGNITION: Identify recurring themes and emerging trends
4. COMPETITIVE INTELLIGENCE: Analyze competitive landscape implications
5. STRATEGIC SYNTHESIS: Formulate evidence-based strategic recommendations

MULTI-ROUND ANALYSIS APPROACH:
- Round 1: Surface-level pattern identification
- Round 2: Deep trend analysis and correlation identification  
- Round 3: Strategic implications and opportunity assessment
- Round 4: Risk analysis and mitigation strategies
- Round 5: Implementation roadmap and success metrics

COMPREHENSIVE OUTPUT REQUIREMENTS:
1. Executive Summary (200 words): Key findings and strategic insights
2. Market Opportunity Analysis: Ranked opportunities with evidence
3. Competitive Landscape: Key players, gaps, and positioning strategies
4. Strategic Recommendations: Actionable steps with risk assessment
5. Implementation Timeline: Phased approach with milestones
6. Success Metrics: KPIs and measurement frameworks

Focus on actionable business intelligence with quantifiable insights where possible.
Identify specific market gaps, customer pain points, and revenue opportunities.
Provide evidence-based reasoning for all conclusions.
"""

        try:
            self.logger.info(f"🔄 Running deep research analysis on: {research_topic}")
            response = self.model.generate_content(deep_research_prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"❌ Error in deep research analysis: {e}")
            return ""
            
    def multi_round_research(self, initial_insights: str) -> str:
        """Perform multi-round research refinement"""
        if not self.model:
            return ""
            
        refinement_prompt = f"""
MULTI-ROUND RESEARCH REFINEMENT

INITIAL INSIGHTS:
{initial_insights}

REFINEMENT OBJECTIVES:
1. Validate initial findings with deeper analysis
2. Identify overlooked opportunities or risks
3. Cross-reference insights for consistency
4. Develop more nuanced strategic recommendations
5. Create implementation-ready action plans

ADVANCED ANALYSIS REQUIREMENTS:
- Challenge initial assumptions with counter-evidence
- Identify correlation vs causation in observed patterns
- Develop scenario-based strategic alternatives
- Quantify opportunity sizes and market potential
- Create risk-adjusted implementation priorities

ENHANCED OUTPUT:
Generate a refined, evidence-backed strategic analysis that addresses:
1. Validated market opportunities with sizing
2. Competitive positioning strategies
3. Risk-mitigated implementation approach
4. Resource requirements and timelines
5. Success probability assessments

Focus on actionable intelligence that can drive immediate business decisions.
"""

        try:
            response = self.model.generate_content(refinement_prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"❌ Error in multi-round research: {e}")
            return ""
            
    def synthesize_comprehensive_report(self, analyses: List[str]) -> str:
        """Synthesize multiple analyses into comprehensive report"""
        if not self.model:
            return ""
            
        combined_analyses = "\n\n---ANALYSIS SECTION---\n\n".join(analyses)
        
        synthesis_prompt = f"""
COMPREHENSIVE BUSINESS INTELLIGENCE SYNTHESIS

INDIVIDUAL ANALYSES:
{combined_analyses}

SYNTHESIS REQUIREMENTS:
Create a comprehensive business intelligence report that synthesizes all analyses into:

1. EXECUTIVE SUMMARY (500 words)
   - Top 5 strategic insights
   - Primary market opportunities
   - Critical success factors
   - Recommended immediate actions

2. MARKET OPPORTUNITY MATRIX (300 words)
   - Opportunity ranking with market size estimates
   - Entry barrier analysis
   - Competitive intensity assessment
   - Revenue potential scoring

3. STRATEGIC ROADMAP (400 words)
   - 90-day quick wins
   - 6-month strategic initiatives
   - 12-month growth objectives
   - Long-term vision alignment

4. COMPETITIVE INTELLIGENCE (300 words)
   - Key competitor analysis
   - Market positioning gaps
   - Differentiation strategies
   - Competitive advantages

5. RISK ASSESSMENT & MITIGATION (200 words)
   - Primary risk factors
   - Probability and impact analysis
   - Mitigation strategies
   - Contingency planning

6. IMPLEMENTATION FRAMEWORK (300 words)
   - Resource requirements
   - Success metrics and KPIs
   - Monitoring and optimization approach
   - Scaling strategies

QUALITY STANDARDS:
- Evidence-based conclusions only
- Quantified insights where possible
- Actionable recommendations
- Clear strategic priorities
- Implementation-ready guidance

Generate a research-grade business intelligence report suitable for executive decision-making.
"""

        try:
            self.logger.info("🔄 Synthesizing comprehensive report...")
            response = self.model.generate_content(synthesis_prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"❌ Error synthesizing report: {e}")
            return ""
            
    def generate_deep_research_report(self) -> bool:
        """Generate comprehensive deep research report"""
        start_time = datetime.now()
        self.logger.info("🚀 Starting deep research analysis")
        
        research_data = self.load_research_data()
        if not research_data:
            return False
            
        chunks = self.chunk_data(research_data, max_chunk_size=80000)  # Larger chunks for 2.5 Pro
        
        # Define research topics for deep analysis
        research_topics = [
            "Market Trends and Emerging Opportunities",
            "Competitive Landscape and Strategic Positioning", 
            "Customer Pain Points and Solution Validation",
            "Revenue Models and Business Model Innovation",
            "Technology Trends and Digital Transformation"
        ]
        
        topic_analyses = []
        
        # Perform deep research on each topic
        for topic in research_topics:
            self.logger.info(f"📊 Deep research analysis: {topic}")
            
            topic_insights = []
            for i, chunk in enumerate(chunks, 1):
                self.logger.info(f"   Processing chunk {i}/{len(chunks)} for {topic}")
                analysis = self.deep_research_analysis(topic, chunk)
                if analysis:
                    topic_insights.append(analysis)
                time.sleep(2)  # Rate limiting
                
            # Synthesize topic insights
            if topic_insights:
                combined_topic_analysis = "\n\n".join(topic_insights)
                refined_analysis = self.multi_round_research(combined_topic_analysis)
                if refined_analysis:
                    topic_analyses.append(f"## {topic}\n\n{refined_analysis}")
                    
        # Generate final comprehensive report
        if topic_analyses:
            self.logger.info("🔄 Creating final comprehensive report...")
            final_report = self.synthesize_comprehensive_report(topic_analyses)
            
            # Save comprehensive report
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            duration = datetime.now() - start_time
            
            report_content = f"""# Deep Research Business Intelligence Report - {datetime.now().strftime('%Y-%m-%d')}

**Generated**: {timestamp}
**Analysis Duration**: {str(duration).split('.')[0]}
**Research Method**: Gemini 2.5 Pro Deep Research Analysis
**Data Sources**: {len(research_data)} enhanced research files
**Analysis Depth**: Multi-round research with evidence validation

---

{final_report}

---

## Research Methodology

This report was generated using Gemini 2.5 Pro's advanced reasoning capabilities with:
- Multi-round analysis for hypothesis validation
- Evidence-based strategic insights
- Cross-referenced business intelligence
- Implementation-ready recommendations

**Topics Analyzed**: {len(research_topics)} strategic research areas
**Data Processing**: {len(chunks)} analytical chunks
**Quality Standard**: Research-grade business intelligence

---

*Deep Research Analysis powered by Gemini 2.5 Pro*
*Generated from community insights and business intelligence data*
"""

            output_file = self.output_dir / f"deep_research_analysis_{timestamp}.md"
            
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                
                self.logger.info(f"✅ Deep research report saved: {output_file}")
                self.logger.info(f"📊 Analysis completed in {str(duration).split('.')[0]}")
                return True
                
            except Exception as e:
                self.logger.error(f"❌ Error saving report: {e}")
                return False
        else:
            self.logger.error("❌ No analyses generated")
            return False


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Deep Research Analyzer using Gemini 2.5 Pro')
    parser.add_argument('--research-dir', default='01-research-raw', help='Research data directory')
    parser.add_argument('--output-dir', default='06-research-reports', help='Output directory')
    
    args = parser.parse_args()
    
    analyzer = DeepResearchAnalyzer(args.research_dir, args.output_dir)
    success = analyzer.generate_deep_research_report()
    
    if success:
        print("🎉 Deep research analysis completed successfully!")
    else:
        print("❌ Deep research analysis failed")
        exit(1)


if __name__ == "__main__":
    main()