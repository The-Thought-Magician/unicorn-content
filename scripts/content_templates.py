#!/usr/bin/env python3
"""Content templates and formatting utilities"""

from datetime import datetime
from pathlib import Path
from typing import Dict


class ContentTemplates:
    """Loads prompt templates from 02-content-templates"""

    def __init__(self, template_dir: str = "02-content-templates"):
        self.template_dir = Path(template_dir)
        self.files = {
            "analysis": "research-deep-dive.md",
            "lead_magnet": "lead-magnet-prompts.md",
            "newsletter": "newsletter-prompts.md",
        }

    def _load_template(self, kind: str) -> str:
        file_name = self.files.get(kind)
        if not file_name:
            return ""
        path = self.template_dir / file_name
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            # Minimal fallback so pipeline keeps working
            if kind == "analysis":
                return (
                    "Analyze this Reddit business data for market opportunities:\n\n{data}\n\n"
                    "Provide trends, opportunities, pain points, and solutions with evidence."
                )
            if kind == "lead_magnet":
                return (
                    "Create a comprehensive lead magnet.\n\nTitle: {title}\n\nContext:\n{data}\n\n"
                    "Include: intro, framework, implementation guide, and resources."
                )
            if kind == "newsletter":
                return (
                    "Create a weekly newsletter from these discussions:\n\n{data}\n\n"
                    "Include: subject lines, opening hook, feature, insights, spotlight, and actions."
                )
            return ""

    @staticmethod
    def _has_token(template: str, key: str) -> bool:
        k = {key, key.lower(), key.upper()}
        patterns = []
        for kk in k:
            patterns.extend([
                f"{{{kk}}}", f"{{{{{kk}}}}}", f"<<{kk}>>", f"[[{kk}]]", f"%{kk}%", f"${kk}$",
            ])
        return any(p in template for p in patterns)

    @staticmethod
    def _render(template: str, mapping: Dict[str, str]) -> str:
        if not template:
            return ""
        out = template
        for key, val in mapping.items():
            keys = {key, key.lower(), key.upper()}
            for kk in keys:
                for pat in (
                    f"{{{kk}}}", f"{{{{{kk}}}}}", f"<<{kk}>>", f"[[{kk}]]", f"%{kk}%", f"${kk}$",
                ):
                    out = out.replace(pat, val)
        return out

    def get_analysis_prompt(self, data: str) -> str:
        template = self._load_template("analysis")
        rendered = self._render(template, {"data": data, "RESEARCH_DATA": data})
        tokens_present = any(self._has_token(template, k) for k in ("data", "RESEARCH_DATA"))
        if not tokens_present:
            rendered = f"{rendered}\n\n---\nContext\n\n{data}"
        return rendered

    def get_lead_magnet_prompt(self, data: str, title: str) -> str:
        template = self._load_template("lead_magnet")
        rendered = self._render(
            template,
            {
                "data": data,
                "RESEARCH_DATA": data,
                "title": title,
                "TITLE": title,
            },
        )
        append_parts = []
        title_present = any(self._has_token(template, k) for k in ("title", "TITLE"))
        data_present = any(self._has_token(template, k) for k in ("data", "RESEARCH_DATA"))
        if not title_present:
            append_parts.append(f"Title: {title}")
        if not data_present:
            append_parts.append(f"Context\n\n{data}")
        if append_parts:
            rendered = f"{rendered}\n\n---\n" + "\n\n".join(append_parts)
        return rendered

    def get_newsletter_prompt(self, data: str) -> str:
        template = self._load_template("newsletter")
        rendered = self._render(template, {"data": data, "RESEARCH_DATA": data})
        tokens_present = any(self._has_token(template, k) for k in ("data", "RESEARCH_DATA"))
        if not tokens_present:
            rendered = f"{rendered}\n\n---\nSource Discussions\n\n{data}"
        return rendered


class ContentFormatter:
    @staticmethod
    def format_lead_magnet(title: str, content: str, source_summary: str) -> str:
        """Format lead magnet output"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return f"""# Lead Magnet: {title}

**Generated**: {timestamp}
**Source**: Reddit business community discussions
**Target Audience**: Small business owners and entrepreneurs

---

{content}

---

## Source Research Summary
{source_summary}

*This lead magnet was generated using Gemini AI based on real community problems and discussions.*
"""

    @staticmethod
    def format_newsletter(content: str, source_count: int) -> str:
        """Format newsletter output"""
        timestamp = datetime.now().strftime('%Y-%m-%d')

        return f"""# Weekly Business Newsletter - {timestamp}

**Generated**: {timestamp}
**Source Data**: {source_count} community discussions
**Focus**: Business insights and market opportunities

---

{content}

---

*This newsletter was curated from real business community discussions and enhanced with AI analysis.*
"""

    @staticmethod
    def format_analysis(content: str, file_count: int, total_engagement: int) -> str:
        """Format analysis output"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return f"""# Gemini Market Analysis Report - {timestamp}

**Generated**: {timestamp}
**Data Sources**: {file_count} research files
**Total Community Engagement**: {total_engagement} interactions
**Analysis Focus**: Market opportunities and business trends

---

{content}

---

*This analysis was generated using Gemini AI to transform community insights into actionable business intelligence.*
"""