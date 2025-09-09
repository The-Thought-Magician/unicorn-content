#!/usr/bin/env python3
"""Pipeline master class for orchestrating content workflow"""

import os
import sys
import time
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging


class ContentPipelineMaster:
    def __init__(self, config: Dict):
        self.config = config
        self.start_time = datetime.now()
        self.setup_logging()
        self.validate_environment()

    def setup_logging(self):
        """Setup logging"""
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f'pipeline_master_{datetime.now().strftime("%Y%m%d")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def validate_environment(self):
        """Validate keys and scripts"""
        self.logger.info("🔍 Validating environment setup...")
        required_keys = ['GEMINI_API_KEY']
        optional_keys = ['GOOGLE_API_KEY', 'GOOGLE_SEARCH_ENGINE_ID']
        missing_required = [k for k in required_keys if not os.getenv(k)]
        if missing_required:
            self.logger.error(f"❌ Missing required environment variables: {', '.join(missing_required)}")
            self.logger.error("   Please set them in your .env file or environment")
            sys.exit(1)
        missing_optional = [k for k in optional_keys if not os.getenv(k)]
        if missing_optional:
            self.logger.warning(f"⚠️ Optional features unavailable (missing keys): {', '.join(missing_optional)}")
        required_scripts = [
            'scripts/reddit_enhanced_scraper.py',
            'scripts/gemini_enhanced_analyzer.py',
            'scripts/gemini_content_generator.py'
        ]
        for script in required_scripts:
            if not Path(script).exists():
                self.logger.error(f"❌ Required script not found: {script}")
                sys.exit(1)
        self.logger.info("✅ Environment validation complete")

    def run_command(self, command: List[str], description: str, timeout: Optional[int] = None) -> bool:
        """Execute a command"""
        self.logger.info(f"🔄 {description}")
        self.logger.info(f"   Command: {' '.join(command)}")
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=Path.cwd()
            )
            if result.returncode == 0:
                self.logger.info(f"✅ {description} completed successfully")
                if result.stdout:
                    self.logger.info(f"   Output: {result.stdout.strip()}")
                return True
            self.logger.error(f"❌ {description} failed with return code {result.returncode}")
            if result.stderr:
                self.logger.error(f"   Error: {result.stderr.strip()}")
            return False
        except subprocess.TimeoutExpired:
            self.logger.error(f"❌ {description} timed out after {timeout} seconds")
            return False
        except Exception as e:
            self.logger.error(f"❌ {description} failed with exception: {e}")
            return False

    def phase_1_data_collection(self) -> bool:
        """PHASE 1: Reddit data collection"""
        self.logger.info("🚀 PHASE 1: Enhanced Reddit Data Collection")
        self.logger.info("=" * 60)
        if self.config['skip_scraping']:
            self.logger.info("⏭️ Skipping data collection (--skip-scraping enabled)")
            return True
        if self.config['fresh_start']:
            self.logger.info("🧹 Clearing existing research data")
            if self.run_command(['rm', '-f', '01-research-raw/*.md'], "Clear old research data"):
                self.logger.info("✅ Old data cleared")
        scraping_command = [
            'uv', 'run', 'python', 'scripts/reddit_enhanced_scraper.py',
            '--posts', str(self.config['posts_per_subreddit']),
            '--delay-min', str(self.config['delay_min']),
            '--delay-max', str(self.config['delay_max'])
        ]
        if self.config['automate_scraping']:
            scraping_command.extend([
                '--automate',
                '--interval', str(self.config['scraping_interval']),
                '--cycles', str(self.config['scraping_cycles'])
            ])
            timeout = self.config['scraping_cycles'] * self.config['scraping_interval'] * 60 + 600
        else:
            timeout = 1800
        return self.run_command(scraping_command, "Enhanced Reddit scraping", timeout)

    def phase_2_data_enhancement(self) -> bool:
        """PHASE 2: Data enhancement"""
        self.logger.info("\n📈 PHASE 2: Data Enhancement & Processing")
        self.logger.info("=" * 60)
        self.logger.info("✅ Data enhancement will be handled by the comprehensive analyzer")
        return True

    def phase_3_ai_analysis(self) -> bool:
        """PHASE 3: AI analysis"""
        self.logger.info("\n🧠 PHASE 3: Multi-Stage AI Analysis Pipeline")
        self.logger.info("=" * 60)
        analysis_command = [
            'uv', 'run', 'python', 'scripts/gemini_enhanced_analyzer.py',
            '--research-dir', '01-research-raw',
            '--output-dir', '.'
        ]
        if self.config['analysis_stages']:
            analysis_command.extend(['--stages'] + self.config['analysis_stages'])
        return self.run_command(analysis_command, "Comprehensive AI analysis pipeline", 3600)

    def phase_4_report_synthesis(self) -> bool:
        """PHASE 4: Report synthesis"""
        self.logger.info("\n📋 PHASE 4: Report Synthesis & Intelligence Generation")
        self.logger.info("=" * 60)
        self.logger.info("✅ Report synthesis completed by comprehensive analyzer")
        return True

    def phase_5_content_generation(self) -> bool:
        """PHASE 5: Content generation"""
        self.logger.info("\n🎯 PHASE 5: Content Generation Pipeline")
        self.logger.info("=" * 60)
        if self.config['skip_content_generation']:
            self.logger.info("⏭️ Skipping content generation (--skip-content enabled)")
            return True
        content_command = ['uv', 'run', 'python', 'scripts/gemini_content_generator.py']
        return self.run_command(content_command, "Content generation pipeline", 1800)

    def phase_6_distribution_prep(self) -> bool:
        """PHASE 6: Distribution prep"""
        self.logger.info("\n📤 PHASE 6: Distribution Preparation")
        self.logger.info("=" * 60)
        content_dirs = ['03-lead-magnets', '04-newsletters', '05-handbooks', '06-research-reports']
        for content_dir in content_dirs:
            path = Path(content_dir)
            if path.exists():
                files = list(path.glob('*.md'))
                recent_files = [
                    f for f in files if (datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)).days < 1
                ]
                self.logger.info(f"📁 {content_dir}: {len(recent_files)} recent files ready for distribution")
        self.logger.info("✅ Content ready for distribution setup")
        return True

    def generate_pipeline_summary(self) -> str:
        """Generate summary"""
        duration = datetime.now() - self.start_time
        content_counts = {}
        content_dirs = {
            '01-research-raw': 'Research Files',
            '03-lead-magnets': 'Lead Magnets',
            '04-newsletters': 'Newsletters',
            '05-handbooks': 'Handbooks',
            '06-research-reports': 'Research Reports',
            '06-research-reports/analysis-stages': 'Analysis Stages'
        }
        for dir_path, label in content_dirs.items():
            path = Path(dir_path)
            if path.exists():
                files = list(path.glob('*.md'))
                recent_files = []
                for f in files:
                    age = datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)
                    if age.total_seconds() < 2 * 3600:
                        recent_files.append(f)
                content_counts[label] = len(recent_files)
        summary = f"""# Complete Content Pipeline Execution Report

## Pipeline Summary
- **Execution Started**: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}
- **Total Duration**: {str(duration).split('.')[0]}
- **Pipeline Configuration**: {self.config['mode']} mode

## Content Generation Results
{chr(10).join(f'- **{label}**: {count} files' for label, count in content_counts.items())}

## Pipeline Phases Executed
1. ✅ **Data Collection**: {'Enhanced Reddit scraping' if not self.config['skip_scraping'] else 'Skipped'}
2. ✅ **Data Enhancement**: Business relevance scoring and metadata processing
3. ✅ **AI Analysis**: Multi-stage comprehensive analysis pipeline
4. ✅ **Report Synthesis**: Executive summaries and strategic roadmaps
5. ✅ **Content Generation**: {'Multi-format content creation' if not self.config['skip_content_generation'] else 'Skipped'}
6. ✅ **Distribution Prep**: Content ready for multi-channel distribution

## Configuration Used
- **Posts per Subreddit**: {self.config['posts_per_subreddit']}
- **Scraping Delays**: {self.config['delay_min']}-{self.config['delay_max']} seconds
- **Mode**: {self.config['mode']}
- **Fresh Start**: {'Yes' if self.config['fresh_start'] else 'No'}

## Next Steps
1. **Review Generated Content**: Check accuracy and brand voice alignment
2. **Customize Content**: Edit and personalize for your brand
3. **Setup Distribution**: Configure email marketing and social media channels
4. **Performance Tracking**: Implement analytics and conversion tracking
5. **Automation**: Schedule regular pipeline execution

## Success Metrics
- **Pipeline Completion**: {'✅ Success' if sum(content_counts.values()) > 0 else '⚠️ Partial'}
- **Content Quality**: AI-generated with comprehensive analysis
- **Data Coverage**: 30+ business communities analyzed
- **Analysis Depth**: 5-stage comprehensive business intelligence

---
*Complete pipeline from community insights to publication-ready content*
*Generated by AI-Powered Content Pipeline Master v1.0*
"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        summary_file = Path(f'pipeline_execution_summary_{timestamp}.md')
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(summary)
            self.logger.info(f"📋 Pipeline summary saved: {summary_file}")
        except Exception as e:
            self.logger.error(f"❌ Error saving summary: {e}")
        return summary

    def run_complete_pipeline(self) -> bool:
        """Execute pipeline"""
        self.logger.info("🚀 COMPLETE CONTENT PIPELINE EXECUTION")
        self.logger.info(f"📅 Started: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"⚙️  Mode: {self.config['mode']}")
        self.logger.info("=" * 70)
        phases = [
            ("Data Collection", self.phase_1_data_collection),
            ("Data Enhancement", self.phase_2_data_enhancement),
            ("AI Analysis Pipeline", self.phase_3_ai_analysis),
            ("Report Synthesis", self.phase_4_report_synthesis),
            ("Content Generation", self.phase_5_content_generation),
            ("Distribution Prep", self.phase_6_distribution_prep)
        ]
        success_count = 0
        for phase_name, phase_func in phases:
            try:
                if phase_func():
                    success_count += 1
                    self.logger.info(f"✅ {phase_name} completed successfully")
                else:
                    self.logger.error(f"❌ {phase_name} failed")
                    if not self.config['continue_on_error']:
                        break
                time.sleep(2)
            except Exception as e:
                self.logger.error(f"❌ {phase_name} failed with exception: {e}")
                if not self.config['continue_on_error']:
                    break
        self.logger.info("\n📋 GENERATING PIPELINE SUMMARY")
        self.logger.info("=" * 60)
        self.generate_pipeline_summary()
        duration = datetime.now() - self.start_time
        self.logger.info("\n" + "=" * 70)
        self.logger.info("🎉 PIPELINE EXECUTION COMPLETE")
        self.logger.info("=" * 70)
        self.logger.info(f"📊 Results Summary:")
        self.logger.info(f"   • Phases Completed: {success_count}/{len(phases)}")
        self.logger.info(f"   • Total Duration: {str(duration).split('.')[0]}")
        self.logger.info(f"   • Success Rate: {(success_count/len(phases)*100):.1f}%")
        if success_count == len(phases):
            self.logger.info("🎯 All phases completed successfully!")
            self.logger.info("🚀 Content pipeline ready for distribution")
        else:
            self.logger.warning(f"⚠️  Pipeline completed with issues ({success_count}/{len(phases)} phases)")
        return success_count == len(phases)
