# Open Notebook Integration Guide for Unicorn Content

## 🎯 Executive Summary

This guide shows exactly how to wire Unicorn Content into Open Notebook (open-source NotebookLM alternative) and automate content ingestion and podcast generation with Gemini-only credentials. It corrects earlier inaccuracies and provides a production-ready pipeline you can run from scripts.

## 📊 Capabilities Snapshot

- 🔒 Self‑hosted privacy: your data stays on your infra
- 🎙️ Podcasts: 1–4 speakers (NotebookLM is limited to 2)
- 🤖 Multi‑provider: OpenAI, Anthropic, Google (Gemini), Ollama, etc.
- 🧩 Sources: PDFs, Office docs, audio/video, URLs, Markdown
- 🔌 REST API: full CRUD for notebooks, sources, models, profiles, podcasts
- 💵 Cost control: use Gemini only; add others later if needed

## 🏗️ Architecture Overview

```
Streamlit UI (8502)  ──► Open Notebook API (5055, FastAPI) ──► SurrealDB
                                        │
                                        ├─ Models (Gemini LLM, Embeddings, TTS)
                                        └─ Background jobs (podcast generation)
```

Core objects:
- Sources: your content (text/link/upload) + optional embeddings/insights
- Notes: human or AI-generated notes tied to notebooks
- Models: provider/name/type registry with defaults
- Episode Profiles + Speaker Profiles: podcast presets
- Podcasts: background job that outputs MP3 + transcript + outline

## 🚀 Install and Configure (Gemini‑only)

Use the single‑container image (includes DB, API, worker, UI):

```yaml
# docker-compose.single.yml
services:
  open_notebook_single:
    image: lfnovo/open_notebook:latest-single
    ports:
      - "8502:8502"   # UI
      - "5055:5055"   # API
    environment:
      - GOOGLE_API_KEY=your_gemini_key     # Gemini API key
      # Optional password to protect UI + API with Bearer token
      - OPEN_NOTEBOOK_PASSWORD=your_password
      # Optional: concurrency tuning for TTS
      - TTS_BATCH_SIZE=4                   # good default for Google
    volumes:
      - ./notebook_data:/app/data          # app data (uploads, podcasts, etc.)
      - ./surreal_single_data:/mydata      # DB files
    restart: always
```

Start it:

```bash
docker compose -f docker-compose.single.yml up -d
```

Access:
- UI: http://localhost:8502
- API: http://localhost:5055 (docs at /docs)

Notes:
- Use `GOOGLE_API_KEY` for Gemini. The UI also detects `GEMINI_API_KEY`, but the backend integrations (langchain-google-genai) expect `GOOGLE_API_KEY`.
- The single image already runs SurrealDB; no DB env is required beyond the mounted volumes above.

## 🔧 Correct API Usage (fixes from previous draft)

Endpoints are under `/api`, and payloads use specific field names:

- Create notebook: `POST /api/notebooks` with `{ name, description }`
- Create source: `POST /api/sources` with:
  - `type`: one of `text`, `link`, `upload`
  - `notebook_id`: target notebook ID
  - for `text`: `content` (string) and optional `title`
  - for `link`: `url`
  - for `upload`: `file_path` inside the container plus optional `delete_source`
- Generate podcast: `POST /api/podcasts/generate` with `{ episode_profile, speaker_profile, episode_name, content | notebook_id }`

Authentication:
- If you set `OPEN_NOTEBOOK_PASSWORD`, include header `Authorization: Bearer <password>`.

## 📥 Ingest Your Repository Content

You have these folders:
- 01/02/06/07 research, 08-case-studies, 07-video-scripts, 08-audio-scripts, 09-infographics, 10-content-output, 10-user-stories, 11-media-content

Recommended notebook mapping:
- Research: 01-research-raw, 02-categorized-research, 06-research-reports, 07-academic-validated
- Case Studies: 08-case-studies
- Marketing: 03-lead-magnets, 04-newsletters, 05-handbooks, 10-content-output, 10-user-stories
- Media: 07-video-scripts, 08-audio-scripts, 09-infographics, 11-media-content

