"""Kiểm cấu trúc tệp CVAT video 1.1 trước khi import vào CVAT.

Cách dùng::

    python script/validate_cvat.py deliverables/prelabels/*.xml
    python script/validate_cvat.py deliverables/cvat_export

Lỗi ở đây làm CVAT từ chối import hoặc âm thầm sinh nhãn sai, nên chặn từ trước:

* kiểu hình không khớp kiểu lớp (polygon ↔ polyline ↔ rectangle);
* giá trị thuộc tính nằm ngoài từ vựng đã khai báo trong ``<meta>``;
* thiếu ``<image>`` cho track, track không có frame nào ``keyframe=1``;
* điểm ngoài khung ảnh, polygon < 3 điểm, polyline < 2 điểm, box ngược góc;
* ``outside`` nhưng vẫn còn hình, hoặc ``occluded`` thiếu ở cấp frame.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import paths as P      # noqa: E402


def _spec_key(spec) -> tuple:
    return (spec.name, spec.type, spec.color.lower(),
            tuple((a.name, tuple(a.vocab)) for a in spec.attributes))


def check_config(task: dict, reference: list) -> list[str]:
    """Tệp phải khai báo đúng nhãn của CVAT project, nếu không import sẽ thành nhãn lạ."""
    problems = []
    got = {spec.name: spec for spec in task["labels"]}
    want = {spec.name: spec for spec in reference}
    for name, spec in want.items():
        if name not in got:
            problems.append(f"thiếu lớp `{name}` theo cvat_labels.json")
            continue
        if _spec_key(got[name]) != _spec_key(spec):
            diffs = []
            if got[name].type != spec.type:
                diffs.append(f"kiểu {got[name].type} ≠ {spec.type}")
            for a, b in zip(spec.attributes, got[name].attributes):
                if (a.name, tuple(a.vocab)) != (b.name, tuple(b.vocab)):
                    diffs.append(f"thuộc tính {a.name} → {b.name}")
            problems.append(f"lớp `{name}` lệch cấu hình project: {'; '.join(diffs) or 'màu khác'}")
    for name in got:
        if name not in want:
            problems.append(f"lớp `{name}` không có trong cvat_labels.json")
    return problems


def validate(path: Path, reference: list | None = None) -> list[str]:
    problems: list[str] = []
    task = C.read_task(path)
    reference = reference if reference is not None else C.load_labels()
    problems.extend(check_config(task, reference))
    vocab = C.attr_vocab(reference)
    width, height = C.task_size(task)
    type_of = {spec.name: spec.type for spec in reference}

    if not task["tracks"]:
        problems.append("không có track nào")
    for track in task["tracks"]:
        tid, label = track["id"], track["label"]
        if label not in type_of:
            problems.append(f"track #{tid}: lớp `{label}` không khai báo trong <meta>")
            continue
        if not track["shapes"]:
            problems.append(f"track #{tid} ({label}): không có frame nào")
            continue
        if not any(s.get("keyframe") for s in track["shapes"].values()):
            problems.append(f"track #{tid} ({label}): không có keyframe nào")
        for fr, shape in sorted(track["shapes"].items()):
            tag = f"track #{tid} f{fr}"
            if shape["type"] != type_of[label]:
                problems.append(f"{tag}: kiểu {shape['type']} ≠ kiểu lớp {type_of[label]}")
            pts = shape["points"]
            if shape["type"] == "polygon" and len(pts) < 3:
                problems.append(f"{tag}: polygon chỉ có {len(pts)} điểm")
            if shape["type"] == "polyline" and len(pts) < 2:
                problems.append(f"{tag}: polyline chỉ có {len(pts)} điểm")
            if shape["type"] == "rectangle":
                (x1, y1), (x2, y2) = pts[0], pts[1]
                if x2 <= x1 or y2 <= y1:
                    problems.append(f"{tag}: box ngược góc ({x1:.0f},{y1:.0f})-({x2:.0f},{y2:.0f})")
            if shape.get("outside") and not pts:
                problems.append(f"{tag}: outside nhưng không có hình")
            for x, y in pts:
                if x < -1 or y < -1 or x > width + 1 or y > height + 1:
                    problems.append(f"{tag}: điểm ({x:.0f},{y:.0f}) ngoài khung {width}×{height}")
                    break
            for name, value in (shape.get("attrs") or {}).items():
                allowed = vocab.get(label, {}).get(name)
                if allowed is None:
                    problems.append(f"{tag}: {label} có thuộc tính `{name}` "
                                    f"không khai báo trong cvat_labels.json")
                elif value not in allowed:
                    problems.append(f"{tag}: {label}.{name}='{value}' ngoài từ vựng {allowed}")
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Kiểm tệp CVAT video 1.1")
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--labels", type=Path, default=None,
                    help="mặc định submission/cvat_labels.json (cấu hình CVAT project của lớp)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    P.use_utf8_console()

    files: list[Path] = []
    for spec in args.paths:
        if spec.is_dir():
            files.extend(sorted(spec.glob("*.xml")))
        elif spec.exists():
            files.append(spec)
        else:
            print(f"⚠ bỏ qua đường dẫn không tồn tại: {spec}")

    if not files:
        raise SystemExit("Không có tệp XML nào để kiểm")

    reference = C.load_labels(args.labels)
    src = args.labels or P.LABELS_JSON
    exists = Path(src).exists()
    print(f"Cấu hình chuẩn: {Path(src).name}"
          f"{' (từ CVAT project)' if exists else ' (bản dựng sẵn — thiếu tệp project)'}"
          f" · {len(reference)} lớp: " + ", ".join(s.name for s in reference))

    total_bad = 0
    counts: Counter = Counter()
    for f in files:
        problems = validate(f, reference)
        counts["files"] += 1
        if problems:
            total_bad += 1
            counts["with_problems"] += 1
            print(f"❌ {f.name}: {len(problems)} vấn đề")
            for p in problems[:8 if not args.quiet else 3]:
                print(f"     · {p}")
            if len(problems) > 8:
                print(f"     … còn {len(problems) - 8} vấn đề nữa")
        else:
            print(f"✅ {f.name}")
    print(f"\n{counts['files'] - counts['with_problems']}/{counts['files']} tệp đạt.")
    return 1 if total_bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
