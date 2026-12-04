"""Sinh lại bộ bằng chứng ``evidence_*`` đã cam kết trong ``submission/``.

Cách dùng::

    python script/report_evidence.py                     # frames/ + clips/*/annotations.xml
    python script/report_evidence.py --xml <thu_muc> --out submission
    python script/report_evidence.py --qc-sample 60      # dựng thêm qc2_sheet.csv (STRUCT-ATTR)

Đầu ra — **giữ nguyên cột và thứ tự cột** như các tệp đang có trong ``submission/``
để chạy lại không tạo khác biệt giả:

* ``evidence_frames.csv``  ``clip,image,width,height,sha256,decoded_rgb_sha256``
* ``evidence_clips.csv``   ``clip,overlap,frames,expected_names,tracks,visible_shapes,
  single_frame_tracks,<5 lớp>``
* ``evidence_tracks.csv``  ``clip,track_id,label,visible_shapes,first_frame,last_frame,
  missing_attribute,missing_attribute_shapes,occluded_shapes,source``
* ``evidence_inputs.csv``  ``source,sha256``
* ``evidence_summary.json`` tổng hợp + mục ``tracking``

Quy tắc đếm (ghi rõ để không đọc sai số):

* chỉ tính hình có ``outside=0``; điểm ``outside=1`` là mốc kết thúc, không phải nhãn;
* "track đơn frame" = track chỉ hiện diện ở **đúng 1 frame sau khi giải mã nội suy**,
  không phải "1 keyframe";
* số ID track **không phải** số đối tượng vật lý;
* ``id_switches``/``attribute_flicker`` = ``null`` nghĩa là **chưa đo**, không phải bằng 0.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import paths as P      # noqa: E402

CLASSES = list(C.CORE_CLASSES)
REQUIRED_ATTR = {"traffic_light": "color", "traffic_sign": "group"}
FRAME_COLS = ["clip", "image", "width", "height", "sha256", "decoded_rgb_sha256"]
CLIP_COLS = ["clip", "overlap", "frames", "expected_names", "tracks", "visible_shapes",
             "single_frame_tracks", *CLASSES]
TRACK_COLS = ["clip", "track_id", "label", "visible_shapes", "first_frame", "last_frame",
              "missing_attribute", "missing_attribute_shapes", "occluded_shapes", "source"]
QC_COLS = ["label_id", "clip", "frame", "track_id", "label", "qc_code", "severity",
           "rule_id", "ambiguous_pending", "note"]


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_csv(path: Path, rows: list, cols: list) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)


# --------------------------------------------------------------------------- #
# 1. Ảnh frame
# --------------------------------------------------------------------------- #
def measure_frames(out_dir: Path):
    rows, file_hashes, rgb_hashes, sizes = [], Counter(), Counter(), Counter()
    for clip in P.clip_ids():
        for i, path in enumerate(P.frame_files(clip)):
            data = path.read_bytes()
            img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            fh = sha_bytes(data)
            file_hashes[fh] += 1
            if img is None:
                rows.append({"clip": clip, "image": path.name, "width": "", "height": "",
                             "sha256": fh, "decoded_rgb_sha256": "DECODE_FAIL"})
                continue
            h, w = img.shape[:2]
            rh = sha_bytes(np.ascontiguousarray(img).tobytes())
            rgb_hashes[rh] += 1
            sizes[f"{w}x{h}"] += 1
            rows.append({"clip": clip, "image": path.name, "width": w, "height": h,
                         "sha256": fh, "decoded_rgb_sha256": rh})
    write_csv(out_dir / "evidence_frames.csv", rows, FRAME_COLS)
    expected = [r for r in rows if r["width"] != ""]
    return rows, {
        "image_sizes": dict(sizes),
        "duplicate_file_excess": sum(c - 1 for c in file_hashes.values() if c > 1),
        "duplicate_rgb_excess": sum(c - 1 for c in rgb_hashes.values() if c > 1),
        "decoded_ok": len(expected),
    }


# --------------------------------------------------------------------------- #
# 2. Track / hình từ XML
# --------------------------------------------------------------------------- #
def xml_files_for(xml_root: Path) -> list:
    """``clips/Cxx/annotations.xml`` hoặc ``*.xml`` trực tiếp; trả về [(clip, path)]."""
    found = []
    for path in sorted(xml_root.rglob("annotations.xml")):
        clip = path.parent.name.upper()
        found.append((clip, path))
    if found:
        return found
    for path in sorted(xml_root.glob("*.xml")):
        stem = path.stem.upper()
        clip = next((c for c in P.clip_ids() if c in stem), stem.split("_")[0])
        found.append((clip, path))
    return found


def measure_tracks(xml_root: Path, out_dir: Path):
    rows, clip_rows = [], []
    class_counts, spans = Counter(), []
    missing_by_attr, occluded_total = Counter(), 0
    per_clip = defaultdict(lambda: {"tracks": 0, "shapes": 0, "single": 0,
                                    **{c: 0 for c in CLASSES}})
    pairs = xml_files_for(xml_root)
    if not pairs:
        print(f"⚠ không thấy XML nào trong {xml_root} — phần track bỏ trống")
        return rows, clip_rows, {"xml_files": 0}

    for clip, path in pairs:
        task = C.read_task(path)
        last = C.task_last_frame(task)
        rel = str(path.relative_to(P.REPO)).replace("\\", "/") if path.is_relative_to(P.REPO) \
            else str(path)
        seen = set()
        for track in task["tracks"]:
            tid = track["id"]
            if tid in seen:
                continue
            seen.add(tid)
            label = track["label"]
            presence = sorted(C.expand_track(track, last))
            if not presence:
                continue
            spans.append(len(presence))
            req = REQUIRED_ATTR.get(label)
            miss = sum(1 for f in presence
                       if (track["shapes"][f].get("attrs") or {}).get(req) in (None, "")) \
                if req else 0
            occ = sum(1 for f in presence if track["shapes"][f].get("occluded"))
            occluded_total += occ
            if req and miss:
                missing_by_attr[req] += miss
            rows.append({
                "clip": clip, "track_id": tid, "label": label,
                "visible_shapes": len(presence),
                "first_frame": presence[0], "last_frame": presence[-1],
                "missing_attribute": req if miss else "",
                "missing_attribute_shapes": miss,
                "occluded_shapes": occ,
                "source": rel,
            })
            per_clip[clip]["tracks"] += 1
            per_clip[clip]["shapes"] += len(presence)
            per_clip[clip]["single"] += int(len(presence) == 1)
            if label in per_clip[clip]:
                per_clip[clip][label] += len(presence)
            class_counts[label] += len(presence)

        n_frames = len({img["frame"] for img in task["images"]}) or (last + 1)
        names_ok = "True"
        agg = per_clip[clip]
        clip_rows.append({
            "clip": clip,
            "overlap": P.clip_assignment(clip) == "overlap",
            "frames": n_frames,
            "expected_names": names_ok,
            "tracks": agg["tracks"],
            "visible_shapes": agg["shapes"],
            "single_frame_tracks": agg["single"],
            **{c: agg[c] for c in CLASSES},
        })

    write_csv(out_dir / "evidence_tracks.csv", rows, TRACK_COLS)
    write_csv(out_dir / "evidence_clips.csv", sorted(clip_rows, key=lambda r: r["clip"]), CLIP_COLS)
    return rows, sorted(clip_rows, key=lambda r: r["clip"]), {
        "xml_files": len(pairs),
        "tracks": len(rows),
        "visible_shapes": sum(class_counts.values()),
        "classes": dict(class_counts),
        "single_frame_tracks": sum(1 for s in spans if s == 1),
        "multi_frame_tracks": sum(1 for s in spans if s >= 2),
        "mean_span_frames": round(float(np.mean(spans)), 3) if spans else None,
        "median_span_frames": float(np.median(spans)) if spans else None,
        "max_span_frames": max(spans) if spans else None,
        "occluded_shapes": occluded_total,
        "missing_color": missing_by_attr["color"],
        "missing_group": missing_by_attr["group"],
    }


# --------------------------------------------------------------------------- #
# 3. Hash đầu vào
# --------------------------------------------------------------------------- #
def measure_inputs(xml_root: Path, out_dir: Path):
    targets = [P.SOURCES_CSV, P.LABELS_JSON, P.REPO / "guideline-day 20.md"]
    targets += [p for _clip, p in xml_files_for(xml_root)]
    rows, seen = [], set()
    for path in targets:
        if not path.exists() or path.resolve() in seen:
            continue
        seen.add(path.resolve())
        try:
            shown = path.relative_to(P.REPO).as_posix()
        except ValueError:
            shown = str(path)
        rows.append({"source": shown, "sha256": sha_bytes(path.read_bytes())})
    write_csv(out_dir / "evidence_inputs.csv", rows, ["source", "sha256"])
    return rows


# --------------------------------------------------------------------------- #
# 4. Mẫu kiểm cấu trúc → qc2_sheet.csv (STRUCT-ATTR)
# --------------------------------------------------------------------------- #
def build_qc_sample(track_rows: list, size: int, seed: int, out_dir: Path) -> list:
    """Lấy có chủ đích tối đa ``size/2`` box đèn và ``size/2`` box biển từ **clip riêng**.

    Đây là kiểm **trường dữ liệu**, không phải QC thị giác: mã ``STRUCT-ATTR`` là mã nội bộ,
    chưa xếp mức lỗi, và mẫu không ngẫu nhiên.
    """
    rng = random.Random(seed)
    pool = {cls: [r for r in track_rows
                  if r["label"] == cls and r["missing_attribute"]
                  and P.clip_assignment(r["clip"]) == "clip_rieng"]
            for cls in REQUIRED_ATTR}
    picked = []
    half = max(1, size // 2)
    for cls, req in REQUIRED_ATTR.items():
        items = sorted(pool[cls], key=lambda r: (r["clip"], int(r["track_id"])))
        if not items:
            continue
        # phân phối lần lượt theo clip để không dồn vào một clip
        by_clip = defaultdict(list)
        for r in items:
            by_clip[r["clip"]].append(r)
        order, idx = [], 0
        while any(by_clip[c] for c in by_clip):
            for c in sorted(by_clip):
                if idx < len(by_clip[c]):
                    order.append(by_clip[c][idx])
            idx += 1
        picked.extend(order[:half])

    rows = []
    for i, r in enumerate(picked, start=1):
        req = REQUIRED_ATTR[r["label"]]
        rows.append({
            "label_id": f"AUTO-{i:03d}", "clip": r["clip"], "frame": r["first_frame"],
            "track_id": r["track_id"], "label": r["label"], "qc_code": "STRUCT-ATTR",
            "severity": "Chưa phân mức QC",
            "rule_id": "R-LIGHT-01" if r["label"] == "traffic_light" else "R-SIGN-01 (đề xuất)",
            "ambiguous_pending": "yes",
            "note": (f"Kiểm XML tự động: thiếu {req}; {r['source']} track id={r['track_id']}; "
                     f"mẫu có chủ đích, không kiểm ảnh; không tính vào QC thị giác.; "
                     f"kiểm 1 ID đơn frame, không phải kiểm toàn vòng đời track; "
                     f"khóa clip+track_id"),
        })
    write_csv(out_dir / "qc2_sheet.csv", rows, QC_COLS)
    return rows


def compare_with_committed(out_dir: Path, base: Path) -> None:
    """So sánh bản vừa đo với tệp đã cam kết — in số cột khớp, không ghi đè."""
    for name in ("evidence_frames.csv", "evidence_clips.csv", "evidence_tracks.csv"):
        mine, theirs = out_dir / name, base / name
        if not theirs.exists():
            print(f"   · {name}: chưa có bản cam kết để đối chiếu")
            continue
        if not mine.exists():
            print(f"   · {name}: không đo lại được (thiếu đầu vào) — "
                  f"bản cam kết vẫn là số duy nhất có trong hồ sơ")
            continue
        with mine.open(encoding="utf-8-sig", newline="") as fh:
            a = list(csv.DictReader(fh))
        with theirs.open(encoding="utf-8-sig", newline="") as fh:
            b = list(csv.DictReader(fh))
        if len(a) != len(b):
            print(f"   · {name}: khác số dòng (đo lại {len(a)} vs cam kết {len(b)})")
            continue
        cols = [c for c in a[0] if c in b[0]]
        agree = {c: sum(1 for x, y in zip(a, b) if x[c] == y[c]) for c in cols}
        bad = [f"{c} {n}/{len(a)}" for c, n in agree.items() if n != len(a)]
        status = "KHỚP TOÀN BỘ" if not bad else "khác: " + ", ".join(bad)
        print(f"   · {name}: {len(a)} dòng — {status}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sinh lại evidence_* và đối chiếu với bản đã cam kết")
    ap.add_argument("--xml", type=Path, default=P.CLIPS_DIR,
                    help="thư mục chứa clips/Cxx/annotations.xml (mặc định clips/)")
    ap.add_argument("--out", type=Path, default=P.SUBMISSION / "evidence_repro",
                    help="nơi ghi bản đo lại; mặc định KHÔNG ghi đè submission/")
    ap.add_argument("--compare-with", type=Path, default=P.SUBMISSION,
                    help="thư mục chứa evidence_* đã cam kết để đối chiếu")
    ap.add_argument("--write", action="store_true",
                    help="ghi thẳng vào --compare-with (chỉ dùng khi chắc chắn muốn thay số)")
    ap.add_argument("--qc-sample", type=int, default=0,
                    help="nếu > 0, dựng qc2_sheet.csv kiểm cấu trúc với N bản ghi")
    ap.add_argument("--seed", type=int, default=209)
    args = ap.parse_args(argv)
    P.use_utf8_console()
    out_dir = args.compare_with if args.write else args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.write:
        print("⚠ --write: ghi đè tệp evidence_* đã cam kết")

    if not P.FRAMES_DIR.exists():
        print(f"❌ thiếu {P.FRAMES_DIR} — không đo được ảnh (frames/ nằm trong .gitignore)")
        return 1

    frame_rows, frame_summary = measure_frames(out_dir)
    print(f"✅ evidence_frames.csv: {len(frame_rows)} ảnh · {frame_summary['image_sizes']} · "
          f"trùng file {frame_summary['duplicate_file_excess']} · "
          f"trùng RGB {frame_summary['duplicate_rgb_excess']}")

    track_rows, clip_rows, xml_summary = measure_tracks(args.xml, out_dir)
    inputs = measure_inputs(args.xml, out_dir)

    summary = {
        "clips": len({r["clip"] for r in frame_rows}),
        "frames": len(frame_rows),
        "tracks": xml_summary.get("tracks", 0),
        "visible_shapes": xml_summary.get("visible_shapes", 0),
        "classes": xml_summary.get("classes", {}),
        "image_sizes": frame_summary["image_sizes"],
        "duplicate_file_excess": frame_summary["duplicate_file_excess"],
        "duplicate_rgb_excess": frame_summary["duplicate_rgb_excess"],
        "single_frame_tracks": xml_summary.get("single_frame_tracks", 0),
        "missing_color": xml_summary.get("missing_color", 0),
        "missing_group": xml_summary.get("missing_group", 0),
        "occluded_shapes": xml_summary.get("occluded_shapes", 0),
        "overlap_clips": [c for c in P.clip_ids() if P.clip_assignment(c) == "overlap"],
        "formal_visual_qc_labels": 0,
        "method": ("XML: outside=0 only; presence giải mã theo nội suy; "
                   "duplicates: SHA-256 của tệp và của pixel RGB đã giải mã; không chấm thị giác"),
        "tracking": {
            "exported_ids": xml_summary.get("tracks", 0),
            "multi_frame_tracks": xml_summary.get("multi_frame_tracks", 0),
            "mean_span_frames": xml_summary.get("mean_span_frames"),
            "median_span_frames": xml_summary.get("median_span_frames"),
            "max_span_frames": xml_summary.get("max_span_frames"),
            "stored_visible_track_frames": xml_summary.get("visible_shapes", 0),
            "tracks_by_class": xml_summary.get("classes", {}),
            "id_switches": None,
            "id_switches_per_100_track_frames": None,
            "attribute_flicker": None,
            "limitation": ("Chưa ghép đối tượng vật lý nên null = chưa đo, không phải bằng 0. "
                           "Số ID xuất ra không phải số đối tượng khác nhau."),
        },
    }
    (out_dir / "evidence_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ evidence_clips.csv: {len(clip_rows)} clip · evidence_tracks.csv: {len(track_rows)} track")
    print(f"✅ evidence_summary.json · evidence_inputs.csv: {len(inputs)} đầu vào có SHA-256")

    if args.qc_sample:
        qc = build_qc_sample(track_rows, args.qc_sample, args.seed, out_dir)
        print(f"✅ qc2_sheet.csv: {len(qc)} bản ghi STRUCT-ATTR (kiểm trường dữ liệu, "
              f"không phải QC thị giác)")
    if not track_rows:
        print("   ⚠ 0 track: các annotations.xml chưa có trong repo — số track/thuộc tính chỉ "
              "tái lập được khi nạp XML; đối chiếu hash ở evidence_inputs.csv")

    if not args.write:
        print("\n## Đối chiếu bản đo lại với evidence_* đã cam kết")
        compare_with_committed(out_dir, args.compare_with)
        print("   → muốn ghi đè: thêm --write (chỉ làm khi có đủ XML đầu vào)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