Two safe ingestion patterns:
- Text push (simple): read Markdown and send as `type="text"` with `content`. No file mounting needed.
- File reference (advanced): mount your repo into the container and send `type="upload"` with `file_path` (path must be visible inside the container).

Example docker-compose mount to enable uploads by path:

```yaml
    volumes:
      - ./notebook_data:/app/data
      - ./surreal_single_data:/mydata
      - /home/chiranjeet/dev/unicorn-content:/imports:ro   # host repo mounted read-only
```

Then post `file_path: "/imports/08-case-studies/foo.md"` with `type: "upload"`.

## 🧪 Minimal, Correct Integration Script

This version uses the right endpoints and shapes and works with just `GOOGLE_API_KEY`.

```python
# integration_script.py
import os
import requests
from pathlib import Path

API = os.getenv("OPEN_NOTEBOOK_API", "http://127.0.0.1:5055")
PASSWORD = os.getenv("OPEN_NOTEBOOK_PASSWORD")

def _headers():
    h = {"Content-Type": "application/json"}
    if PASSWORD:
        h["Authorization"] = f"Bearer {PASSWORD}"
    return h

def create_notebook(name: str, description: str = "") -> dict:
    r = requests.post(f"{API}/api/notebooks", json={"name": name, "description": description}, headers=_headers())
    r.raise_for_status()
    return r.json()

def create_source_text(notebook_id: str, title: str, content: str, embed: bool = True) -> dict:
    payload = {
        "notebook_id": notebook_id,
        "type": "text",
        "title": title,
        "content": content,
        "embed": embed,
    }
    r = requests.post(f"{API}/api/sources", json=payload, headers=_headers())
    r.raise_for_status()
    return r.json()

def generate_podcast(episode_profile: str, speaker_profile: str, episode_name: str, *, content: str | None = None, notebook_id: str | None = None) -> dict:
    assert content or notebook_id, "Provide content or notebook_id"
    payload = {
        "episode_profile": episode_profile,
        "speaker_profile": speaker_profile,
        "episode_name": episode_name,
        "content": content,
        "notebook_id": notebook_id,
    }
    r = requests.post(f"{API}/api/podcasts/generate", json=payload, headers=_headers())
    r.raise_for_status()
    return r.json()

if __name__ == "__main__":
    nb = create_notebook("Business Intelligence Research", "BI from Unicorn Content")
    nb_id = nb["id"]

    # Example: ingest all case study markdown as text sources
    case_dir = Path("/home/chiranjeet/dev/unicorn-content/08-case-studies")
    for fp in sorted(case_dir.glob("*.md")):
        create_source_text(nb_id, title=fp.stem, content=fp.read_text(encoding="utf-8"))

    print("Ingestion complete.")
```

## 🎙️ Podcast Profiles (Gemini‑only)

You need two objects:
- Speaker Profile: voices + provider/model for TTS
- Episode Profile: which LLM to use for outline/transcript and default briefing

Create a Gemini speaker profile (Google TTS):

```bash
curl -sS -X POST "$API/api/speaker-profiles" \
  -H "Content-Type: application/json" \
  ${OPEN_NOTEBOOK_PASSWORD:+-H "Authorization: Bearer $OPEN_NOTEBOOK_PASSWORD"} \
  -d '{
    "name": "google_business_panel",
    "description": "3 speakers using Google TTS (Gemini)",
    "tts_provider": "google",
    "tts_model": "gemini-2.5-flash-preview-tts",
    "speakers": [
      {"name": "Analyst",   "voice_id": "en-US-Standard-A", "backstory": "Market analyst",    "personality": "Analytical"},
      {"name": "Strategist", "voice_id": "en-US-Standard-B", "backstory": "Strategy lead",    "personality": "Strategic"},
      {"name": "Operator",   "voice_id": "en-US-Standard-C", "backstory": "Ops specialist",   "personality": "Pragmatic"}
    ]
  }'
```

