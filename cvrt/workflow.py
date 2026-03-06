from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .console import log
from .ffmpeg import convert_file
from .models import ConversionJob

TARGET_EXTENSIONS = {".avi", ".wmv", ".mkv", ".mvk"}


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current_root, dirnames, filenames in os.walk(root):
        dirnames.sort()
        filenames.sort()
        current_dir = Path(current_root)
        for filename in filenames:
            files.append(current_dir / filename)
    return files


def should_convert(path: Path) -> bool:
    return path.suffix.lower() in TARGET_EXTENSIONS


def describe_job(root: Path, job: ConversionJob) -> str:
    suffix = " [reprocess]" if job.target_exists else ""
    return f"{job.source.relative_to(root)} -> {job.target.relative_to(root)}{suffix}"


def queue_jobs(root: Path, *, reprocess: bool) -> tuple[list[ConversionJob], int, int]:
    queued: list[ConversionJob] = []
    skipped = 0
    matched_sources = 0

    for path in iter_files(root):
        if not should_convert(path):
            continue

        rel_path = path.relative_to(root)
        matched_sources += 1
        target = path.with_suffix(".mp4")
        target_exists = target.exists()
        if target_exists and not reprocess:
            log(
                f"SKIP: {rel_path} -> {target.relative_to(root)} already exists "
                "(use --reprocess)"
            )
            skipped += 1
            continue

        job = ConversionJob(source=path, target=target, target_exists=target_exists)
        queued.append(job)
        log(f"QUEUE: {describe_job(root, job)}")

    return queued, skipped, matched_sources


def confirm_queue(root: Path, queued: list[ConversionJob], workers: int) -> bool:
    log("")
    log(f"Ready to convert {len(queued)} file(s) from: {root}")
    log(f"Parallel workers: {workers}")
    for job in queued:
        log(f"PLAN: {describe_job(root, job)}")
    log("")

    try:
        response = input("Proceed with conversion? [y/N]: ").strip().lower()
    except EOFError:
        return False
    return response in {"y", "yes"}


def run_conversions(
    root: Path,
    queued: list[ConversionJob],
    *,
    workers: int,
    crf: int,
    preset: str,
    audio_bitrate: str,
    reprocess: bool,
) -> tuple[int, int]:
    converted = 0
    failed = 0
    total = len(queued)

    log(f"Starting {total} conversion(s) with {workers} worker(s)")
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(
                convert_file,
                job,
                root,
                crf=crf,
                preset=preset,
                audio_bitrate=audio_bitrate,
                reprocess=reprocess,
            ): job
            for job in queued
        }

        completed = 0
        for future in as_completed(futures):
            job = futures[future]
            rel_source = job.source.relative_to(root)
            rel_target = job.target.relative_to(root)
            _, returncode, stderr_output = future.result()
            completed += 1
            if returncode == 0:
                converted += 1
                log(f"DONE [{completed}/{total}]: {rel_source} -> {rel_target}")
            else:
                failed += 1
                log(f"FAILED [{completed}/{total}]: {rel_source}", err=True)
                if stderr_output:
                    log(stderr_output, err=True)

    return converted, failed
