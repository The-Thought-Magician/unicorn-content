#!/usr/bin/env python3
"""
Enhanced Content Generator
Generates all content types: lead magnets, newsletters, video scripts, audio scripts, infographics
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()


class TemplateLoader:
    """Load templates from 02-content-templates directory"""
    
    def __init__(self, templates_dir="02-content-templates"):
        self.templates_dir = Path(templates_dir)
        
    def load_template(self, template_name: str) -> str:
        """Load a specific template"""
        template_file = self.templates_dir / f"{template_name}.md"
        if not template_file.exists():
            return ""
        
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            print(f"⚠️ Error loading template {template_name}: {e}")
            return ""


class EnhancedContentGenerator:
    def __init__(self, research_dir="01-research-raw"):
        self.research_dir = Path(research_dir)
        self.template_loader = TemplateLoader()
        
        # Create output directories
        self.output_dirs = {
            'lead_magnets': Path("03-lead-magnets"),
            'newsletters': Path("04-newsletters"), 
            'handbooks': Path("05-handbooks"),
            'reports': Path("06-research-reports"),
            'video_scripts': Path("07-video-scripts"),
            'audio_scripts': Path("08-audio-scripts"),
            'infographics': Path("09-infographics")
        }
        
        for dir_path in self.output_dirs.values():
            dir_path.mkdir(exist_ok=True)
            
        self.setup_gemini()
        
    def setup_gemini(self):
        """Initialize Gemini API"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            print("❌ GEMINI_API_KEY not found")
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
        print("✅ Gemini API initialized successfully")
        
    def load_research_data(self) -> str:
        """Load and combine research data"""
        files = list(self.research_dir.glob("*_enhanced.md"))
        
        if not files:
            print("⚠️ No enhanced research files found")
            return ""
            
        combined_data = []
        for file in files[:10]:  # Limit to 10 files for efficiency
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = f.read()
                combined_data.append(content)
            except Exception as e:
                print(f"⚠️ Error reading {file}: {e}")
                
        return "\n\n---\n\n".join(combined_data)
        
    def generate_content_from_template(self, template_name: str, research_data: str, output_dir: Path, content_type: str) -> str:
        """Generate content using a template"""
        if not self.model:
            print("❌ Gemini not configured")
            return ""
            
        template = self.template_loader.load_template(template_name)
        if not template:
            print(f"❌ Template {template_name} not found")
            return ""
            
        # Extract first template from file (templates contain multiple prompts)
        template_sections = template.split("```")
        if len(template_sections) < 2:
            print(f"❌ Invalid template format in {template_name}")
            return ""
            
        # Get first template prompt
        prompt_template = template_sections[1]
        
        # Replace template variables
        prompt = prompt_template.replace("{RESEARCH_DATA}", research_data[:15000])  # Limit size
        prompt = prompt.replace("{TARGET_AUDIENCE}", "small business owners and entrepreneurs")
        prompt = prompt.replace("{PAIN_POINT}", "struggling with business growth and customer acquisition")
        prompt = prompt.replace("{BRAND_VOICE}", "professional, helpful, and encouraging")
        prompt = prompt.replace("{CONTENT_GOAL}", "educate and provide actionable business insights")
        prompt = prompt.replace("{CALL_TO_ACTION}", "implement these strategies for business growth")
        
        try:
            print(f"🔄 Generating {content_type}...")
            response = self.model.generate_content(prompt)
            content = response.text
            
            # Save content
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            filename = f"{timestamp}_{content_type.replace(' ', '-')}.md"
            output_file = output_dir / filename
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# {content_type.title()}\n\n")
                f.write(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Type**: {content_type}\n\n")
                f.write("---\n\n")
                f.write(content)
                
            print(f"✅ {content_type} saved: {filename}")
            return str(output_file)
            
        except Exception as e:
            print(f"❌ Error generating {content_type}: {e}")
            return ""
            
    def generate_all_content(self) -> Dict[str, str]:
        """Generate all types of content"""
        print("🚀 Starting enhanced content generation pipeline")
        
        research_data = self.load_research_data()
        if not research_data:
            return {}
            
        print(f"📊 Loaded research data ({len(research_data)} characters)")
        
        results = {}
        
        # Define content types and their templates
        content_configs = [
            {
                'template': 'lead-magnet-prompts',
                'output_dir': self.output_dirs['lead_magnets'],
                'content_type': 'lead magnet',
                'description': 'High-value free resource'
            },
            {
                'template': 'newsletter-prompts', 
                'output_dir': self.output_dirs['newsletters'],
                'content_type': 'newsletter',
                'description': 'Weekly business newsletter'
            },
            {
                'template': 'handbook-prompts',
                'output_dir': self.output_dirs['handbooks'], 
                'content_type': 'handbook',
                'description': 'Comprehensive business guide'
            },
            {
                'template': 'video-script-prompts',
                'output_dir': self.output_dirs['video_scripts'],
                'content_type': 'video script', 
                'description': 'YouTube video script'
            },
            {
                'template': 'audio-content-prompts',
                'output_dir': self.output_dirs['audio_scripts'],
                'content_type': 'audio script',
                'description': 'Podcast episode script'  
            },
            {
                'template': 'infographic-prompts',
                'output_dir': self.output_dirs['infographics'],
                'content_type': 'infographic design',
                'description': 'Visual infographic design prompt'
            }
        ]
        
        # Generate each content type
        for config in content_configs:
            result = self.generate_content_from_template(
                config['template'],
                research_data,
                config['output_dir'],
                config['content_type']
            )
            
            if result:
                results[config['content_type']] = result
                
        return results
        
    def generate_quick_content_set(self) -> Dict[str, str]:
        """Generate a quick set of essential content"""
        print("⚡ Starting quick content generation")
        
        research_data = self.load_research_data()
        if not research_data:
            return {}
            
        results = {}
        
        # Essential content only
        essential_configs = [
            ('lead-magnet-prompts', self.output_dirs['lead_magnets'], 'lead magnet'),
            ('newsletter-prompts', self.output_dirs['newsletters'], 'newsletter'),
            ('video-script-prompts', self.output_dirs['video_scripts'], 'video script'),
        ]
        
        for template_name, output_dir, content_type in essential_configs:
            result = self.generate_content_from_template(template_name, research_data, output_dir, content_type)
            if result:
                results[content_type] = result
                
        return results


def main():
    """Main execution with different modes"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Content Generator')
    parser.add_argument('--mode', choices=['all', 'quick', 'video', 'audio', 'infographic'], 
                       default='quick', help='Generation mode')
    parser.add_argument('--research-dir', default='01-research-raw', help='Research directory')
    
    args = parser.parse_args()
    
    generator = EnhancedContentGenerator(args.research_dir)
    
    if args.mode == 'all':
        results = generator.generate_all_content()
    elif args.mode == 'quick':
        results = generator.generate_quick_content_set()
    elif args.mode == 'video':
        research_data = generator.load_research_data()
        results = {'video script': generator.generate_content_from_template(
            'video-script-prompts', research_data, generator.output_dirs['video_scripts'], 'video script')}
    elif args.mode == 'audio': 
        research_data = generator.load_research_data()
        results = {'audio script': generator.generate_content_from_template(
            'audio-content-prompts', research_data, generator.output_dirs['audio_scripts'], 'audio script')}
    elif args.mode == 'infographic':
        research_data = generator.load_research_data()
        results = {'infographic design': generator.generate_content_from_template(
            'infographic-prompts', research_data, generator.output_dirs['infographics'], 'infographic design')}
    
    print(f"\n🎉 Content generation completed!")
    print(f"📄 Generated {len(results)} content pieces:")
    for content_type, file_path in results.items():
        print(f"   • {content_type}: {Path(file_path).name}")


if __name__ == "__main__":
    main()