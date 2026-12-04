"""Rút mẫu phân tầng ≥ 60 nhãn từ các tệp CVAT và lập phiếu QC 2 trống để reviewer chấm.

Cách dùng::

    python script/make_qc_sample.py --clips C01 C03 C04 C05 C07 C08 --size 72
    python script/make_qc_sample.py --source deliverables/cvat_export --size 60

Lab yêu cầu "lấy mẫu ≥ 60 nhãn từ clip riêng, kiểm bằng Phiếu QC 2 mở rộng".
Script này làm phần cơ học: chọn mẫu phân tầng theo lớp (mỗi lớp ít nhất
``--per-class`` nhãn, phần còn lại chia theo tỉ lệ số track), chọn một frame giữa
track làm điểm kiểm, và ghi ra phiếu trống. Reviewer chỉ việc điền
``ma_qc / muc_do / mo_ta / status``.

``ma_qc`` lấy trong [`deliverables/qc2_codes.md`](../deliverables/qc2_codes.md).
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import paths as P      # noqa: E402

COLUMNS = ["mau_id", "clip", "frame", "nhan", "track_id", "ma_qc", "muc_do",
           "mo_ta", "status", "nguoi_kiem"]


def candidates(path: Path) -> list[dict]:
    """Mỗi track một điểm kiểm: frame giữa, hình giữa (đại diện cho cả track)."""
    task = C.read_task(path)
    clip = path.stem.split("_")[0]
    last = C.task_last_frame(task)
    rows = []
    for track in task["tracks"]:
        frames = sorted(C.expand_track(track, last))
        if not frames:
            continue
        mid = frames[len(frames) // 2]
        rows.append({"clip": clip, "frame": mid, "nhan": track["label"],
                     "track_id": track["id"], "n_frame": len(frames)})
    return rows


def stratify(pool: list[dict], size: int, per_class: int, rng: random.Random) -> list[dict]:
    by_class: dict = defaultdict(list)
    for row in pool:
        by_class[row["nhan"]].append(row)
    labels = sorted(by_class)
    if not labels:
        return []

    picked: list[dict] = []
    quota = {label: min(per_class, len(by_class[label])) for label in labels}
    left = size - sum(quota.values())
    if left > 0:
        total = sum(len(by_class[l]) for l in labels) or 1
        for label in labels:
            extra = int(round(left * len(by_class[label]) / total))
            quota[label] = min(len(by_class[label]), quota[label] + extra)
    # làm tròn xuống dưới nếu vượt
    while sum(quota.values()) > size:
        biggest = max(quota, key=lambda l: quota[l])
        quota[biggest] -= 1

    for label in labels:
        items = sorted(by_class[label], key=lambda d: (-d["n_frame"], d["track_id"]))
        take = min(quota.get(label, 0), len(items))
        picked.extend(items[:take])
    rng.shuffle(picked)
    return picked[:size]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Lập phiếu QC 2 từ mẫu phân tầng")
    ap.add_argument("--clips", nargs="*", default=None,
                    help="mặc định: mọi clip_rieng trong sources.csv")
    ap.add_argument("--source", type=Path, default=P.PRELABEL_DIR)
    ap.add_argument("--size", type=int, default=72)
    ap.add_argument("--per-class", type=int, default=6)
    ap.add_argument("--seed", type=int, default=20260307)
    ap.add_argument("--out", type=Path, default=P.QC_SHEET)
    args = ap.parse_args(argv)
    P.use_utf8_console()

    clips = args.clips or [c for c in P.clip_ids() if P.clip_assignment(c) == "clip_rieng"]
    pool = []
    for clip in clips:
        path = next(iter(sorted(args.source.glob(f"{clip}*.xml"))), None)
        if path is None:
            print(f"  ⚠ {clip}: không có tệp trong {args.source}")
            continue
        rows = candidates(path)
        print(f"  {clip}: {len(rows)} track ứng viên từ {path.name}")
        pool.extend(rows)

    rng = random.Random(args.seed)
    picked = stratify(pool, args.size, args.per_class, rng)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        for i, row in enumerate(picked, start=1):
            writer.writerow({
                "mau_id": f"S{i:03d}", "clip": row["clip"], "frame": f"f{row['frame']:02d}",
                "nhan": row["nhan"], "track_id": row["track_id"],
                "ma_qc": "", "muc_do": "", "mo_ta": "", "status": "", "nguoi_kiem": "",
            })

    counts: dict = defaultdict(int)
    for row in picked:
        counts[row["nhan"]] += 1
    print(f"\n✅ Phiếu QC 2: {len(picked)} nhãn (≥ 60 theo quy tắc) → {args.out}")
    print("   phân tầng: " + " · ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if len(picked) < 60:
        print("   ⚠ dưới 60 nhãn — quy tắc lô yêu cầu kiểm thêm trước khi chốt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
