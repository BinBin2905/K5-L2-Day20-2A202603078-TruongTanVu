"""Đường dẫn và thông tin clip dùng chung cho mọi script của Day 20."""

from __future__ import annotations

import csv
import sys
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FRAMES_DIR = REPO / "frames"
CLIPS_DIR = REPO / "clips"
SOURCES_CSV = REPO / "sources.csv"
DELIVERABLES = REPO / "deliverables"
SUBMISSION = REPO / "submission"

# Cấu hình lớp nhãn CVAT project của lớp — nguồn sự thật cho mọi script.
LABELS_JSON = SUBMISSION / "cvat_labels.json"

EXPORT_DIR = SUBMISSION / "cvat_export"
PRELABEL_DIR = DELIVERABLES / "prelabels"
EVIDENCE_DIR = DELIVERABLES / "evidence"
METRICS_DIR = DELIVERABLES / "metrics"
PIPELINE_CHECK_DIR = DELIVERABLES / "_pipeline_check"
QC_SHEET = SUBMISSION / "qc2_sheet.csv"
AUDIT_DIR = SUBMISSION / "audit"

# Quy ước tên clip trong repo: C01 … C10; hai clip overlap dùng đo đồng thuận.
OVERLAP_CLIPS = ("C02", "C06")
STRETCH_CLIPS = ("C09", "C10")

IMAGE_EXTS = (".jpg", ".jpeg", ".png")


def use_utf8_console() -> None:
    """Windows hay mặc định cp1252; ép stdout/stderr ra UTF-8 để in tiếng Việt."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def clip_ids(frames_root: Path | None = None) -> list[str]:
    root = frames_root or FRAMES_DIR
    return sorted(p.name for p in root.iterdir() if p.is_dir())


def frame_files(clip: str, frames_root: Path | None = None) -> list[Path]:
    root = (frames_root or FRAMES_DIR) / clip
    return sorted(
        p for p in root.iterdir() if p.suffix.lower() in IMAGE_EXTS
    )


def frame_name(clip: str, index: int) -> str:
    """Tên tệp frame theo quy ước repo: ``C01/C01_007.jpg`` (đánh số từ 1)."""
    return f"{clip}/{clip}_{index:03d}.jpg"


@lru_cache(maxsize=1)
def sources() -> dict[str, dict]:
    """``sources.csv`` → ``{clip_id: hàng tương ứng}`` (BOM đã xử lý)."""
    if not SOURCES_CSV.exists():
        return {}
    with SOURCES_CSV.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {r["clip_id"].strip(): r for r in rows if r.get("clip_id", "").strip()}


def clip_assignment(clip: str) -> str:
    """``overlap`` hoặc ``clip_rieng`` theo sources.csv, mặc định clip riêng."""
    row = sources().get(clip)
    if row:
        return (row.get("phan_cong") or "clip_rieng").strip()
    return "overlap" if clip in OVERLAP_CLIPS else "clip_rieng"


def clip_scene(clip: str) -> str:
    row = sources().get(clip)
    return (row.get("canh") or "").strip() if row else ""


def clip_description(clip: str) -> str:
    row = sources().get(clip)
    return (row.get("mo_ta") or "").strip() if row else ""


def ensure_dirs() -> None:
    for d in (EXPORT_DIR, PRELABEL_DIR, EVIDENCE_DIR, METRICS_DIR):
        d.mkdir(parents=True, exist_ok=True)
