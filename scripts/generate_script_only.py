#!/usr/bin/env python3
"""
Generate a 10-minute, 4-speaker educational script using Open Notebook's
Transformations with Gemini 2.5 Pro, selecting the topic automatically from
your repo (most content). Saves to 11-media-content/<EpisodeName>-script.md
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

import requests


API = os.getenv("OPEN_NOTEBOOK_API", "http://127.0.0.1:5055")
PASSWORD = os.getenv("OPEN_NOTEBOOK_PASSWORD")


def _headers() -> Dict[str, str]:
    h = {"Content-Type": "application/json"}
    if PASSWORD:
        h["Authorization"] = f"Bearer {PASSWORD}"
    return h


def _get(url: str):
    r = requests.get(url, headers=_headers())
    r.raise_for_status()
    return r.json()


def _post(url: str, payload: Dict[str, Any]):
    r = requests.post(url, json=payload, headers=_headers())
    r.raise_for_status()
    return r.json()


def ensure_model(name: str, provider: str, model_type: str) -> str:
    models = _get(f"{API}/api/models")
    for m in models:
        if m["name"] == name and m["provider"] == provider and m["type"] == model_type:
            return m["id"]
    created = _post(f"{API}/api/models", {"name": name, "provider": provider, "type": model_type})
    return created["id"]


def iter_md_files(base: Path, rel: str) -> List[Path]:
    root = base / rel
    if not root.exists():
        return []
    return [p for p in root.rglob("*.md") if p.is_file()]


TARGET_DIRS = [
    "02-categorized-research",
    "06-research-reports",
    "07-video-scripts",
    "11-media-content",
    "10-content-output",
    "08-case-studies",
]


def count_words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def derive_title_from_md(path: Path) -> str:
    try:
        txt = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""
    m = re.search(r"^#\s+(.+)$", txt, re.M)
    if m:
        return m.group(1).strip()
    return path.stem.replace("-", " ").replace("_", " ").title()


def choose_topic_and_content(project_root: Path, max_chars: int = 6000) -> Tuple[str, str]:
    folder_stats = []
    for rel in TARGET_DIRS:
        files = iter_md_files(project_root, rel)
        file_stats = []
        total_words = 0
        for fp in files:
            try:
                txt = fp.read_text(encoding="utf-8", errors="ignore")
                w = count_words(txt)
                total_words += w
                file_stats.append((fp, w))
            except Exception:
                pass
        if total_words > 0:
            file_stats.sort(key=lambda t: t[1], reverse=True)
            folder_stats.append((rel, total_words, file_stats))
    if not folder_stats:
        raise RuntimeError("No markdown content found in target folders")
    folder_stats.sort(key=lambda t: t[1], reverse=True)
    _, _, best_files = folder_stats[0]
    top_file = best_files[0][0]
    title = derive_title_from_md(top_file) or "Educational Topic"
    combined = []
    total_chars = 0
    for fp, _ in best_files[:8]:
        if total_chars >= max_chars:
            break
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        excerpt = raw[: max_chars - total_chars]
        combined.append(f"\n\n# Source: {fp.name}\n\n{excerpt}\n")
        total_chars += len(excerpt)
    episode_content = "\n".join(combined)
    return title, episode_content


SCRIPT_PROMPT = """
You are an expert educational scriptwriter. Create a 10-minute, engaging, multi-speaker script for a video with 4 speakers based on the provided source content.

Requirements:
- 4 distinct speakers with consistent personas (Host, Expert, Analyst, Skeptic).
- Clear structure with sections (Intro, Core Concepts, Practical Example, Pitfalls, Summary).
- Engaging, educational tone; short sentences; minimal filler.
- Explicit speaker labels like: HOST:, EXPERT:, ANALYST:, SKEPTIC:
- Target duration ~10 minutes when spoken.
- End with 3 key takeaways.

Return only the script. Do not include analysis of the prompt.
"""


def ensure_transformation(name: str, title: str, description: str, prompt: str) -> str:
    # list transformations
    arr = _get(f"{API}/api/transformations")
    for t in arr:
        if t.get("name") == name:
            return t["id"]
    created = _post(
        f"{API}/api/transformations",
        {
            "name": name,
            "title": title,
            "description": description,
            "prompt": prompt,
            "apply_default": False,
        },
    )
    return created["id"]


def execute_transformation(transformation_id: str, input_text: str, model_id: str) -> str:
    res = _post(
        f"{API}/api/transformations/execute",
        {
            "transformation_id": transformation_id,
            "input_text": input_text,
            "model_id": model_id,
        },
    )
    return res.get("output_text", "") or res.get("result", "") or ""


def main():
    project_root = Path.cwd()
    title, content = choose_topic_and_content(project_root)
    model_id = ensure_model("gemini-2.5-pro", provider="google", model_type="language")
    tf_id = ensure_transformation(
        name="educational_4speaker_script",
        title="Educational 4-Speaker Script",
        description="Generates a 10-minute, 4-speaker educational script from content",
        prompt=SCRIPT_PROMPT,
    )
    script = execute_transformation(tf_id, input_text=content, model_id=model_id)
    out_dir = Path("11-media-content")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{title.replace('/', '-').strip()}-script.md"
    out.write_text(script or "(Empty)", encoding="utf-8")
    print("Script saved:", out)


if __name__ == "__main__":
    main()

