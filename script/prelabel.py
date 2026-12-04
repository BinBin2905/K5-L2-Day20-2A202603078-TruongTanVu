"""Chạy pipeline pre-label dự phòng trên gói clip Day 20, xuất CVAT for video 1.1.

Cách dùng::

    python script/prelabel.py                      # mọi clip trong frames/
    python script/prelabel.py --clips C02 C06      # chỉ hai clip overlap
    python script/prelabel.py --debug              # thêm ảnh overlay để mắt kiểm

Kết quả: ``deliverables/prelabels/<clip>_prelabel.xml`` (import được vào CVAT),
``prelabel_manifest.csv`` (một dòng / track) và ``prelabel_summary.json``.

Đây là phương án pre-label "heuristic OpenCV" theo mục 4.4 của lab — dùng khi
không chạy được YOLOP / SAM. Hình vẽ cố tình không hoàn chỉnh: annotator vẫn
phải đo accept / edit / delete ở Task 2.

Cách ghép track (mỗi lớp một "neo" ổn định riêng):

* ``drivable`` — một vùng liên tục cả clip, ghớp bằng IoU polygon.
* ``road_curb`` — bó vỉa trái/phải, ghớp theo thuộc tính ``side``.
* ``lane`` — gom cụm theo hoành độ điểm gần camera nhất; với camera hướng
  trước, chỗ vạch thoát ra ở đáy ảnh gần như không đổi khi xe chạy.
* ``traffic_light`` / ``traffic_sign`` — ghớp bằng box, dùng IoU hoặc khoảng
  cách tâm (box nhỏ rất dễ tụt IoU giữa hai frame).

Khoảng trống lớn hơn ``max_gap`` frame thì track bị cắt và mở track mới — đó là
ID switch mà Task 4 phải đo và Task 5 phải ra quy tắc xử lý.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import detect as D     # noqa: E402
from lib import geom as G       # noqa: E402
from lib import overlay as O    # noqa: E402
from lib import paths as P      # noqa: E402

# max_gap = số frame liên tiếp không thấy đối tượng trước khi cắt track.
CLASS_RULES = {
    "drivable": {"thr": 0.20, "max_gap": 999},
    "lane": {"thr": 0.40, "max_gap": 5, "cluster_tol": 0.06},
    "road_curb": {"thr": 0.45, "max_gap": 8},
    "traffic_light": {"thr": 0.30, "max_gap": 4},
    "traffic_sign": {"thr": 0.30, "max_gap": 4},
}
CLASS_ORDER = ("drivable", "lane", "road_curb", "traffic_light", "traffic_sign")


# --------------------------------------------------------------------------- #
# Điểm giống nhau giữa hai frame
# --------------------------------------------------------------------------- #
def box_similarity(a: dict, b: dict, width: int) -> float:
    """IoU hoặc gần tâm — box nhỏ trôi vài pixel vẫn phải cùng một track."""
    score = G.box_iou(a, b)
    (ax1, ay1), (ax2, ay2) = a["points"]
    (bx1, by1), (bx2, by2) = b["points"]
    dist = math.hypot((ax1 + ax2 - bx1 - bx2) / 2.0, (ay1 + ay2 - by1 - by2) / 2.0)
    near = max(0.0, 1.0 - dist / (0.035 * width))
    return max(score, 0.9 * near)


def _deviation(a: dict, b: dict) -> float:
    """Độ lệch hình học trung bình giữa hai frame của cùng một track (px)."""
    if a["type"] == b["type"] and len(a["points"]) == len(b["points"]):
        d = [math.hypot(ax - bx, ay - by)
             for (ax, ay), (bx, by) in zip(a["points"], b["points"])]
        return sum(d) / len(d) if d else 0.0
    ra, rb = G.resample(a["points"], 32), G.resample(b["points"], 32)
    return float(np.linalg.norm(ra - rb, axis=1).mean())


def _changed(a: dict, b: dict) -> bool:
    return a.get("occluded") != b.get("occluded") or a.get("attrs") != b.get("attrs")


# --------------------------------------------------------------------------- #
# Dựng track từ phát hiện theo frame
# --------------------------------------------------------------------------- #
def _split_gaps(members: list, max_gap: int) -> list:
    """Chặn các ``(frame, shape)`` thành track con khi khoảng trống quá dài."""
    members = sorted(members, key=lambda m: m[0])
    chunks, cur = [], []
    for entry in members:
        if cur and entry[0] - cur[-1][0] > max_gap:
            chunks.append(cur)
            cur = []
        cur.append(entry)
    if cur:
        chunks.append(cur)
    return chunks


def _finalize(label: str, members: list, last_frame: int, min_dev: float) -> dict:
    """Chọn keyframe, frame còn lại để CVAT nội suy; đóng track khi hết thấy."""
    members = sorted(members, key=lambda m: m[0])
    frames = [f for f, _ in members]
    shapes: dict[int, dict] = {}
    prev: dict | None = None
    for f, raw in members:
        s = dict(raw)
        s.setdefault("attrs", {})
        s.setdefault("occluded", False)
        s["outside"] = False
        s["keyframe"] = 1
        if prev is None or f == frames[-1] or _changed(prev, s) or _deviation(prev, s) > min_dev:
            shapes[f] = s
            prev = s
    track = {"id": None, "label": label, "source": "auto", "shapes": shapes,
             "n_det": len(members)}
    if frames[-1] < last_frame:
        tail = dict(shapes[frames[-1]])
        tail["outside"] = True
        tail["keyframe"] = 1
        shapes[frames[-1] + 1] = tail
        track["closed"] = "het_frame_thay"
    else:
        track["closed"] = "den_het_clip"
    return track


def build_drivable_track(by_frame: dict, last_frame: int, min_dev: float) -> list:
    rule = CLASS_RULES["drivable"]
    chunks: list = []
    for fr in sorted(by_frame):
        shape = by_frame[fr]
        if shape is None:
            continue
        if chunks:
            last_fr, last_shape = chunks[-1][-1]
            if fr - last_fr <= rule["max_gap"] and G.iou(last_shape, shape) >= rule["thr"]:
                chunks[-1].append((fr, shape))
                continue
        chunks.append([(fr, shape)])
    return [_finalize("drivable", c, last_frame, min_dev) for c in chunks]


def build_curb_tracks(by_frame: dict, last_frame: int, min_dev: float) -> list:
    """road_curb: ghớp theo cạnh bó vỉa trái/phải, không theo hình học."""
    rule = CLASS_RULES["road_curb"]
    sides: dict = {}
    for fr in sorted(by_frame):
        for shape in by_frame[fr]:
            side = shape.get("attrs", {}).get("side", "unknown")
            sides.setdefault(side, []).append((fr, shape))
    out = []
    for members in sides.values():
        for chunk in _split_gaps(members, rule["max_gap"]):
            out.append(_finalize("road_curb", chunk, last_frame, min_dev))
    return sorted(out, key=lambda t: min(t["shapes"]))


def build_lane_tracks(by_frame: dict, width: int, last_frame: int, min_dev: float) -> list:
    """lane: gom cụm theo hoành độ điểm gần camera, rồi cắt theo khoảng trống frame."""
    rule = CLASS_RULES["lane"]
    tol = rule["cluster_tol"] * width
    clusters: list = []
    for fr in sorted(by_frame):
        for shape in by_frame[fr]:
            if not shape["points"]:
                continue
            bottom_x = shape["points"][0][0]
            target = None
            for c in clusters:
                if abs(bottom_x - c["ref_x"]) <= tol:
                    target = c
                    break
            if target is None:
                clusters.append({"ref_x": float(bottom_x), "members": [(fr, shape)]})
            else:
                target["members"].append((fr, shape))
                k = len(target["members"])
                target["ref_x"] += (bottom_x - target["ref_x"]) / k

    out = []
    for c in clusters:
        best: dict = {}
        for fr, shape in c["members"]:
            if fr not in best or shape.get("area", 0) > best[fr].get("area", 0):
                best[fr] = shape
        for chunk in _split_gaps(list(best.items()), rule["max_gap"]):
            out.append(_finalize("lane", chunk, last_frame, min_dev))
    return sorted(out, key=lambda t: min(t["shapes"]))


def build_box_tracks(by_frame: dict, label: str, width: int,
                     last_frame: int, min_dev: float) -> list:
    """traffic_light / traffic_sign: ghớp tuần tự bằng box_similarity."""
    rule = CLASS_RULES[label]
    tracks: list = []
    for fr in sorted(by_frame):
        dets = list(by_frame[fr])
        used = set()
        for t in tracks:
            last_fr, last_shape = t[-1]
            if fr - last_fr > rule["max_gap"]:
                continue
            best_j, best_score = -1, 0.0
            for j, d in enumerate(dets):
                if j in used:
                    continue
                score = box_similarity(last_shape, d, width)
                if score > best_score:
                    best_j, best_score = j, score
            if best_j >= 0 and best_score >= rule["thr"]:
                t.append((fr, dets[best_j]))
                used.add(best_j)
        for j, d in enumerate(dets):
            if j not in used:
                tracks.append([(fr, d)])
    out = []
    for t in tracks:
        for chunk in _split_gaps(t, rule["max_gap"]):
            out.append(_finalize(label, chunk, last_frame, min_dev))
    return sorted(out, key=lambda tr: min(tr["shapes"]))


# --------------------------------------------------------------------------- #
# Một frame / một clip
# --------------------------------------------------------------------------- #
def assign_lane_positions(lanes: list, width: int) -> None:
    """Gán ``position`` L1/R1/L2/R2/other theo thứ tự vạch tính từ trục camera.

    CVAT project của lớp không có trường "trái/phải" mà có vị trí so với làn đang
    đi: vạch sát trục nhất bên trái = L1, bên phải = R1; vạch kế tiếp = L2/R2;
    còn lại = other.
    """
    if not lanes:
        return
    center = width / 2.0
    left = [l for l in lanes if l["points"][0][0] < center]
    right = [l for l in lanes if l["points"][0][0] >= center]
    for rank, lane in enumerate(sorted(left, key=lambda d: abs(d["points"][0][0] - center))):
        lane["attrs"]["position"] = ("L1", "L2", "other")[min(rank, 2)]
    for rank, lane in enumerate(sorted(right, key=lambda d: abs(d["points"][0][0] - center))):
        lane["attrs"]["position"] = ("R1", "R2", "other")[min(rank, 2)]


def detect_frame(img: np.ndarray) -> dict:
    """Phát hiện mọi lớp trên một frame, trả về ``{label: [Shape]}``."""
    road = D.road_mask(img)
    occluder = D.vehicle_mask(img)

    by_label: dict = {label: [] for label in CLASS_ORDER}
    dr = D.detect_drivable(road)
    if dr:
        by_label["drivable"].append(dr)
    by_label["road_curb"].extend(D.detect_curbs(road))
    lanes = D.detect_lanes(img, road)
    assign_lane_positions(lanes, img.shape[1])
    by_label["lane"].extend(lanes)
    lights = D.detect_lights(img)
    by_label["traffic_light"].extend(lights)
    by_label["traffic_sign"].extend(D.detect_signs(img, lights, occluder))

    for shapes in by_label.values():
        for s in shapes:
            s["occluded"] = D.occluded_by(s, occluder)
            s.setdefault("attrs", {})
    return by_label


def assemble(by_frame: list, width: int, min_dev: float) -> list:
    """Ghép phát hiện theo frame thành các track có ID đánh số toàn clip."""
    last_frame = len(by_frame) - 1
    tracks = []
    tracks += build_drivable_track(
        {f: (b["drivable"][0] if b.get("drivable") else None) for f, b in enumerate(by_frame)},
        last_frame, min_dev)
    tracks += build_lane_tracks(
        {f: b.get("lane", []) for f, b in enumerate(by_frame)}, width, last_frame, min_dev)
    tracks += build_curb_tracks(
        {f: b.get("road_curb", []) for f, b in enumerate(by_frame)}, last_frame, min_dev)
    for label in ("traffic_light", "traffic_sign"):
        tracks += build_box_tracks(
            {f: b.get(label, []) for f, b in enumerate(by_frame)},
            label, width, last_frame, min_dev)
    for tid, track in enumerate(tracks):
        track["id"] = tid
    return tracks


def run_clip(clip: str, out_dir: Path, min_dev: float, limit: int | None,
             debug_dir: Path | None = None) -> dict:
    files = P.frame_files(clip)
    if limit:
        files = files[:limit]
    if not files:
        print(f"  ⚠ {clip}: không có frame, bỏ qua")
        return {"clip": clip, "tracks": 0, "frames": 0, "per_class": {}, "track_rows": []}

    first = cv2.imread(str(files[0]))
    if first is None:
        print(f"  ⚠ {clip}: không đọc được {files[0].name}")
        return {"clip": clip, "tracks": 0, "frames": 0, "per_class": {}, "track_rows": []}
    height, width = first.shape[:2]

    by_frame, debug_items = [], []
    for fr, path in enumerate(files):
        img = first if fr == 0 else cv2.imread(str(path))
        if img is None:
            by_frame.append({})
            continue
        by_label = detect_frame(img)
        by_frame.append(by_label)
        if debug_dir is not None and fr in (0, len(files) // 2, len(files) - 1):
            shapes = [dict(s, label=label) for label, lst in by_label.items() for s in lst]
            debug_items.append((f"{clip} f{fr:02d}  {len(shapes)} nhãn",
                                O.draw_overlay(img, shapes)))

    tracks = [t for t in assemble(by_frame, width, min_dev) if t["shapes"]]
    task = C.new_task(f"{clip} · pre-label heuristic Road v2.0", C.default_labels())
    task["images"] = [
        {"id": i, "frame": i, "filename": P.frame_name(clip, i + 1),
         "width": width, "height": height} for i in range(len(files))
    ]
    task["tracks"] = tracks
    xml_path = out_dir / f"{clip}_prelabel.xml"
    C.write_task(task, xml_path, frame_rate=5.0)

    if debug_dir is not None and debug_items:
        debug_dir.mkdir(parents=True, exist_ok=True)
        O.contact_sheet(debug_items, debug_dir / f"{clip}_prelabel_overlay.jpg", cols=3)

    return {
        "clip": clip,
        "assignment": P.clip_assignment(clip),
        "scene": P.clip_scene(clip),
        "frames": len(files),
        "size": f"{width}x{height}",
        "xml": str(xml_path.relative_to(P.REPO)),
        "tracks": len(tracks),
        "per_class": {label: sum(1 for t in tracks if t["label"] == label) for label in CLASS_ORDER},
        "track_rows": [track_row(clip, t) for t in tracks],
    }


def track_row(clip: str, track: dict) -> dict:
    keys = sorted(track["shapes"])
    inside = [f for f in keys if not track["shapes"][f]["outside"]]
    attrs: dict = {}
    for f in keys:
        attrs.update(track["shapes"][f].get("attrs", {}))
    span = (max(inside) - min(inside) + 1) if inside else 0
    return {
        "clip": clip,
        "track_id": track["id"],
        "label": track["label"],
        "first_frame": min(keys) if keys else "",
        "last_frame": max(inside) if inside else "",
        "so_keyframe": len(keys),
        "frame_hien_dien": span,
        "frame_noi_suy": span - len(keys),
        "so_frame_occluded": sum(1 for f in inside if track["shapes"][f].get("occluded")),
        "ket_thuc": track.get("closed", ""),
        "thuoc_tinh": ";".join(f"{k}={v}" for k, v in sorted(attrs.items())),
    }


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pre-label heuristic → CVAT for video 1.1")
    ap.add_argument("--clips", nargs="*", default=None, help="mặc định: mọi clip trong frames/")
    ap.add_argument("--out", type=Path, default=P.PRELABEL_DIR)
    ap.add_argument("--min-dev", type=float, default=4.0,
                    help="độ lệch px tối thiểu để đặt thêm keyframe")
    ap.add_argument("--limit", type=int, default=None, help="giới hạn số frame/clip (kiểm nhanh)")
    ap.add_argument("--debug", action="store_true", help="ghi ảnh overlay vào deliverables/evidence")
    args = ap.parse_args(argv)
    P.use_utf8_console()

    clips = args.clips or P.clip_ids()
    args.out.mkdir(parents=True, exist_ok=True)
    debug_dir = P.EVIDENCE_DIR / "prelabel_debug" if args.debug else None

    summaries, rows = [], []
    for clip in clips:
        info = run_clip(clip, args.out, args.min_dev, args.limit, debug_dir)
        rows.extend(info.pop("track_rows", []))
        summaries.append(info)
        per = " ".join(f"{k}:{v}" for k, v in info.get("per_class", {}).items())
        print(f"  ✓ {clip} ({info.get('assignment','?')}) — {info['tracks']} track | {per}")

    manifest = args.out / "prelabel_manifest.csv"
    if rows:
        with manifest.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    payload = {
        "tool": "script/prelabel.py — heuristic OpenCV, pipeline dự phòng mục 4.4",
        "labels": list(CLASS_ORDER),
        "rules": CLASS_RULES,
        "clips": summaries,
        "totals": {
            "clips": len(summaries),
            "frames": sum(s.get("frames", 0) for s in summaries),
            "tracks": sum(s.get("tracks", 0) for s in summaries),
            "per_class": {label: sum(s.get("per_class", {}).get(label, 0) for s in summaries)
                          for label in CLASS_ORDER},
        },
    }
    (args.out / "prelabel_summary.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n✅ {len(summaries)} clip / {payload['totals']['tracks']} track → {args.out}")
    print(f"   manifest: {manifest.name}, summary: prelabel_summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
