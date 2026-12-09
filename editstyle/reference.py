"""Generate an editor-neutral style draft from local scene-change evidence."""

from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path
from statistics import median

from editstyle.library import style_title, write_output

DEMUXERS = {
    ".mp4": "mov", ".mov": "mov", ".m4v": "mov",
    ".mkv": "matroska", ".webm": "matroska", ".avi": "avi",
}
SCAN_SECONDS = 120
SCENE_THRESHOLD = 0.30
DISPLAY_LIMIT = 40
TIMEOUT_SECONDS = 120
TIMESTAMP = re.compile(r"\[Parsed_showinfo_\d+ @ [^\]]+\]\s+n:\s*\d+\s+pts:\s*\S+\s+pts_time:\s*(\S+)")


def scene_candidates(video: Path) -> list[float]:
    """Return candidate times relative to the first decoded video frame."""
    demuxer = DEMUXERS.get(video.suffix.lower())
    if demuxer is None:
        raise ValueError("Use a local MP4, MOV, M4V, MKV, WebM, or AVI video.")
    if not video.is_file():
        raise ValueError("Video file not found. Choose an existing local video.")
    # Force a standalone media format (not a playlist) and disable external MOV tracks.
    input_options = ["-enable_drefs", "0"] if demuxer == "mov" else []
    filters = (
        "setpts=PTS-STARTPTS,scale=320:-2,"
        f"select='isnan(prev_selected_t)+gt(scene,{SCENE_THRESHOLD})',showinfo"
    )
    command = [
        "ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-loglevel", "info", "-xerror",
        "-protocol_whitelist", "file", "-f", demuxer, *input_options,
        "-t", str(SCAN_SECONDS), "-i", str(video.resolve()), "-map", "0:V:0",
        "-an", "-sn", "-dn", "-vf", filters, "-f", "null", "-",
    ]
    try:
        result = subprocess.run(command, capture_output=True, timeout=TIMEOUT_SECONDS, check=True)
    except FileNotFoundError as exc:
        raise ValueError("FFmpeg is required for reference drafts. Install FFmpeg and try again.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Video analysis timed out. Try a shorter or lower-resolution clip.") from exc
    except subprocess.CalledProcessError as exc:
        raise ValueError("Could not decode this video. Try a playable clip exported in a supported format.") from exc

    timestamps = TIMESTAMP.findall(result.stderr.decode("utf-8", errors="replace"))
    if not timestamps:
        raise ValueError("No video frames could be read. Choose a clip with a playable video track.")
    # The filter deliberately includes the first frame, even for a continuous shot.
    seconds = [float(value) for value in timestamps[1:]]
    return sorted({t for t in seconds if math.isfinite(t) and 0 < t < SCAN_SECONDS})


def time_label(seconds: float) -> str:
    minutes, millis = divmod(round(seconds * 1000), 60_000)
    return f"{minutes:02d}:{millis / 1000:06.3f}"


def reference_draft(video: Path, name: str) -> tuple[str, int]:
    title = style_title(name)
    candidates = scene_candidates(video)
    lines = [
        title, "", "> EDITSTYLE v1", "> Source: local reference video; machine-generated draft",
        "> Status: review required; measurements are not editing instructions", "",
        "## Rhythm", "",
        "<!-- After checking the evidence, write the pacing rules you want to reuse here. -->", "",
        "## Evidence", "",
        f"- Method: FFmpeg frame-change score above {SCENE_THRESHOLD:.2f}; first {SCAN_SECONDS}s at most.",
        f"- Detected visual-change candidates: {len(candidates)}. These are not verified cuts.",
    ]
    if len(candidates) >= 2:
        gap = median(b - a for a, b in zip(candidates, candidates[1:], strict=False))
        lines.append(f"- Median interval between consecutive candidates: {gap:.3f}s (not a target shot length).")
    if candidates:
        times = ", ".join(time_label(t) for t in candidates[:DISPLAY_LIMIT])
        lines.append(f"- Candidate times from the first video frame (MM:SS.mmm): {times}.")
        if len(candidates) > DISPLAY_LIMIT:
            lines.append(f"- Showing the first {DISPLAY_LIMIT} candidates. The count and median use all candidates.")
    else:
        lines.append("- No candidate passed the threshold. This does not establish that the video has no cuts.")
    lines += [
        "- Review the candidate frames: motion and flashes can register as changes, and real cuts can be missed.",
        "- Not assessed: transition types, color grading, audio, subtitles, or editorial structure.",
        "",
    ]
    return "\n".join(lines), len(candidates)


def add_reference_command(commands) -> None:
    draft = commands.add_parser("draft", help="Draft a style from a local reference video (requires FFmpeg)")
    draft.add_argument("video", type=Path)
    draft.add_argument("--name", required=True, help="Display name for the new style")
    draft.add_argument("--output", "-o", type=Path, default=Path("EDITSTYLE.md"))


def run_reference_command(args) -> dict:
    if args.output.exists() or args.output.is_symlink():
        raise ValueError(f"Output already exists: {args.output}. Choose a different output path.")
    markdown, count = reference_draft(args.video, args.name)
    write_output(args.output, markdown)
    return {"path": str(args.output), "candidate_count": count, "review_required": True}
