#!/usr/bin/env python3
# Media Content Generator - Creates video scripts, audio scripts, and visual prompts

import os
import time
import random
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()

class MediaContentGenerator:
    def __init__(self, case_studies_dir="08-case-studies", output_dir="11-media-content"):
        self.case_studies_dir = Path(case_studies_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.setup_logging()
        self.setup_gemini()
        
    def retry_with_backoff(self, func, *args, max_retries=3, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                self.logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {wait_time:.1f}s...")
                time.sleep(wait_time)
        return None
        
    def setup_logging(self):
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def setup_gemini(self):
        try:
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                self.logger.error("GEMINI_API_KEY not found")
                self.model = None
                return
                
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name='gemini-2.5-pro',
                generation_config={
                    "temperature": 0.6,
                    "top_p": 0.9,
                    "max_output_tokens": 8000,
                }
            )
            self.logger.info("Gemini 2.5 Pro initialized for media generation")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
            
    def load_case_studies(self) -> List[Dict]:
        if not self.case_studies_dir.exists():
            self.logger.error(f"Case studies directory not found: {self.case_studies_dir}")
            return []
            
        case_studies = []
        files = list(self.case_studies_dir.glob("case_study_*.md"))
        
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                parts = file.stem.split('_')
                if len(parts) >= 4:
                    category = parts[2]
                    angle = parts[3]
                    
                    case_studies.append({
                        'filename': file.name,
                        'category': category,
                        'angle': angle,
                        'content': content,
                        'path': str(file)
                    })
                    
            except Exception as e:
                self.logger.warning(f"Could not process {file}: {e}")
                
        self.logger.info(f"Loaded {len(case_studies)} case studies for media generation")
        return case_studies
        
    def generate_notebooklm_script(self, case_study: Dict) -> str:
        if not self.model:
            return ""
            
        prompt = f"""Create a NotebookLM optimized video script for a 5-minute educational video.

SOURCE CASE STUDY:
{case_study['content'][:25000]}

**NotebookLM Video Script Requirements:**

**1. CLEAR DOCUMENT STRUCTURE**
- Title slide content
- Key points organized in logical sections
- Data points and statistics clearly highlighted
- Actionable takeaways separated

**2. SCRIPT FORMAT:**

**TITLE SLIDE:**
"The {case_study['category'].replace('_', ' ').title()} Opportunity: {case_study['angle'].replace('_', ' ').title()}"

**SECTION 1: MARKET OVERVIEW (60 seconds)**
- Main market insight
- Key statistics
- Why this matters now

**SECTION 2: KEY OPPORTUNITIES (120 seconds)**
- Top 3 specific opportunities identified
- Market gaps and unmet needs
- Evidence from research

**SECTION 3: STRATEGIC INSIGHTS (90 seconds)**
- Actionable strategies
- Implementation approaches
- Success factors

**SECTION 4: NEXT STEPS (30 seconds)**
- Immediate actions
- Key takeaways
- Call to action

Generate a complete script optimized for NotebookLM's automatic video generation system."""

        return self.retry_with_backoff(lambda: self.model.generate_content(prompt).text)
            
    def generate_veo3_prompts(self, case_study: Dict) -> str:
        if not self.model:
            return ""
            
        prompt = f"""Create advanced Veo 3 video generation prompts using the 2025 JSON prompting method.

SOURCE CASE STUDY INSIGHTS:
{case_study['content'][:20000]}

Generate 3 different Veo 3 prompts for this business intelligence content:

**1. PROFESSIONAL PRESENTATION STYLE**
```json
{{
  "scene": "Professional business presenter in modern office",
  "character": "Confident business analyst in navy blue suit, standing at glass whiteboard",
  "camera": "Medium shot, slightly low angle for authority",
  "lighting": "Soft natural light from large windows, professional office lighting",
  "action": "Presenter gesturing towards data visualizations while explaining insights",
  "dialogue": "Speaking directly to camera saying: 'Our research reveals three critical market opportunities in {case_study['category'].replace('_', ' ')}.'",
  "audio": "Clear professional voice, ambient office sounds, no background music",
  "duration": "8 seconds",
  "style": "Corporate documentary, high production value"
}}
```

**2. ANIMATED INFOGRAPHIC STYLE**
```json
{{
  "scene": "Dynamic business data visualization coming to life",
  "visuals": "Charts, graphs, and statistics materializing and animating smoothly",
  "camera": "Smooth camera movement through 3D data landscape",
  "colors": "Professional blue and white color scheme with gold accents",
  "action": "Data points connecting, trends emerging, key statistics highlighting",
  "text_overlay": "Key insight: '[main insight from case study]'",
  "audio": "Modern tech sounds, data processing audio, subtle background music",
  "duration": "8 seconds",
  "style": "Premium business infographic animation"
}}
```

**3. STORYTELLING APPROACH**
```json
{{
  "scene": "Split screen showing problem vs solution scenarios",
  "left_side": "Frustrated entrepreneur at cluttered desk with overwhelming tools",
  "right_side": "Same entrepreneur confidently using streamlined solution",
  "camera": "Smooth transition between split screens, ending on successful side",
  "lighting": "Contrast lighting - dim on problem side, bright on solution side",
  "action": "Visual transformation showing the opportunity in action",
  "dialogue": "Narrator saying: 'While most entrepreneurs struggle with [specific problem], smart businesses are capitalizing on [opportunity].'",
  "audio": "Professional narrator voice, ambient business sounds, uplifting transition music",
  "duration": "8 seconds",
  "style": "Business success story, cinematic quality"
}}
```

Provide these 3 complete JSON prompts ready for Veo 3 generation."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error generating Veo 3 prompts: {e}")
            return ""
            
    def generate_audio_book_script(self, case_studies: List[Dict]) -> str:
        if not self.model:
            return ""
            
        combined_content = ""
        categories_covered = []
        for study in case_studies[:5]:
            categories_covered.append(study['category'])
            combined_content += f"\n\n## {study['category']} - {study['angle']}\n"
            combined_content += study['content'][:8000]
            
        prompt = f"""Create a comprehensive audio book script from these business intelligence case studies.

CASE STUDIES DATA:
{combined_content[:35000]}

**AUDIO BOOK TITLE:** "The Modern Business Intelligence Guide: Insider Insights from {len(categories_covered)} Industries"

**AUDIO BOOK STRUCTURE:**

**INTRODUCTION (5 minutes)**
- Welcome and overview
- Why this research matters
- What listeners will learn

**PART I: MARKET LANDSCAPE (15 minutes)**
- Current business environment
- Major trends across industries
- Common challenges entrepreneurs face

**PART II: INDUSTRY DEEP DIVES (30 minutes)**
For each category covered: {', '.join(categories_covered)}
- Key market opportunities
- Specific pain points and solutions
- Success strategies

**PART III: STRATEGIC FRAMEWORKS (20 minutes)**
- Universal business principles
- Cross-industry success patterns
- Decision-making frameworks

**PART IV: IMPLEMENTATION PLAYBOOK (15 minutes)**
- Step-by-step action plans
- Tools and resources
- Success metrics

**CONCLUSION (5 minutes)**
- Key takeaways summary
- Next steps for listeners
- Additional resources

Generate a complete audio book script optimized for professional narration."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error generating audio book script: {e}")
            return ""
            
    def generate_infographic_prompts(self, case_study: Dict) -> str:
        if not self.model:
            return ""
            
        prompt = f"""Create detailed infographic design prompts based on this case study.

SOURCE CASE STUDY:
{case_study['content'][:20000]}

Generate 3 different infographic concepts:

**1. DATA-DRIVEN INFOGRAPHIC**
**Title:** "{case_study['category'].replace('_', ' ').title()} Market Opportunities: Key Statistics"
**Visual Layout:**
- Header: Bold title with category icon
- Main statistic: Large number with context
- Supporting data: 3-4 key metrics in circular layouts
- Process flow: Visual journey showing opportunity to success
- Color scheme: Professional blue (#1B365D), accent orange (#FF6B35), light gray (#F8F9FA)

**2. PROCESS INFOGRAPHIC**
**Title:** "Step-by-Step Guide to Capitalizing on {case_study['category'].replace('_', ' ').title()} Opportunities"
**Visual Layout:**
- Horizontal timeline or vertical process flow
- Numbered steps with icons
- Decision points with arrows
- Success metrics at each stage
- Color scheme: Gradient from blue to green showing progression

**3. COMPARISON INFOGRAPHIC**
**Title:** "Traditional Approach vs Smart Strategy in {case_study['category'].replace('_', ' ').title()}"
**Visual Layout:**
- Split screen design
- Left side: Problems/old way (red/orange tones)
- Right side: Solutions/new way (green/blue tones)
- Central divider with comparison arrows
- Bottom: Results comparison

Provide complete design specifications for each infographic concept."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error generating infographic prompts: {e}")
            return ""
            
    def save_media_content(self, content: str, media_type: str, case_study_info: str = "") -> str:
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        
        if case_study_info:
            filename = f"{media_type}_{case_study_info}_{timestamp}.md"
        else:
            filename = f"{media_type}_{timestamp}.md"
            
        file_path = self.output_dir / filename
        
        header = f"""# {media_type.replace('_', ' ').title()}

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Source**: Business Intelligence Case Studies  
**Media Type**: {media_type.replace('_', ' ').title()}  

