"""Đo pre-label acceptance: so tệp pre-label với tệp đã review, đếm accept / edit / delete / missed.

Cách dùng::

    python script/prelabel_acceptance.py deliverables/prelabels/C02_prelabel.xml \\
        deliverables/cvat_export/C02_team-gold.xml --md deliverables/prelabel_report.md

Phân loại theo track (không theo frame — lab yêu cầu đếm "theo từng track"):

* **accept** — track được giữ, hình học gần như nguyên (polyline lệch ≤ ``--tol`` px,
  box/polygon IoU ≥ ``--iou-keep``) và thuộc tính không đổi.
* **edit** — track vẫn còn nhưng phải sửa hình học hoặc thuộc tính.
* **delete** — track pre-label bị xoá vì sai hoặc ngoài phạm vi gán.
* **missed** — track có trong bản review mà pre-label không sinh ra (model bỏ sót).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import compare as K   # noqa: E402
from lib import cvat_xml as C  # noqa: E402
from lib import geom as G      # noqa: E402
from lib import paths as P     # noqa: E402


def _dominant_attrs(task: dict, track_id: int) -> dict:
    attrs: dict = {}
    for track in task["tracks"]:
        if track["id"] == track_id:
            for shape in track["shapes"].values():
                attrs.update(shape.get("attrs", {}))
    return attrs


def _track_frame_count(task: dict, track_id: int) -> int:
    for track in task["tracks"]:
        if track["id"] == track_id:
            return len(C.expand_track(track, C.task_last_frame(task)))
    return 0


def score_pairs(pre: dict, rev: dict, classes=None, thr: float = 0.4) -> dict:
    """Ghớp track pre-label với track review qua từng frame, trả về bảng thống kê."""
    pf_pre, pf_rev = C.per_frame_shapes(pre), C.per_frame_shapes(rev)
    frames = sorted(set(pf_pre) & set(pf_rev))
    cls = K.common_classes(pre, rev, classes)
    hits: Counter = Counter()
    quality: dict = defaultdict(list)
    for label in cls:
        for fr in frames:
            left = [s for s in pf_pre.get(fr, []) if s.get("label") == label]
            right = [s for s in pf_rev.get(fr, []) if s.get("label") == label]
            m = G.match_shapes(left, right, thr)
            for i, j, score in m["pairs"]:
                key = (label, left[i]["track_id"], right[j]["track_id"])
                hits[key] += 1
                extra = {}
                if label in K.POLYLINE_CLASSES:
                    extra["dev"] = G.polyline_deviation(left[i], right[j])["mean_px"]
                quality[key].append((score, extra))
    return {"hits": hits, "quality": quality, "frames": frames, "classes": cls}


def classify(pre: dict, rev: dict, classes=None, thr: float = 0.4, tol: float = 3.0,
             iou_keep: float = 0.98) -> dict:
    sp = score_pairs(pre, rev, classes, thr)
    hits, quality = sp["hits"], sp["quality"]

    pre_ids = {label: [t["id"] for t in pre["tracks"] if t["label"] == label]
               for label in sp["classes"]}
    rev_ids = {label: [t["id"] for t in rev["tracks"] if t["label"] == label]
               for label in sp["classes"]}

    best: dict = {}
    for (label, pid, rid), count in hits.items():
        cur = best.get((label, pid))
        if cur is None or count > cur[1]:
            best[(label, pid)] = (rid, count)

    rows, matched_rev = [], set()
    for label in sp["classes"]:
        for pid in pre_ids[label]:
            n_frames = _track_frame_count(pre, pid)
            pair = best.get((label, pid))
            if pair is None or n_frames == 0 or pair[1] < 0.6 * n_frames:
                rows.append({"label": label, "pre_track": pid, "rev_track": "",
                             "verdict": "delete", "n_frame_match": pair[1] if pair else 0,
                             "detail": "không đủ căn cứ ghớp với bản review"})
                continue
            rid, count = pair
            matched_rev.add((label, rid))
            samples = quality[(label, pid, rid)]
            mean_score = sum(s for s, _ in samples) / len(samples)
            devs = [e["dev"] for _, e in samples if "dev" in e]
            mean_dev = sum(devs) / len(devs) if devs else None
            attrs_same = _dominant_attrs(pre, pid) == _dominant_attrs(rev, rid)
            if label in K.POLYLINE_CLASSES:
                geom_same = mean_dev is not None and mean_dev <= tol
            else:
                geom_same = mean_score >= iou_keep
            verdict = "accept" if (geom_same and attrs_same) else "edit"
            detail = []
            if not geom_same:
                detail.append(f"hình lệch {round(mean_dev, 1) if mean_dev is not None else round(1 - mean_score, 3)}")
            if not attrs_same:
                detail.append("thuộc đổi")
            rows.append({"label": label, "pre_track": pid, "rev_track": rid,
                         "verdict": verdict, "n_frame_match": count,
                         "detail": ", ".join(detail) or "giữ nguyên"})

    for label in sp["classes"]:
        for rid in rev_ids[label]:
            if (label, rid) not in matched_rev:
                rows.append({"label": label, "pre_track": "", "rev_track": rid,
                             "verdict": "missed", "n_frame_match": 0,
                             "detail": "model không sinh track này"})

    tally = {label: Counter() for label in sp["classes"]}
    for r in rows:
        tally[r["label"]][r["verdict"]] += 1
    overall = Counter()
    for c in tally.values():
        overall.update(c)

    def rate(count: int, base: int) -> float:
        return round(count / base, 3) if base else 0.0

    per_class = {}
    for label, c in tally.items():
        pre_total = c["accept"] + c["edit"] + c["delete"]
        per_class[label] = {
            "accept": c["accept"], "edit": c["edit"], "delete": c["delete"],
            "missed": c["missed"],
            "accept_rate": rate(c["accept"], pre_total),
            "edit_rate": rate(c["edit"], pre_total),
            "delete_rate": rate(c["delete"], pre_total),
        }
    pre_total = overall["accept"] + overall["edit"] + overall["delete"]
    return {
        "rows": rows,
        "per_class": per_class,
        "overall": {
            "accept": overall["accept"], "edit": overall["edit"],
            "delete": overall["delete"], "missed": overall["missed"],
            "prelabel_tracks": pre_total,
            "accept_rate": rate(overall["accept"], pre_total),
            "edit_rate": rate(overall["edit"], pre_total),
            "delete_rate": rate(overall["delete"], pre_total),
        },
        "tol_px": tol, "iou_keep": iou_keep, "match_threshold": thr,
    }


def render_markdown(res: dict, pre_name: str, rev_name: str, title: str) -> list[str]:
    o = res["overall"]
    lines = [
        f"### {title}",
        "",
        f"Pre-label `{pre_name}` → bản review `{rev_name}`. "
        f"Ngưỡng: polyline lệch ≤ {res['tol_px']} px, box/polygon IoU ≥ {res['iou_keep']}.",
        "",
        "| Lớp | accept | edit | delete | missed | accept % | edit % | delete % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, s in sorted(res["per_class"].items()):
        lines.append(f"| `{label}` | {s['accept']} | {s['edit']} | {s['delete']} | {s['missed']} | "
                     f"{s['accept_rate']:.0%} | {s['edit_rate']:.0%} | {s['delete_rate']:.0%} |")
    lines.append(f"| **Tổng** | **{o['accept']}** | **{o['edit']}** | **{o['delete']}** | "
                 f"**{o['missed']}** | **{o['accept_rate']:.0%}** | **{o['edit_rate']:.0%}** | "
                 f"**{o['delete_rate']:.0%}** |")
    lines += ["", "Track bị xoá hoặc model bỏ sót (5 dòng đầu, để đưa vào edge-case log):", ""]
    notable = [r for r in res["rows"] if r["verdict"] in ("delete", "missed")][:5]
    for r in notable:
        lines.append(f"* `{r['label']}` pre#{r['pre_track'] or '—'} → review#{r['rev_track'] or '—'} — "
                     f"**{r['verdict']}** ({r['detail']})")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Đo accept / edit / delete / missed của pre-label")
    ap.add_argument("prelabel", type=Path)
    ap.add_argument("reviewed", type=Path)
    ap.add_argument("--classes", nargs="*", default=None)
    ap.add_argument("--tol", type=float, default=3.0, help="ngưỡng chấp nhận lệch polyline (px)")
    ap.add_argument("--iou-keep", type=float, default=0.98)
    ap.add_argument("--match-thr", type=float, default=0.4)
    ap.add_argument("--label", default=None)
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--md", type=Path, default=None)
    args = ap.parse_args(argv)
    P.use_utf8_console()

    for f in (args.prelabel, args.reviewed):
        if not f.exists():
            raise SystemExit(f"Không thấy tệp: {f}")

    res = classify(C.read_task(args.prelabel), C.read_task(args.reviewed),
                   classes=args.classes, thr=args.match_thr, tol=args.tol,
                   iou_keep=args.iou_keep)
    title = args.label or f"{args.prelabel.stem} → {args.reviewed.stem}"

    print(f"\n## Pre-label acceptance — {title}")
    for line in render_markdown(res, args.prelabel.name, args.reviewed.name, title):
        print(line)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, ensure_ascii=False, indent=2, default=str),
                             encoding="utf-8")
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=["label", "pre_track", "rev_track",
                                                    "verdict", "n_frame_match", "detail"])
            writer.writeheader()
            writer.writerows(res["rows"])
    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        block = "\n".join(render_markdown(res, args.prelabel.name, args.reviewed.name, title))
        with args.md.open("a", encoding="utf-8") as fh:
            fh.write("\n" + block + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
