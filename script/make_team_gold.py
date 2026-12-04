"""Ghép nhãn của several annotator thành bản team-gold dự thảo + danh sách ca cần chốt.

Cách dùng::

    python script/make_team_gold.py --clip C02 deliverables/cvat_export/C02_A.xml \\
        deliverables/cvat_export/C02_B.xml
    python script/make_team_gold.py --clip C02 A.xml B.xml C.xml --min-support 2

Reviewer không chấm từng pixel: script này gom mọi nhãn của các annotator theo
frame, cluster chúng lại, lấy hình trung bình và thuộc tính đa số, rồi xuất
team-gold dự thảo. Những cụm mà chỉ một người vẽ (hoặc người vẽ khác thuộc tính)
được ghi ra ``disputed_<clip>.csv`` để reviewer chốt trong Task 6 — đó chính là
nguồn của edge-case log.

Sau khi reviewer sửa trực tiếp trong CVAT, xuất tệp cuối và đổi tên thành
``<clip>_team-gold.xml``.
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

from lib import cvat_xml as C   # noqa: E402
from lib import geom as G       # noqa: E402
from lib import paths as P      # noqa: E402
import prelabel as PL           # noqa: E402

SIM_THR = 0.5


def _vote(values: list) -> str:
    votes = Counter(v for v in values if v not in (None, ""))
    if not votes:
        return "unknown"
    top = votes.most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return "unknown"                 # hoà phiếu → để trống, đưa vào danh sách chốt
    return top[0][0]


def cluster_frame(shapes: list, thr: float = SIM_THR) -> list:
    """Gom nhãn cùng lớp trong một frame thành các cụm (đại diện = thành viên đầu tiên)."""
    clusters: list = []
    for shape in shapes:
        target = None
        for c in clusters:
            if G.similarity(c["rep"], shape) >= thr:
                target = c
                break
        if target is None:
            clusters.append({"rep": shape, "members": [shape]})
        else:
            target["members"].append(shape)
    return clusters


def consensus(cluster: list) -> dict:
    """Hình trung bình + thuộc tính đa số của một cụm, kèm số người đồng tình."""
    types = {s["type"] for s in cluster}
    base_type = types.pop() if len(types) == 1 else "polygon"
    points = G.average_geometry(cluster)
    attr_names = set()
    for s in cluster:
        attr_names.update((s.get("attrs") or {}).keys())
    attrs = {name: _vote([s.get("attrs", {}).get(name) for s in cluster]) for name in attr_names}
    occluded = _vote(["true" if s.get("occluded") else "false" for s in cluster]) == "true"
    return {"type": base_type, "points": points, "attrs": attrs, "occluded": occluded}


def merge(tasks: list[dict], min_support: int, thr: float = SIM_THR):
    """Trả về ({frame: {label: [Shape]}}, danh sách ca cần chốt)."""
    per_frame = [C.per_frame_shapes(t) for t in tasks]
    frames = sorted(set().union(*[set(pf) for pf in per_frame]))
    labels = sorted({s.get("label", "") for pf in per_frame for lst in pf.values() for s in lst})

    merged: dict = {}
    disputed: list = []
    for fr in frames:
        by_label: dict = defaultdict(list)
        for src, pf in enumerate(per_frame):
            for shape in pf.get(fr, []):
                if shape.get("label"):
                    by_label[shape["label"]].append(dict(shape, _src=src))
        merged[fr] = {}
        for label, shapes in by_label.items():
            kept = []
            for cluster in cluster_frame(shapes, thr):
                members = cluster["members"]
                sources = {m["_src"] for m in members}
                shape = consensus(members)
                support = len(sources)
                if support >= min_support:
                    kept.append(shape)
                attrs_conflict = any(
                    len({(m.get("attrs") or {}).get(k) for m in members}) > 1
                    for k in shape["attrs"]
                )
                if support < len(tasks) or attrs_conflict:
                    for name, value in shape["attrs"].items():
                        if value == "unknown" and len(members) > 0 and attrs_conflict:
                            disputed.append({
                                "frame": fr, "label": label, "issue": f"thuộc tính {name} bất đồng",
                                "support": support, "n_members": len(members),
                                "points": round(len(shape["points"]), 1),
                            })
                    if support < len(tasks):
                        disputed.append({
                            "frame": fr, "label": label,
                            "issue": f"chỉ {support}/{len(tasks)} người vẽ",
                            "support": support, "n_members": len(members),
                            "points": round(len(shape["points"]), 1),
                        })
            merged[fr][label] = kept
    return merged, disputed


def aggregate_disputes(disputed: list) -> list:
    """Gom các ca bất đồng theo (lớp, loại vấn đề) cho reviewer dễ đọc."""
    buckets: dict = {}
    for row in disputed:
        key = (row["label"], row["issue"])
        b = buckets.setdefault(key, {"label": row["label"], "issue": row["issue"],
                                    "support": row["support"], "frames": []})
        b["frames"].append(row["frame"])
    out = []
    for b in buckets.values():
        frames = sorted(set(b["frames"]))
        out.append({
            "label": b["label"], "issue": b["issue"],
            "n_frame": len(frames), "support": b["support"],
            "frames_vi_du": ",".join(str(f) for f in frames[:6]),
        })
    return sorted(out, key=lambda d: (-d["n_frame"], d["label"]))


def assemble(merged: dict, width: int, min_dev: float) -> list:
    """Dựng track từ cụm đã đồng thuận, dùng cùng quy tắc ghớp với pre-label."""
    last_frame = max(merged) if merged else 0
    by_label = {label: {f: merged[f].get(label, []) for f in merged} for label in PL.CLASS_ORDER}
    tracks = []
    tracks += PL.build_drivable_track(
        {f: (by_label["drivable"][f] or [None])[0] for f in merged}, last_frame, min_dev)
    tracks += PL.build_lane_tracks(by_label["lane"], width, last_frame, min_dev)
    tracks += PL.build_curb_tracks(by_label["road_curb"], last_frame, min_dev)
    for label in ("traffic_light", "traffic_sign"):
        tracks += PL.build_box_tracks(by_label[label], label, width, last_frame, min_dev)
    for tid, track in enumerate(tracks):
        track["id"] = tid
    return tracks


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Dựng team-gold dự thảo từ nhiều bản gán")
    ap.add_argument("--clip", required=True)
    ap.add_argument("files", type=Path, nargs="+")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--min-support", type=int, default=1,
                    help="số người tối thiểu phải vẽ một cụm thì nó mới vào gold")
    ap.add_argument("--sim-thr", type=float, default=SIM_THR)
    ap.add_argument("--min-dev", type=float, default=4.0)
    ap.add_argument("--disputed", type=Path, default=None)
    args = ap.parse_args(argv)
    P.use_utf8_console()

    tasks = []
    for f in args.files:
        if not f.exists():
            raise SystemExit(f"Không thấy tệp: {f}")
        tasks.append(C.read_task(f))
    width, height = C.task_size(tasks[0])

    merged, disputed = merge(tasks, args.min_support, args.sim_thr)
    tracks = [t for t in assemble(merged, width, args.min_dev) if t["shapes"]]

    gold = C.new_task(f"{args.clip} · team-gold (dự thảo)", C.default_labels())
    gold["tracks"] = tracks
    out = args.out or (P.EXPORT_DIR / f"{args.clip}_team-gold.xml")
    C.write_task(gold, out, frame_rate=5.0)

    print(f"\n✅ team-gold dự thảo: {len(tracks)} track · {len(merged)} frame → {out}")
    per_class = Counter(t["label"] for t in tracks)
    print("   " + " · ".join(f"{k}: {v}" for k, v in sorted(per_class.items())))

    disp_path = args.disputed or (P.METRICS_DIR / f"disputed_{args.clip}.csv")
    disp_path.parent.mkdir(parents=True, exist_ok=True)
    rows = aggregate_disputes(disputed)
    if rows:
        with disp_path.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=["label", "issue", "n_frame",
                                                    "support", "frames_vi_du"])
            writer.writeheader()
            writer.writerows(rows)
        total_frames = sum(r["n_frame"] for r in rows)
        print(f"   ⚠ {len(rows)} nhóm ca cần chốt ({total_frames} frame) → {disp_path.name}")
        for r in rows[:6]:
            print(f"     · `{r['label']}` — {r['issue']} ({r['n_frame']} frame, "
                  f"ví dụ f{r['frames_vi_du'].replace(',', ', f')})")
    else:
        print("   không có ca bất đồng nào ở ngưỡng này")

    (disp_path.with_suffix(".json")).write_text(
        json.dumps({"clip": args.clip, "tracks": len(tracks),
                    "per_class": dict(per_class), "disputed_groups": rows,
                    "disputed_frame_events": len(disputed)},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"   (cần đổi tên tệp sau khi reviewer sửa trong CVAT: {args.clip}_team-gold.xml)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
