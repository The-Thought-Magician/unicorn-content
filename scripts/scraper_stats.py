#!/usr/bin/env python3
"""
Scraping Statistics and Monitoring
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List
from pathlib import Path


@dataclass
class ScrapingStats:
    total_posts: int = 0
    successful_posts: int = 0
    failed_requests: int = 0
    banned_subreddits: List[str] = None
    start_time: datetime = None
    
    def __post_init__(self):
        if self.banned_subreddits is None:
            self.banned_subreddits = []
        if self.start_time is None:
            self.start_time = datetime.now()


class StatsReporter:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        
    def generate_cycle_report(self, cycle: int, posts_collected: int, stats: ScrapingStats, banned_subreddits: set, target_subreddits: List[str]):
        """Generate report for each automation cycle"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / 'logs' / f'cycle_{cycle:03d}_{timestamp}.md'
        
        duration = datetime.now() - stats.start_time
        
        report_content = f"""# Automation Cycle {cycle} Report
        
## Execution Summary
- **Cycle**: {cycle}
- **Timestamp**: {timestamp}
- **Posts Collected**: {posts_collected}
- **Duration**: {str(duration).split('.')[0]}
- **Total Runtime**: {str(duration).split('.')[0]}

## Current Statistics
- **Total Posts Collected**: {stats.successful_posts}
- **Failed Requests**: {stats.failed_requests}
- **Banned Subreddits**: {len(stats.banned_subreddits)}

## Banned Subreddits
{chr(10).join(f'- r/{sub}' for sub in stats.banned_subreddits) if stats.banned_subreddits else '- None'}

## Success Rate
- **Request Success Rate**: {(stats.successful_posts / max(1, stats.successful_posts + stats.failed_requests)) * 100:.1f}%
- **Active Subreddits**: {len(target_subreddits) - len(banned_subreddits)}
- **Available Subreddits**: {len(target_subreddits)}

---
*Automated cycle report generated at {timestamp}*
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            return report_file
        except Exception as e:
            raise Exception(f"Error saving cycle report: {e}")
    
    def generate_final_stats_report(self, stats: ScrapingStats, banned_subreddits: set, target_subreddits: List[str], request_history: List):
        """Generate comprehensive final statistics report"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        report_file = self.output_dir / f'automation_stats_{timestamp}.md'
        
        duration = datetime.now() - stats.start_time
        
        report_content = f"""# Automated Scraping Final Report
        
## Overall Statistics
- **Total Runtime**: {str(duration).split('.')[0]}
- **Posts Successfully Collected**: {stats.successful_posts}
- **Failed Requests**: {stats.failed_requests}
- **Success Rate**: {(stats.successful_posts / max(1, stats.successful_posts + stats.failed_requests)) * 100:.1f}%

## Subreddit Performance
- **Total Subreddits Targeted**: {len(target_subreddits)}
- **Successfully Scraped**: {len(target_subreddits) - len(banned_subreddits)}
- **Banned/Rate Limited**: {len(banned_subreddits)}

### Banned Subreddits
{chr(10).join(f'- r/{sub}' for sub in stats.banned_subreddits) if stats.banned_subreddits else '- None'}

### Available Subreddits
{chr(10).join(f'- r/{sub}' for sub in target_subreddits if sub not in banned_subreddits)}

## Rate Limiting Analysis
- **Recent Request History**: {len(request_history)} requests
- **Average Request Interval**: {sum((req2['timestamp'] - req1['timestamp']).total_seconds() for req1, req2 in zip(request_history[:-1], request_history[1:])) / max(1, len(request_history) - 1):.1f}s

## Recommendations
1. **Ban Prevention**: {'✅ Working effectively' if len(banned_subreddits) < 5 else '⚠️ Consider longer delays'}
2. **Data Quality**: {'✅ Good coverage' if stats.successful_posts > 50 else '⚠️ Consider expanding subreddits'}
3. **Automation**: {'✅ Running smoothly' if stats.failed_requests < 10 else '⚠️ Check error handling'}

---
*Final automation report generated at {timestamp}*
"""
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            return report_file
        except Exception as e:
            raise Exception(f"Error saving final stats: {e}")