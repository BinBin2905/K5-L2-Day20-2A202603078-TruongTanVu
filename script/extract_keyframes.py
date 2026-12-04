"""
extract_keyframes.py (v4 — đặt tên clip_XX / frame_XX_YY)
Cách dùng:
    python extract_keyframes.py videos.zip -o output
    python extract_keyframes.py /path/to/videos/ -o output
    python extract_keyframes.py videos.zip -o output --segment 4 --fps 5 --seed 42
"""
import argparse
import random
import shutil
import tempfile
import zipfile
from pathlib import Path

import cv2

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv", ".m4v", ".mpg", ".mpeg"}


# ---------- Tiện ích ----------
def find_videos(root: Path):
    return sorted(p for p in root.rglob("*") if p.suffix.lower() in VIDEO_EXTS)


def prepare_input(input_path: Path, keep_extracted: bool):
    if input_path.is_file() and input_path.suffix.lower() == ".zip":
        try:
            work_dir = input_path.parent / f"_extracted_{input_path.stem}"
        except Exception:
            work_dir = Path(tempfile.mkdtemp(prefix="clips_"))
        if work_dir.exists():
            shutil.rmtree(work_dir)
        work_dir.mkdir(parents=True, exist_ok=True)
        print(f"  → Giải nén {input_path.name} → {work_dir}")
        with zipfile.ZipFile(input_path, "r") as z:
            z.extractall(work_dir)
        return work_dir, True

    if input_path.is_dir():
        print(f"  → Dùng trực tiếp folder: {input_path}")
        return input_path, False

    if input_path.is_file():
        raise SystemExit(
            f"File không phải .zip: {input_path}\n"
            f"Chỉ hỗ trợ file .zip hoặc folder chứa video."
        )

    raise SystemExit(f"Không tìm thấy: {input_path}")


# ---------- Trích frame từ 1 segment ----------
def extract_segment_frames(
    video_path: Path,
    clip_index: int,
    clip_index_width: int,
    out_root: Path,
    segment_sec: float = 4.0,
    fps_target: float = 5.0,
    seed=None,
):
    """
    Trích frame từ random segment của video_path.
    - Folder: out_root/clip_{clip_index:0{clip_index_width}d}
    - Frame : frame_{clip_index:0{clip_index_width}d}_{i:02d}.jpg
    """
    clip_tag = f"{clip_index:0{clip_index_width}d}"
    out_dir = out_root / f"clip_{clip_tag}"
    out_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return 0, out_dir, None

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    if total_frames <= 0 or fps <= 0:
        cap.release()
        return 0, out_dir, None

    duration = total_frames / fps
    actual_seg = min(segment_sec, duration)
    num_frames = int(round(actual_seg * fps_target))
    if num_frames <= 0:
        cap.release()
        return 0, out_dir, None

    rng = random.Random(seed)
    max_start = max(0.0, duration - actual_seg)
    start = rng.uniform(0, max_start) if max_start > 0 else 0.0

    interval = actual_seg / num_frames
    saved = 0

    for i in range(num_frames):
        t = start + i * interval
        frame_idx = min(int(t * fps), total_frames - 1)

        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if not ok:
            continue

        # frame_<clip_index>_<frame_index>.jpg
        fname = out_dir / f"frame_{clip_tag}_{i + 1:02d}.jpg"
        cv2.imwrite(str(fname), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
        saved += 1

    cap.release()

    meta = {
        "duration": duration,
        "fps_src": fps,
        "segment_start": start,
        "segment_end": start + actual_seg,
        "segment_len": actual_seg,
        "num_saved": saved,
        "short_clip": duration < segment_sec,
    }
    return saved, out_dir, meta


# ---------- Main ----------
def main():
    ap = argparse.ArgumentParser(
        description="Random ~4s/clip, lấy 5 frame/giây → 20 frame/clip. "
                    "Nhận cả file .zip hoặc folder chứa clip."
    )
    ap.add_argument("input", type=Path, help="File .zip HOẶC folder chứa các clip")
    ap.add_argument("-o", "--output", type=Path, default=Path("output"))
    ap.add_argument("--segment", type=float, default=4.0)
    ap.add_argument("--fps", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--keep-extracted", action="store_true")
    args = ap.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)

    # 1. Chuẩn bị input
    print(f"[1/3] Chuẩn bị input: {args.input}")
    work_dir, is_temp = prepare_input(args.input, args.keep_extracted)

    # 2. Tìm video
    print("[2/3] Tìm video...")
    videos = find_videos(work_dir)
    print(f"  → Tìm thấy {len(videos)} video")
    if not videos:
        raise SystemExit(f"Không có video nào trong: {work_dir}")

    # Độ rộng padding cho clip_index: ít nhất 2 chữ số
    clip_index_width = max(2, len(str(len(videos))))

    # 3. Trích keyframe
    expected_per_clip = int(round(args.segment * args.fps))
    print(f"[3/3] Mỗi clip: random ~{args.segment}s → {args.fps} fps → ~{expected_per_clip} frame/clip")

    total_saved = 0
    for i, v in enumerate(videos, start=1):
        try:
            rel = v.relative_to(work_dir)
        except ValueError:
            rel = Path(v.name)

        clip_seed = None if args.seed is None else args.seed + (i - 1)

        n_saved, out_dir, meta = extract_segment_frames(
            v,
            clip_index=i,
            clip_index_width=clip_index_width,
            out_root=args.output,
            segment_sec=args.segment,
            fps_target=args.fps,
            seed=clip_seed,
        )

        if meta is None:
            print(f"  ⚠ {rel}: không đọc được video")
            continue

        warn = ""
        if meta["short_clip"]:
            warn = f"  ⚠ clip ngắn ({meta['duration']:.2f}s < {args.segment}s) — dùng toàn bộ clip"

        print(
            f"  ✓ [{rel}] → {out_dir.name}: {n_saved}/{expected_per_clip} frame | "
            f"segment [{meta['segment_start']:.2f}s → {meta['segment_end']:.2f}s]{warn}"
        )
        total_saved += n_saved

    if is_temp and not args.keep_extracted:
        shutil.rmtree(work_dir, ignore_errors=True)

    print(f"\n✅ Xong. Tổng {total_saved} frame đã lưu tại: {args.output.resolve()}")


if __name__ == "__main__":
    main()