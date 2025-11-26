#!/usr/bin/env python3
"""
Make a simple MP4 video from an audio file by adding a static background image
and optional burned-in subtitles (.srt). Requires ffmpeg on PATH.

Usage:
  python scripts/make_video_from_audio.py \
      --audio path/to/audio.mp3 \
      --output path/to/output.mp4 \
      [--background path/to/background.png] \
      [--subtitles path/to/subtitles.srt]

If --background is omitted, a solid color background is generated via ffmpeg.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def has_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


def make_video(audio: Path, output: Path, background: Path | None, subtitles: Path | None) -> None:
    if not has_ffmpeg():
        raise RuntimeError("ffmpeg not found on PATH. Install ffmpeg first.")

    cmd: list[str] = ["ffmpeg", "-y"]

    if background and background.exists():
        # Loop the still image as video
        cmd += ["-loop", "1", "-i", str(background)]
        cmd += ["-i", str(audio)]
        # Map: 0:v image, 1:a audio
        vf = []
        if subtitles and subtitles.exists():
            # Burn-in subtitles on the image stream
            vf.append(f"subtitles='{subtitles.as_posix()}'")
        if vf:
            cmd += ["-vf", ",".join(vf)]
        cmd += [
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            str(output),
        ]
    else:
        # Generate solid background via color source and overlay subtitles on it
        # Create a color source (720p) and combine with audio
        # Note: we use -f lavfi color as a video input (stream 0), audio as stream 1
        cmd += [
            "-f", "lavfi", "-i", "color=c=#111111:s=1280x720:r=30",
            "-i", str(audio),
        ]
        vf = []
        if subtitles and subtitles.exists():
            vf.append(f"subtitles='{subtitles.as_posix()}'")
        if vf:
            cmd += ["-vf", ",".join(vf)]
        cmd += [
            "-c:v", "libx264",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            str(output),
        ]

    subprocess.run(cmd, check=True)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--audio", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--background", type=Path)
    p.add_argument("--subtitles", type=Path)
    args = p.parse_args()

    if not args.audio.exists():
        print(f"Audio not found: {args.audio}", file=sys.stderr)
        return 2

    try:
        make_video(args.audio, args.output, args.background, args.subtitles)
        print(f"Wrote {args.output}")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"ffmpeg failed: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

