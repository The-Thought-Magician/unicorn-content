#!/usr/bin/env python3
"""
Simplified Content Generator
Main content generation functionality following CLAUDE.md guidelines
"""

import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv
import google.generativeai as genai

from content_templates import ContentTemplates, ContentFormatter

load_dotenv()


class ContentGenerator:
    def __init__(self, research_dir="01-research-raw", output_base_dir="."):
        self.research_dir = Path(research_dir)
        self.output_base_dir = Path(output_base_dir)
        
        self.lead_magnets_dir = self.output_base_dir / "03-lead-magnets"
        self.newsletters_dir = self.output_base_dir / "04-newsletters"
        self.research_reports_dir = self.output_base_dir / "06-research-reports"
        
        for dir_path in [self.lead_magnets_dir, self.newsletters_dir, self.research_reports_dir]:
            dir_path.mkdir(exist_ok=True)
        
        self.templates = ContentTemplates()
        self.formatter = ContentFormatter()
        self.setup_gemini()
        
    def setup_gemini(self):
        """Initialize Gemini API"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            print("❌ GEMINI_API_KEY not found")
            self.model = None
            return
        
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name='gemini-1.5-pro',
                generation_config={
                    "temperature": 0.7,
                    "top_p": 0.8,
                    "max_output_tokens": 4000,
                }
            )
            print("✅ Gemini API initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize Gemini: {e}")
            self.model = None
    
    def load_research_files(self) -> List[Dict]:
        """Load and process research files"""
        research_files = list(self.research_dir.glob("*_enhanced.md"))
        
        if not research_files:
            print("⚠️ No enhanced research files found")
            return []
        
        file_data = []
        for file_path in research_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                file_data.append({
                    'filename': file_path.name,
                    'content': content,
                    'size': len(content)
                })
            except Exception as e:
                print(f"❌ Error loading {file_path}: {e}")
        
        print(f"📊 Loaded {len(file_data)} research files")
        return file_data
    
    def generate_with_gemini(self, prompt: str, max_retries: int = 3) -> Optional[str]:
        """Generate content using Gemini with retry logic"""
        if not self.model:
            return None
        
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                if response and response.text:
                    return response.text.strip()
                else:
                    print(f"⚠️ Empty response on attempt {attempt + 1}")
            except Exception as e:
                print(f"❌ Generation error (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)
        
        return None
    
    def create_market_analysis(self, research_data: List[Dict]) -> Optional[str]:
        """Generate comprehensive market analysis"""
        if not research_data:
            return None
        
        print("🔄 Generating market analysis...")
        
        combined_data = "\n\n".join([
            f"## File: {item['filename']}\n{item['content'][:2000]}"
            for item in research_data[:10]
        ])
        
        prompt = self.templates.get_analysis_prompt(combined_data)
        content = self.generate_with_gemini(prompt)
        
        if content:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            filename = f"market_analysis_{timestamp}.md"
            file_path = self.research_reports_dir / filename
            
            total_engagement = sum(1 for item in research_data)  # Simplified metric
            formatted_content = self.formatter.format_analysis(content, len(research_data), total_engagement)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(formatted_content)
            
            print(f"✅ Market analysis saved: {file_path}")
            return str(file_path)
        
        return None
    
    def create_lead_magnet(self, research_data: List[Dict]) -> Optional[str]:
        """Generate lead magnet from highest relevance post"""
        if not research_data:
            return None
        
        print("🔄 Generating lead magnet...")
        
        best_post = research_data[0]
        title_match = best_post['content'].split('\n')[0].replace('# ', '')
        
        prompt = self.templates.get_lead_magnet_prompt(best_post['content'][:3000], title_match)
        content = self.generate_with_gemini(prompt)
        
        if content:
            timestamp = datetime.now().strftime('%Y-%m-%d')
            safe_title = ''.join(c for c in title_match.lower()[:30] if c.isalnum() or c in '-_').replace(' ', '-')
            filename = f"{timestamp}_{safe_title}_lead-magnet.md"
            file_path = self.lead_magnets_dir / filename
            
            source_summary = f"- {title_match} (Source: {best_post['filename']})"
            formatted_content = self.formatter.format_lead_magnet(title_match, content, source_summary)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(formatted_content)
            
            print(f"✅ Lead magnet saved: {file_path}")
            return str(file_path)
        
        return None
    
    def create_newsletter(self, research_data: List[Dict]) -> Optional[str]:
        """Generate newsletter from recent discussions"""
        if not research_data:
            return None
        
        print("🔄 Generating newsletter content...")
        
        recent_data = "\n\n".join([
            f"## {item['filename']}\n{item['content'][:1500]}"
            for item in research_data[:5]
        ])
        
        prompt = self.templates.get_newsletter_prompt(recent_data)
        content = self.generate_with_gemini(prompt)
        
        if content:
            timestamp = datetime.now().strftime('%Y-%m-%d')
            filename = f"{timestamp}_weekly-business-newsletter.md"
            file_path = self.newsletters_dir / filename
            
            formatted_content = self.formatter.format_newsletter(content, len(research_data))
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(formatted_content)
            
            print(f"✅ Newsletter saved: {file_path}")
            return str(file_path)
        
        return None
    
    def run_content_generation(self) -> Dict[str, str]:
        """Run complete content generation pipeline"""
        if not self.model:
            print("❌ Cannot generate content - Gemini not configured")
            return {}
        
        print("🚀 Starting content generation pipeline")
        
        research_data = self.load_research_files()
        if not research_data:
            return {}
        
        results = {}
        
        analysis_file = self.create_market_analysis(research_data)
        if analysis_file:
            results['market_analysis'] = analysis_file
        
        lead_magnet_file = self.create_lead_magnet(research_data)
        if lead_magnet_file:
            results['lead_magnet'] = lead_magnet_file
        
        newsletter_file = self.create_newsletter(research_data)
        if newsletter_file:
            results['newsletter'] = newsletter_file
        
        print(f"✅ Generated {len(results)} content pieces")
        return results


def main():
    """Main execution"""
    generator = ContentGenerator()
    results = generator.run_content_generation()
    
    if results:
        print("\n🎉 Content generation completed!")
        for content_type, file_path in results.items():
            print(f"📄 {content_type}: {Path(file_path).name}")
    else:
        print("\n⚠️ No content generated")


if __name__ == "__main__":
    main()