Create an episode profile that uses Gemini for LLM work:

```bash
curl -sS -X POST "$API/api/episode-profiles" \
  -H "Content-Type: application/json" \
  ${OPEN_NOTEBOOK_PASSWORD:+-H "Authorization: Bearer $OPEN_NOTEBOOK_PASSWORD"} \
  -d '{
    "name": "business_analysis_gemini",
    "description": "Business panel using Gemini for outline/transcript",
    "speaker_config": "google_business_panel",
    "outline_provider": "google",
    "outline_model": "gemini-2.5-pro",
    "transcript_provider": "google",
    "transcript_model": "gemini-2.5-pro",
    "default_briefing": "Analyze content from a business perspective. Highlight market context, opportunities, risks, and actionable recommendations.",
    "num_segments": 6
  }'
```

Generate a podcast from a notebook or raw text:

```bash
# From a notebook (API fetches context)
curl -sS -X POST "$API/api/podcasts/generate" \
  -H "Content-Type: application/json" \
  ${OPEN_NOTEBOOK_PASSWORD:+-H "Authorization: Bearer $OPEN_NOTEBOOK_PASSWORD"} \
  -d "{ \"episode_profile\": \"business_analysis_gemini\", \"speaker_profile\": \"google_business_panel\", \"episode_name\": \"Weekly BI Roundup\", \"notebook_id\": \"$NOTEBOOK_ID\" }"

# Or directly from text
curl -sS -X POST "$API/api/podcasts/generate" \
  -H "Content-Type: application/json" \
  ${OPEN_NOTEBOOK_PASSWORD:+-H "Authorization: Bearer $OPEN_NOTEBOOK_PASSWORD"} \
  -d "{ \"episode_profile\": \"business_analysis_gemini\", \"speaker_profile\": \"google_business_panel\", \"episode_name\": \"Market Opportunities Deep Dive\", \"content\": \"$(jq -Rs . < some_summary.md)\" }"
```

Tip: Google TTS concurrency is controlled by `TTS_BATCH_SIZE` (4 is a good starting point).

## 🔄 Automation Pipeline You Can Run

We ship a script that:
- Registers Gemini models and sets defaults (LLM, TTS, embeddings)
- Creates notebooks for your folders
- Ingests Markdown as text sources and embeds them
- Triggers podcast jobs using the Gemini speaker/episode profiles

See `scripts/open_notebook_pipeline.py` (added in this repo) for a ready‑to‑use example.

## ✅ Gemini Models To Use (current, practical picks)

- Text/Reasoning: `gemini-2.5-pro` (highest quality; use if available)
- Embeddings: `text-embedding-004` (high‑quality semantic search)
- Text‑to‑Speech: `gemini-2.5-flash-preview-tts` (good quality; preview models may change)

How to check availability with your key:

```bash
curl "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro?key=$GOOGLE_API_KEY"
curl "https://generativelanguage.googleapis.com/v1beta/models/text-embedding-004?key=$GOOGLE_API_KEY"
# For TTS, use model docs from AI Studio; preview models may rotate naming.
```

## 🛠️ Troubleshooting (accurate fixes)

Rate limits during podcast generation:
- Lower `TTS_BATCH_SIZE` (e.g., 2) and retry
- Space jobs a few minutes apart

Upload by path fails:
- Ensure the host folder is mounted into the container and `file_path` points inside the container (e.g., `/imports/...`).

401/403 on API calls:
- If `OPEN_NOTEBOOK_PASSWORD` is set, include `Authorization: Bearer <password>`

Large files timeout on embedding:
- Ingest as `type: text` in smaller chunks, or embed later via `/api/embed`

## 📈 Suggested KPIs

- Daily ingestion completed
- Embedding success rate
- Podcast jobs submitted vs. completed
- Average episode generation time

**Ready to get started?** Start the single-container, run the integration script, then switch to the automation pipeline.
