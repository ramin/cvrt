from pathlib import Path

from cvrt.models import ConversionJob
from cvrt.workflow import describe_job, queue_jobs, should_convert


def test_should_convert_supported_extensions_case_insensitive() -> None:
    assert should_convert(Path("video.avi"))
    assert should_convert(Path("clip.MKV"))
    assert not should_convert(Path("track.mp4"))


def test_describe_job_marks_reprocess_flag() -> None:
    root = Path("/tmp/source")
    job = ConversionJob(
        source=root / "a" / "input.avi",
        target=root / "a" / "input.mp4",
        target_exists=True,
    )
    assert describe_job(root, job) == "a/input.avi -> a/input.mp4 [reprocess]"


def test_queue_jobs_skips_existing_targets_without_reprocess(tmp_path: Path) -> None:
    source_file = tmp_path / "movie.avi"
    source_file.write_bytes(b"avi")
    target_file = tmp_path / "movie.mp4"
    target_file.write_bytes(b"mp4")

    queued, skipped, matched_sources = queue_jobs(tmp_path, reprocess=False)

    assert queued == []
    assert skipped == 1
    assert matched_sources == 1
