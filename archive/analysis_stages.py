#!/usr/bin/env python3
# Analysis stage definitions and configuration

from dataclasses import dataclass
from typing import List, Optional

@dataclass
class AnalysisStage:
    name: str
    description: str
    prompt_template: str
    max_tokens: int
    output_format: str

class AnalysisStageManager:
    def __init__(self):
        self.stages = self.define_analysis_stages()
        
    def define_analysis_stages(self) -> List[AnalysisStage]:
        # Define multi-stage analysis pipeline
        return [
            AnalysisStage(
                name="initial_analysis",
                description="Initial content analysis and categorization",
                prompt_template="Analyze this research content for key themes, business opportunities, and market insights: {content}",
                max_tokens=2000,
                output_format="structured_analysis"
            ),
            AnalysisStage(
                name="business_insights",
                description="Extract actionable business insights",
                prompt_template="Extract specific business opportunities and actionable insights from: {content}",
                max_tokens=2000,
                output_format="business_opportunities"
            ),
            AnalysisStage(
                name="market_analysis",
                description="Analyze market trends and competitive landscape",
                prompt_template="Analyze market trends, competition, and positioning opportunities from: {content}",
                max_tokens=2000,
                output_format="market_report"
            ),
            AnalysisStage(
                name="content_strategy",
                description="Generate content and marketing strategies",
                prompt_template="Create content marketing strategies and lead magnet ideas based on: {content}",
                max_tokens=2000,
                output_format="content_strategy"
            )
        ]
        
    def get_stage(self, name: str) -> Optional[AnalysisStage]:
        # Get specific analysis stage by name
        for stage in self.stages:
            if stage.name == name:
                return stage
        return None
