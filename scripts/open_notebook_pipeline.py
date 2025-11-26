"""
Open Notebook automation pipeline (Gemini-only setup)

What it does:
- Ensures Gemini models exist and sets them as defaults (LLM, embeddings, TTS)
- Creates notebooks mapped to your repo folders
- Ingests Markdown files as text sources (with embeddings)
- Optionally triggers podcast generation using Gemini profiles

Env:
- OPEN_NOTEBOOK_API (default http://127.0.0.1:5055)
- OPEN_NOTEBOOK_PASSWORD (optional, adds Bearer auth)
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests


API = os.getenv("OPEN_NOTEBOOK_API", "http://127.0.0.1:5055")
PASSWORD = os.getenv("OPEN_NOTEBOOK_PASSWORD")


def _headers() -> Dict[str, str]:
    h = {"Content-Type": "application/json"}
    if PASSWORD:
        h["Authorization"] = f"Bearer {PASSWORD}"
    return h


def _get(url: str, **kwargs):
    r = requests.get(url, headers=_headers(), **kwargs)
    r.raise_for_status()
    return r.json()


def _post(url: str, json: Dict[str, Any], **kwargs):
    r = requests.post(url, json=json, headers=_headers(), **kwargs)
    r.raise_for_status()
    return r.json()


def _put(url: str, json: Dict[str, Any], **kwargs):
    r = requests.put(url, json=json, headers=_headers(), **kwargs)
    r.raise_for_status()
    return r.json()


# --- Models ---

def ensure_model(name: str, provider: str, model_type: str) -> str:
    """Create model if missing. Returns model id."""
    models = _get(f"{API}/api/models")
    for m in models:
        if m["name"] == name and m["provider"] == provider and m["type"] == model_type:
            return m["id"]
    created = _post(f"{API}/api/models", json={"name": name, "provider": provider, "type": model_type})
    return created["id"]


def set_default_models(chat_id: str, embed_id: str, tts_id: Optional[str] = None, tools_id: Optional[str] = None, large_ctx_id: Optional[str] = None):
    payload: Dict[str, Any] = {
        "default_chat_model": chat_id,
        "default_transformation_model": chat_id,
        "default_embedding_model": embed_id,
    }
    if tts_id:
        payload["default_text_to_speech_model"] = tts_id
    if tools_id:
        payload["default_tools_model"] = tools_id
    if large_ctx_id:
        payload["large_context_model"] = large_ctx_id
    _put(f"{API}/api/models/defaults", json=payload)


# --- Notebooks ---

def ensure_notebook(name: str, description: str = "") -> str:
    nbs = _get(f"{API}/api/notebooks")
    for nb in nbs:
        if nb["name"] == name:
            return nb["id"]
    created = _post(f"{API}/api/notebooks", json={"name": name, "description": description})
    return created["id"]


def ingest_markdown_dir(notebook_id: str, directory: Path):
    if not directory.exists():
        return
    for fp in sorted(directory.glob("*.md")):
        try:
            content = fp.read_text(encoding="utf-8")
            _post(
                f"{API}/api/sources",
                json={
                    "notebook_id": notebook_id,
                    "type": "text",
                    "title": fp.stem,
                    "content": content,
                    "embed": True,
                },
            )
        except Exception as e:
            print(f"Failed to ingest {fp}: {e}")


# --- Podcast profiles ---

def ensure_speaker_profile(name: str) -> str:
    profiles = _get(f"{API}/api/speaker-profiles")
    for p in profiles:
        if p["name"] == name:
            return p["id"]
    created = _post(
        f"{API}/api/speaker-profiles",
        json={
            "name": name,
            "description": "3 speakers using Google TTS (Gemini)",
            "tts_provider": "google",
            "tts_model": "gemini-2.5-flash-preview-tts",
            "speakers": [
                {"name": "Analyst", "voice_id": "en-US-Standard-A", "backstory": "Market analyst", "personality": "Analytical"},
                {"name": "Strategist", "voice_id": "en-US-Standard-B", "backstory": "Strategy lead", "personality": "Strategic"},
                {"name": "Operator", "voice_id": "en-US-Standard-C", "backstory": "Ops specialist", "personality": "Pragmatic"},
            ],
        },
    )
    return created["id"]


def ensure_episode_profile(name: str, speaker_config: str) -> str:
    eps = _get(f"{API}/api/episode-profiles")
    for e in eps:
        if e["name"] == name:
            return e["id"]
    created = _post(
        f"{API}/api/episode-profiles",
        json={
            "name": name,
            "description": "Business panel using Gemini for outline/transcript",
            "speaker_config": speaker_config,
            "outline_provider": "google",
            "outline_model": "gemini-2.0-flash",
            "transcript_provider": "google",
            "transcript_model": "gemini-2.0-flash",
            "default_briefing": "Analyze content from a business perspective. Highlight market context, opportunities, risks, and actionable recommendations.",
            "num_segments": 6,
        },
    )
    return created["id"]


def trigger_podcast(episode_profile: str, speaker_profile: str, episode_name: str, notebook_id: Optional[str] = None, content: Optional[str] = None) -> Dict[str, Any]:
    assert notebook_id or content, "Provide notebook_id or content"
    return _post(
        f"{API}/api/podcasts/generate",
        json={
            "episode_profile": episode_profile,
            "speaker_profile": speaker_profile,
            "episode_name": episode_name,
            "notebook_id": notebook_id,
            "content": content,
        },
    )


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Open Notebook Gemini pipeline")
    parser.add_argument("--topic", help="Optional episode topic title")
    parser.add_argument("--content", help="Optional content text for episode generation")
    parser.add_argument("--skip_ingest", action="store_true", help="Skip ingesting repository content")
    parser.add_argument("--no_podcast", action="store_true", help="Do not trigger a podcast job")
    args = parser.parse_args()

    # 1) Ensure Gemini models and defaults
    chat_model_id = ensure_model("gemini-2.5-pro", provider="google", model_type="language")
    embed_model_id = ensure_model("text-embedding-004", provider="google", model_type="embedding")
    tts_model_id = ensure_model("gemini-2.5-flash-preview-tts", provider="google", model_type="text_to_speech")

    set_default_models(chat_id=chat_model_id, embed_id=embed_model_id, tts_id=tts_model_id, large_ctx_id=chat_model_id)

    # 2) Notebooks
    nb_research = ensure_notebook("Research", "01/02/06/07 folders")
    nb_case = ensure_notebook("Case Studies", "08-case-studies")
    nb_marketing = ensure_notebook("Marketing", "03/04/05/10/10-user-stories")
    nb_media = ensure_notebook("Media", "video/audio/infographics")

    if not args.skip_ingest:
        root = Path("/home/chiranjeet/dev/unicorn-content")
        for nb_id, rels in [
            (nb_research, ["01-research-raw", "02-categorized-research", "06-research-reports", "07-academic-validated"]),
            (nb_case, ["08-case-studies"]),
            (nb_marketing, ["03-lead-magnets", "04-newsletters", "05-handbooks", "10-content-output", "10-user-stories"]),
            (nb_media, ["07-video-scripts", "08-audio-scripts", "09-infographics", "11-media-content"]),
        ]:
            for rel in rels:
                ingest_markdown_dir(nb_id, root / rel)

    # 3) Podcast profiles and example job
    sp_name = "google_business_panel"
    ep_name = "business_analysis_gemini"
    ensure_speaker_profile(sp_name)
    ensure_episode_profile(ep_name, speaker_config=sp_name)

    if not args.no_podcast:
        # If content provided, use it directly; else use Case Studies notebook context
        episode_name = args.topic or "Weekly BI Roundup"
        job = trigger_podcast(
            ep_name,
            sp_name,
            episode_name=episode_name,
            notebook_id=None if args.content else nb_case,
            content=args.content,
        )
        print("Submitted podcast job:", job)


if __name__ == "__main__":
    main()