---

{content}

---

*Generated from comprehensive business intelligence research for professional media production*
"""
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(header)
            self.logger.info(f"Media content saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error saving media content: {e}")
            return ""
            
    def generate_all_media_content(self) -> Dict[str, List[str]]:
        case_studies = self.load_case_studies()
        if not case_studies:
            return {}
            
        generated_content = {}
        
        # Generate NotebookLM video scripts
        self.logger.info("Generating NotebookLM video scripts...")
        generated_content['notebooklm_scripts'] = []
        for study in case_studies:
            content = self.generate_notebooklm_script(study)
            if content:
                file_path = self.save_media_content(content, "notebooklm_script", f"{study['category']}_{study['angle']}")
                if file_path:
                    generated_content['notebooklm_scripts'].append(file_path)
            time.sleep(4 + random.uniform(0, 2))
            
        # Generate Veo 3 prompts
        self.logger.info("Generating Veo 3 video prompts...")
        generated_content['veo3_prompts'] = []
        for study in case_studies:
            content = self.generate_veo3_prompts(study)
            if content:
                file_path = self.save_media_content(content, "veo3_prompts", f"{study['category']}_{study['angle']}")
                if file_path:
                    generated_content['veo3_prompts'].append(file_path)
            time.sleep(4 + random.uniform(0, 2))
            
        # Generate infographic prompts
        self.logger.info("Generating infographic design prompts...")
        generated_content['infographic_prompts'] = []
        for study in case_studies:
            content = self.generate_infographic_prompts(study)
            if content:
                file_path = self.save_media_content(content, "infographic_prompts", f"{study['category']}_{study['angle']}")
                if file_path:
                    generated_content['infographic_prompts'].append(file_path)
            time.sleep(4 + random.uniform(0, 2))
            
        # Generate audio book script
        self.logger.info("Generating audio book script...")
        audio_content = self.generate_audio_book_script(case_studies)
        if audio_content:
            file_path = self.save_media_content(audio_content, "audio_book_script")
            generated_content['audio_book'] = [file_path] if file_path else []
            
        return generated_content

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate media content from case studies')
    parser.add_argument('--case-studies-dir', default='08-case-studies', help='Case studies directory')
    parser.add_argument('--output-dir', default='11-media-content', help='Output directory')
    
    args = parser.parse_args()
    
    generator = MediaContentGenerator(args.case_studies_dir, args.output_dir)
    results = generator.generate_all_media_content()
    
    total_content = sum(len(items) for items in results.values())
    
    if total_content > 0:
        print(f"Generated {total_content} media content pieces!")
        for media_type, files in results.items():
            print(f"  {media_type}: {len(files)} files")
    else:
        print("No media content generated")
        exit(1)

if __name__ == "__main__":
    main()