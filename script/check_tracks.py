"""Kiểm tự động một phần QCV-21…QCV-24 trên một tệp CVAT for video 1.1.

Cách dùng::

    python script/check_tracks.py deliverables/cvat_export/C02_team-gold.xml
    python script/check_tracks.py A.xml --json deliverables/metrics/qcv_C02.json --md deliverables/qc_notes.md

Bốn mã video trong Phiếu QC 2 mở rộng:

* **QCV-21** (ID) — nghi vấn một vật thể mang hai ID: hai track cùng lớp trùng nhau
  gần hoàn toàn trong nhiều frame.
* **QCV-22** (thuộc tính) — flicker: thuộc tính đổi giữa hai frame liền kề.
* **QCV-23** (hình học) — hình nhảy > ngưỡng pixel giữa hai frame liền kề.
* **QCV-24** (vòng đời) — track kết thúc giữa clip mà không đặt ``outside``,
  hoặc ``occluded`` bật ở mọi frame.

Script chỉ sàng lọc (screening), không thay quyết định của reviewer: mỗi mục in ra
đều kèm số frame để mở CVAT kiểm lại.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import compare as K   # noqa: E402
from lib import cvat_xml as C  # noqa: E402
from lib import paths as P     # noqa: E402


def analyse(task: dict, jump_threshold: float = 10.0, dup_threshold: float = 0.6) -> dict:
    return {
        "QCV-21": K.duplicate_ids(task, dup_threshold),
        "QCV-22": K.flicker(task),
        "QCV-23": K.geometry_jumps(task, jump_threshold),
        "QCV-24": K.lifecycle(task),
        "counts": {
            "tracks": len(task["tracks"]),
            "labels": sorted({t["label"] for t in task["tracks"]}),
            "frames": C.task_num_frames(task),
        },
    }


def render_markdown(res: dict, name: str, jump_threshold: float) -> list[str]:
    q21, q22 = res["QCV-21"], res["QCV-22"]
    q23, q24 = res["QCV-23"], res["QCV-24"]
    c = res["counts"]
    lines = [
        f"### QC tự động — `{name}`",
        "",
        f"{c['tracks']} track · {c['frames']} frame · lớp: {', '.join('`%s`' % x for x in c['labels'])}",
        "",
        "| Mã | Nội dung | Kết quả | Mức |",
        "|---|---|---|---|",
        f"| QCV-21 | một vật thể hai ID (nghi vấn) | **{q21['count']}** cặp track trùng ≥60% | chính |",
        f"| QCV-22 | flicker thuộc tính | **{q22['changes']}** lần đổi / {q22['adjacent_pairs']} cặp frame "
        f"(tỉ lệ {q22['rate']:.3f}) | chính |",
        f"| QCV-23 | hình nhảy > {jump_threshold:.0f} px | **{q23['count']}** / {q23['adjacent_pairs']} cặp "
        f"(p90 {q23['p90_px']} px, max {q23['max_px']} px) | nhẹ |",
        f"| QCV-24 | track kết thúc thiếu ``outside`` | "
        f"**{sum(1 for i in q24['issues'] if 'outside' in i['issue'])}** | chính |",
        f"| QCV-24 | ``occluded`` bật ở mọi frame | "
        f"**{sum(1 for i in q24['issues'] if 'occluded' in i['issue'])}** | chính |",
    ]

    if q21["items"]:
        lines += ["", "QCV-21 — cặp track cần reviewer chốt:", ""]
        for it in q21["items"][:8]:
            lines.append(f"* `{it['label']}` track #{it['track_a']} ↔ #{it['track_b']} "
                         f"trùng {it['n_frame']} frame (ví dụ f{it['frames'][0]}…f{it['frames'][-1]})")
    if q22["per_track"]:
        lines += ["", "QCV-22 — track có flicker:", ""]
        for tid, v in sorted(q22["per_track"].items())[:8]:
            ch = v["changes"][:3]
            detail = "; ".join(f"f{c['frame']} {c['attr']}: {c['from']}→{c['to']}" for c in ch)
            lines.append(f"* track #{tid} `{v['label']}` — {len(v['changes'])} lần đổi: {detail}")
    if q23["items"]:
        worst = sorted(q23["items"], key=lambda d: -d["jump_px"])[:8]
        lines += ["", "QCV-23 — cú nhảy lớn nhất:", ""]
        for it in worst:
            lines.append(f"* track #{it['track_id']} `{it['label']}` tại f{it['frame']} — "
                         f"nhảy {it['jump_px']} px ({'điểm đặt tay' if it['keyframe'] else 'nội suy'})")
    if q24["issues"]:
        lines += ["", "QCV-24 — vòng đời track cần sửa:", ""]
        for it in q24["issues"][:8]:
            lines.append(f"* track #{it['track_id']} `{it['label']}` — {it['issue']}")
    lines += ["", "> Kết quả sàng lọc tự động. Mỗi mục phải mở CVAT kiểm lại trước khi ghi vào Phiếu QC 2."]
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Kiểm QCV-21…24 trên một tệp CVAT video 1.1")
    ap.add_argument("file", type=Path)
    ap.add_argument("--jump-threshold", type=float, default=10.0)
    ap.add_argument("--dup-threshold", type=float, default=0.6)
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--md", type=Path, default=None)
    args = ap.parse_args(argv)
    P.use_utf8_console()

    if not args.file.exists():
        raise SystemExit(f"Không thấy tệp: {args.file}")
    task = C.read_task(args.file)
    res = analyse(task, args.jump_threshold, args.dup_threshold)

    print(f"\n## QC tự động — {args.file.name}")
    for line in render_markdown(res, args.file.name, args.jump_threshold):
        print(line)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n→ JSON: {args.json}")
    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        block = "\n".join(render_markdown(res, args.file.name, args.jump_threshold))
        with args.md.open("a", encoding="utf-8") as fh:
            fh.write("\n" + block + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
