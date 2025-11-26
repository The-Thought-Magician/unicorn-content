#!/usr/bin/env python3
"""
Create a 10-minute educational video with 4 speakers from your repo content
using Open Notebook's API and Gemini models.

Steps:
1) Select topic automatically by scanning specified folders and picking the one
   with the most content (by total words in .md files). Build the episode content
   by concatenating the top files from that folder.
2) Ensure models and defaults (language=gemini-2.5-pro, embedding=text-embedding-004,
   tts=gemini-2.5-flash-preview-tts with fallback) and create 4-speaker & episode profiles.
3) Submit podcast generation job and poll until completion.
4) Generate a gradient background image (no external libs) and render MP4 with ffmpeg.

Env:
- OPEN_NOTEBOOK_API (default http://127.0.0.1:5055)
- OPEN_NOTEBOOK_PASSWORD (optional) -> Authorization: Bearer <password>
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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


def _post(url: str, payload: Dict[str, Any], **kwargs):
    r = requests.post(url, json=payload, headers=_headers(), **kwargs)
    r.raise_for_status()
    return r.json()


def _put(url: str, payload: Dict[str, Any], **kwargs):
    r = requests.put(url, json=payload, headers=_headers(), **kwargs)
    r.raise_for_status()
    return r.json()


# -------------------- Content discovery --------------------


TARGET_DIRS = [
    "02-categorized-research",
    "06-research-reports",
    "07-video-scripts",
    "11-media-content",
    "10-content-output",
    "08-case-studies",
]


def iter_md_files(base: Path, rel: str) -> List[Path]:
    root = base / rel
    if not root.exists():
        return []
    return [p for p in root.rglob("*.md") if p.is_file()]


def count_words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def choose_topic_and_content(project_root: Path, min_files: int = 6, max_chars: int = 6000) -> Tuple[str, str, List[Path]]:
    """Pick the folder with most .md content by total words and return a topic title,
    combined episode content (truncated), and the list of source files used.
    """
    folder_stats: List[Tuple[str, int, List[Tuple[Path, int]]]] = []
    for rel in TARGET_DIRS:
        files = iter_md_files(project_root, rel)
        file_stats: List[Tuple[Path, int]] = []
        total_words = 0
        for fp in files:
            try:
                txt = fp.read_text(encoding="utf-8", errors="ignore")
                w = count_words(txt)
                total_words += w
                file_stats.append((fp, w))
            except Exception:
                continue
        if total_words > 0:
            file_stats.sort(key=lambda t: t[1], reverse=True)
            folder_stats.append((rel, total_words, file_stats))

    if not folder_stats:
        raise RuntimeError("No markdown content found in target folders")

    # Pick folder with maximum total words
    folder_stats.sort(key=lambda t: t[1], reverse=True)
    best_rel, _, best_files = folder_stats[0]

    # Build topic title from the largest file's H1 or filename
    top_file = best_files[0][0]
    title = derive_title_from_md(top_file)
    if not title:
        title = f"Educational Guide: {best_rel.replace('-', ' ').title()}"

    # Combine content from top N files with char limit
    combined: List[str] = []
    used_files: List[Path] = []
    total_chars = 0
    for fp, _ in best_files[: max(min_files, 8)]:
        try:
            raw = fp.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if total_chars >= max_chars:
            break
        excerpt = raw[: max_chars - total_chars]
        combined.append(f"\n\n# Source: {fp.name}\n\n{excerpt}\n")
        used_files.append(fp)
        total_chars += len(excerpt)

    content = (
        "You are preparing a 10-minute educational podcast script."
        " Keep it engaging, clear, and structured for learning.\n\n"
        + "\n".join(combined)
    )
    return title, content, used_files


def derive_title_from_md(path: Path) -> str:
    try:
        txt = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""
    # Grab first H1
    m = re.search(r"^#\s+(.+)$", txt, re.M)
    if m:
        return m.group(1).strip()
    # Fallback to filename
    return path.stem.replace("-", " ").replace("_", " ").title()


# -------------------- Open Notebook API helpers --------------------


def ensure_model(name: str, provider: str, model_type: str) -> str:
    models = _get(f"{API}/api/models")
    for m in models:
        if m["name"] == name and m["provider"] == provider and m["type"] == model_type:
            return m["id"]
    created = _post(f"{API}/api/models", {"name": name, "provider": provider, "type": model_type})
    return created["id"]


def set_defaults(chat_id: str, embed_id: str, tts_id: Optional[str]) -> None:
    payload: Dict[str, Any] = {
        "default_chat_model": chat_id,
        "default_transformation_model": chat_id,
        "large_context_model": chat_id,
        "default_embedding_model": embed_id,
    }
    if tts_id:
        payload["default_text_to_speech_model"] = tts_id
    _put(f"{API}/api/models/defaults", payload)


def ensure_speaker_profile(name: str, tts_model: str) -> str:
    arr = _get(f"{API}/api/speaker-profiles")
    # Desired voices compatible with Gemini TTS
    voices = [
        {"name": "Host",    "voice_id": "achernar", "backstory": "Educator and facilitator", "personality": "Clear, engaging"},
        {"name": "Expert",   "voice_id": "alnilam",  "backstory": "Domain specialist",       "personality": "Insightful, precise"},
        {"name": "Analyst",  "voice_id": "gacrux",   "backstory": "Research analyst",        "personality": "Analytical, structured"},
        {"name": "Skeptic",  "voice_id": "schedar",  "backstory": "Critical thinker",        "personality": "Questioning, thorough"},
    ]
    for p in arr:
        if p["name"] == name:
            # Update in place to ensure voice/model compatibility
            _put(
                f"{API}/api/speaker-profiles/{p['id']}",
                {
                    "name": name,
                    "description": "4-speaker educational panel (Google TTS)",
                    "tts_provider": "google",
                    "tts_model": tts_model,
                    "speakers": voices,
                },
            )
            return p["id"]
    created = _post(
        f"{API}/api/speaker-profiles",
        {
            "name": name,
            "description": "4-speaker educational panel (Google TTS)",
            "tts_provider": "google",
            "tts_model": tts_model,
            "speakers": voices,
        },
    )
    return created["id"]


def ensure_episode_profile(name: str, speaker_config: str, llm_model: str) -> str:
    arr = _get(f"{API}/api/episode-profiles")
    for e in arr:
        if e["name"] == name:
            return e["id"]
    created = _post(
        f"{API}/api/episode-profiles",
        {
            "name": name,
            "description": "Educational 10-min episode using Gemini 2.5 Pro",
            "speaker_config": speaker_config,
            "outline_provider": "google",
            "outline_model": llm_model,
            "transcript_provider": "google",
            "transcript_model": llm_model,
            "default_briefing": (
                "Create a 10-minute educational, engaging multi-speaker episode. "
                "Keep explanations clear and structured, include examples, and end with 3 key takeaways."
            ),
            "num_segments": 6,
        },
    )
    return created["id"]


def submit_podcast(episode_profile: str, speaker_profile: str, episode_name: str, *, content: str) -> str:
    res = _post(
        f"{API}/api/podcasts/generate",
        {
            "episode_profile": episode_profile,
            "speaker_profile": speaker_profile,
            "episode_name": episode_name,
            "content": content,
        },
    )
    return res["job_id"]


def poll_job(job_id: str, timeout_s: int = 1800, interval_s: int = 10) -> Dict[str, Any]:
    start = time.time()
    while True:
        res = _get(f"{API}/api/podcasts/jobs/{job_id}")
        status = res.get("status")
        if status in {"completed", "failed"}:
            return res
        if time.time() - start > timeout_s:
            raise TimeoutError(f"Job {job_id} timed out")
        time.sleep(interval_s)


# -------------------- Background and video --------------------


def sanitize_filename(name: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9._ -]+", " ", name).strip()
    safe = re.sub(r"\s+", " ", safe)
    return safe[:180]


def write_gradient_ppm(path: Path, title_seed: str, width: int = 1280, height: int = 720):
    # Derive two colors from the title hash
    h = hashlib.sha256(title_seed.encode("utf-8")).digest()
    c1 = (h[0], h[1], h[2])
    c2 = (h[3], h[4], h[5])
    with path.open("wb") as f:
        header = f"P6\n{width} {height}\n255\n".encode("ascii")
        f.write(header)
        for y in range(height):
            t = y / max(1, height - 1)
            r = int((1 - t) * c1[0] + t * c2[0])
            g = int((1 - t) * c1[1] + t * c2[1])
            b = int((1 - t) * c1[2] + t * c2[2])
            f.write(bytes([r, g, b]) * width)


def audio_path_from_result(result: Dict[str, Any], episode_name: str) -> Optional[Path]:
    # Try to use result field first
    res = result.get("result") or {}
    audio = res.get("audio_file_path") or res.get("audio_file")
    if audio:
        return map_container_audio_to_host(audio)
    # Fallback: list episodes and match by name
    episodes = _get(f"{API}/api/podcasts/episodes")
    for ep in episodes:
        if ep.get("name") == episode_name and ep.get("audio_file"):
            return map_container_audio_to_host(ep["audio_file"])
    return None


def map_container_audio_to_host(container_path: str) -> Path:
    # Map /app/data/... to ./notebook_data/...
    p = container_path
    if p.startswith("/app/data/"):
        rel = p[len("/app/data/") :]
        host = Path("notebook_data") / rel
        return host
    return Path(p)


def make_video(audio: Path, background: Optional[Path], episode_name: str) -> Path:
    out_dir = Path("11-media-content")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{sanitize_filename(episode_name)}.mp4"

    # Try host ffmpeg via helper script; if missing, fallback to container ffmpeg
    def has_ffmpeg() -> bool:
        return subprocess.call(["bash", "-lc", "command -v ffmpeg >/dev/null 2>&1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0

    if has_ffmpeg():
        cmd = [
            "python3",
            str(Path("scripts") / "make_video_from_audio.py"),
            "--audio",
            str(audio),
            "--output",
            str(out),
        ]
        if background and background.exists():
            cmd += ["--background", str(background)]
        subprocess.run(cmd, check=True)
        return out

    # Fallback: use ffmpeg inside the open-notebook container
    # Move background into notebook_data so container can see it at /app/data
    bg_in_data: Optional[Path] = None
    if background and background.exists():
        nd = Path("notebook_data/backgrounds")
        nd.mkdir(parents=True, exist_ok=True)
        bg_in_data = nd / background.name
        if background.resolve() != bg_in_data.resolve():
            bg_in_data.write_bytes(background.read_bytes())

    # Map host paths to container paths
    audio_in = str(audio)
    if audio_in.startswith("notebook_data/"):
        audio_in = "/app/data/" + audio_in.split("notebook_data/", 1)[1]
    bg_in = None
    if bg_in_data:
        bg_in = "/app/data/backgrounds/" + bg_in_data.name
    out_tmp = "/app/data/tmp_video_output.mp4"

    vf = []
    if bg_in:
        # With background image
        # shell: ffmpeg -loop 1 -i bg -i audio -c:v libx264 -tune stillimage -c:a aac -b:a 192k -pix_fmt yuv420p -shortest out
        cmd = [
            "bash", "-lc",
            f"docker ps --format '{{{{.Names}}}}' | rg -n 'open_notebook_single' >/dev/null || true",
        ]
        subprocess.run(cmd, check=False)
        # Exec ffmpeg in any container with our image (safer)
        exec_cmd = (
            "docker exec $(docker ps --filter 'ancestor=lfnovo/open_notebook:latest-single' --format '{{.ID}}' | head -n1) "
            f"ffmpeg -y -loop 1 -i '{bg_in}' -i '{audio_in}' -c:v libx264 -tune stillimage -c:a aac -b:a 192k -pix_fmt yuv420p -shortest '{out_tmp}'"
        )
    else:
        # Solid color background
        exec_cmd = (
            "docker exec $(docker ps --filter 'ancestor=lfnovo/open_notebook:latest-single' --format '{{.ID}}' | head -n1) "
            f"ffmpeg -y -f lavfi -i color=c=#111111:s=1280x720:r=30 -i '{audio_in}' -c:v libx264 -c:a aac -b:a 192k -pix_fmt yuv420p -shortest '{out_tmp}'"
        )

    subprocess.run(["bash", "-lc", exec_cmd], check=True)

    # Copy resulting mp4 from notebook_data to output location
    src = Path("notebook_data/tmp_video_output.mp4")
    if not src.exists():
        raise FileNotFoundError("Container ffmpeg did not produce notebook_data/tmp_video_output.mp4")
    out.write_bytes(src.read_bytes())
    src.unlink(missing_ok=True)
    return out


def main():
    project_root = Path.cwd()

    # 1) Choose topic and build content
    episode_name, content, used_files = choose_topic_and_content(project_root)

    # 2) Ensure models and defaults (language=gemini-2.5-pro)
    llm_name = "gemini-2.5-pro"
    chat_id = ensure_model(llm_name, provider="google", model_type="language")
    embed_id = ensure_model("text-embedding-004", provider="google", model_type="embedding")

    # TTS fallback sequence
    tts_candidates = [
        "gemini-2.5-pro-preview-tts",
        "gemini-2.5-flash-preview-tts",
    ]
    tts_id: Optional[str] = None
    for tname in tts_candidates:
        try:
            tts_id = ensure_model(tname, provider="google", model_type="text_to_speech")
            break
        except Exception:
            continue
    set_defaults(chat_id, embed_id, tts_id)

    # 3) Profiles and job
    speaker_profile_name = "google_educational_panel_4"
    episode_profile_name = "educational_gemini_10min"
    ensure_speaker_profile(speaker_profile_name, tts_model=(tts_candidates[0] if tts_id else "gemini-2.5-flash-preview-tts"))
    ensure_episode_profile(episode_profile_name, speaker_config=speaker_profile_name, llm_model=llm_name)

    job_id = submit_podcast(episode_profile_name, speaker_profile_name, episode_name=episode_name, content=content)
    print("Submitted job:", job_id)

    status = poll_job(job_id, timeout_s=1800, interval_s=10)
    print("Job status:", status.get("status"))
    if status.get("status") != "completed":
        raise RuntimeError(f"Podcast job failed or incomplete: {status}")

    audio = audio_path_from_result(status, episode_name)
    if not audio or not audio.exists():
        raise FileNotFoundError(f"Audio file not found. Status: {json.dumps(status, indent=2)}")

    # 4) Background image and video
    bg_dir = Path("11-media-content")
    bg_dir.mkdir(parents=True, exist_ok=True)
    bg = bg_dir / f"{sanitize_filename(episode_name)}-bg.ppm"
    write_gradient_ppm(bg, episode_name)

    video = make_video(audio, bg, episode_name)
    print("Video written:", video)


if __name__ == "__main__":
    main()
