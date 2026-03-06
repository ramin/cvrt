from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .console import log
from .models import ConversionJob

PROGRESS_INCREMENT = 10


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def probe_duration(source: Path) -> float | None:
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        return None

    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(source),
        ],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if result.returncode != 0:
        return None

    try:
        duration = float(result.stdout.strip())
    except ValueError:
        return None
    return duration if duration > 0 else None


def parse_ffmpeg_time(value: str) -> float | None:
    if not value or value == "N/A":
        return None

    try:
        hours, minutes, seconds = value.split(":")
        return (int(hours) * 3600) + (int(minutes) * 60) + float(seconds)
    except ValueError:
        return None


def build_ffmpeg_command(
    source: Path,
    target: Path,
    *,
    crf: int,
    preset: str,
    audio_bitrate: str,
    reprocess: bool,
) -> list[str]:
    return [
        "ffmpeg",
        "-y" if reprocess else "-n",
        "-hide_banner",
        "-loglevel",
        "error",
        "-progress",
        "pipe:1",
        "-nostats",
        "-i",
        str(source),
        "-map_metadata",
        "0",
        "-map",
        "0:v:0",
        "-map",
        "0:a?",
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        str(crf),
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        audio_bitrate,
        "-movflags",
        "+faststart",
        str(target),
    ]


def convert_file(
    job: ConversionJob,
    root: Path,
    *,
    crf: int,
    preset: str,
    audio_bitrate: str,
    reprocess: bool,
) -> tuple[ConversionJob, int, str]:
    command = build_ffmpeg_command(
        job.source,
        job.target,
        crf=crf,
        preset=preset,
        audio_bitrate=audio_bitrate,
        reprocess=reprocess,
    )

    rel_source = job.source.relative_to(root)
    rel_target = job.target.relative_to(root)
    duration = probe_duration(job.source)
    next_progress = PROGRESS_INCREMENT

    log(f"START: {rel_source} -> {rel_target}")

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    assert process.stdout is not None

    for raw_line in process.stdout:
        line = raw_line.strip()
        if not line or "=" not in line:
            continue

        key, value = line.split("=", 1)
        if key != "out_time" or duration is None:
            continue

        elapsed = parse_ffmpeg_time(value)
        if elapsed is None:
            continue

        percent = max(0.0, min(100.0, (elapsed / duration) * 100))
        while percent >= next_progress and next_progress <= 100:
            log(f"PROGRESS: {rel_source} -> {next_progress}%")
            next_progress += PROGRESS_INCREMENT

    stderr_output = process.stderr.read().strip() if process.stderr is not None else ""
    return job, process.wait(), stderr_output
