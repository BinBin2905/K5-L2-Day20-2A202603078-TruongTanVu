"""So sánh hai bản gán nhãn video: F1 theo lớp, độ lệch polyline, kappa, ID switch, flicker."""

from __future__ import annotations

from collections import Counter, defaultdict

from . import cvat_xml as C
from . import geom as G

POLYLINE_CLASSES = ("lane", "road_curb")


def load(path) -> dict:
    return C.read_task(path)


def sample_frames(frames: list[int], n: int | None) -> list[int]:
    """Chọn ``n`` frame cách đều (lab: đo đồng thuận trên 10 frame cách đều)."""
    if not n or n >= len(frames) or len(frames) <= 1:
        return list(frames)
    step = (len(frames) - 1) / (n - 1)
    picked = {round(i * step) for i in range(n)}
    return [frames[i] for i in sorted(picked)]


def _by_class(shapes: list) -> dict:
    out: dict = defaultdict(list)
    for s in shapes:
        out[s.get("label", "")].append(s)
    return dict(out)


def common_classes(a: dict, b: dict, restrict=None) -> list[str]:
    labels_a = {t["label"] for t in a["tracks"]}
    labels_b = {t["label"] for t in b["tracks"]}
    labels = sorted((labels_a | labels_b) - {"", None})
    if restrict:
        labels = [x for x in labels if x in restrict]
    return labels


def compare(task_a: dict, task_b: dict, classes=None, iou_thr: float = 0.5,
            n_frames: int | None = None) -> dict:
    """Đo đồng thuận liên annotator giữa hai tệp CVAT video 1.1."""
    pf_a, pf_b = C.per_frame_shapes(task_a), C.per_frame_shapes(task_b)
    frames = sample_frames(sorted(set(pf_a) | set(pf_b)), n_frames)
    cls = common_classes(task_a, task_b, classes)

    per_class: dict = {}
    attr_pairs: dict = defaultdict(lambda: defaultdict(list))
    track_pairs: list = []

    for label in cls:
        tp = fp = fn = 0
        devs: list[float] = []
        for fr in frames:
            left = [s for s in pf_a.get(fr, []) if s.get("label") == label]
            right = [s for s in pf_b.get(fr, []) if s.get("label") == label]
            m = G.match_shapes(left, right, iou_thr)
            tp += len(m["pairs"])
            fp += len(m["right_only"])
            fn += len(m["left_only"])
            for i, j, _score in m["pairs"]:
                a, b = left[i], right[j]
                if a.get("track_id") is not None and b.get("track_id") is not None:
                    track_pairs.append((a["track_id"], b["track_id"]))
                for name in set(a.get("attrs", {})) | set(b.get("attrs", {})):
                    attr_pairs[label][name].append(
                        (a.get("attrs", {}).get(name), b.get("attrs", {}).get(name)))
                if label in POLYLINE_CLASSES and a["type"] == "polyline" == b["type"]:
                    devs.append(G.polyline_deviation(a, b)["mean_px"])
        stats = G.precision_recall_f1(tp, fp, fn)
        stats["n_frame_xet"] = len(frames)
        if devs:
            devs.sort()
            stats["deviation_mean_px"] = round(sum(devs) / len(devs), 2)
            stats["deviation_p90_px"] = round(devs[min(len(devs) - 1, int(0.9 * len(devs)))], 2)
            stats["deviation_pairs"] = len(devs)
            stats["deviation_ok_5px"] = sum(1 for d in devs if d <= 5.0)
        per_class[label] = stats

    kappa = {
        label: {
            name: {"kappa": (None if (k := G.cohen_kappa(pairs)) is None else round(k, 3)),
                   "n": len(pairs),
                   "agreement": round(sum(1 for x, y in pairs if x == y) / len(pairs), 3)
                   if pairs else None}
            for name, pairs in sorted(attr_pairs[label].items())
            if len(pairs) >= 2
        }
        for label in cls
    }
    kappa = {label: vals for label, vals in kappa.items() if vals}

    return {
        "frames_used": len(frames),
        "classes": cls,
        "iou_threshold": iou_thr,
        "per_class": per_class,
        "kappa": kappa,
        "id_switch": id_switch(track_pairs),
        "n_shapes_a": sum(len(v) for v in pf_a.values()),
        "n_shapes_b": sum(len(v) for v in pf_b.values()),
    }


def id_switch(track_pairs: list) -> dict:
    """Đếm ID switch: cùng một vật thể nhưng hai người gán ID khác nhau.

    Lấy ánh xạ "chủ đạo" của mỗi track phía A, rồi đếm các cặp khớp đi ngược
    ánh xạ đó (cộng cả chiều ngược lại).
    """
    if not track_pairs:
        return {"a_to_b": 0, "b_to_a": 0, "matched_pairs": 0}

    def switches(pairs: list, key: int, val: int) -> int:
        table = defaultdict(Counter)
        for x in pairs:
            table[x[key]][x[val]] += 1
        dominant = {k: c.most_common(1)[0][0] for k, c in table.items()}
        return sum(1 for x in pairs if dominant[x[key]] != x[val])

    return {
        "a_to_b": switches(track_pairs, 0, 1),
        "b_to_a": switches(track_pairs, 1, 0),
        "matched_pairs": len(track_pairs),
    }


# --------------------------------------------------------------------------- #
# Chỉ số đo trên một tệp duy nhất (flicker, mượt hình, vòng đời track)
# --------------------------------------------------------------------------- #
def track_frames(task: dict) -> dict:
    """``{track_id: [(frame, shape), …]}`` sau nội suy, theo thứ tự frame."""
    last = C.task_last_frame(task)
    out = {}
    for track in task["tracks"]:
        exp = C.expand_track(track, last)
        out[track["id"]] = (track["label"], [(f, exp[f]) for f in sorted(exp)])
    return out


def flicker(task: dict) -> dict:
    """Số lần thuộc tính đổi giữa hai frame liền kề (QCV-22)."""
    per_track = {}
    total_changes = total_steps = 0
    for tid, (label, seq) in track_frames(task).items():
        changes = []
        for (f1, s1), (f2, s2) in zip(seq, seq[1:]):
            if f2 - f1 != 1:
                continue
            total_steps += 1
            for name in set(s1.get("attrs", {})) | set(s2.get("attrs", {})):
                v1, v2 = s1.get("attrs", {}).get(name), s2.get("attrs", {}).get(name)
                if v1 != v2:
                    changes.append({"frame": f2, "attr": name, "from": v1, "to": v2})
                    total_changes += 1
        if changes:
            per_track[tid] = {"label": label, "changes": changes}
    rate = total_changes / total_steps if total_steps else 0.0
    return {"changes": total_changes, "adjacent_pairs": total_steps,
            "rate": round(rate, 4), "per_track": per_track}


def geometry_jumps(task: dict, threshold: float = 10.0) -> dict:
    """Độ nhảy hình học giữa hai frame liền kề (QCV-23)."""
    flagged = []
    dists = []
    for tid, (label, seq) in track_frames(task).items():
        for (f1, s1), (f2, s2) in zip(seq, seq[1:]):
            if f2 - f1 != 1:
                continue
            jump = G.point_jump(s1, s2)
            dists.append(jump)
            if jump > threshold:
                flagged.append({"track_id": tid, "label": label, "frame": f2,
                                "jump_px": round(jump, 2),
                                "keyframe": bool(s2.get("keyframe"))})
    dists.sort()
    return {
        "count": len(flagged),
        "adjacent_pairs": len(dists),
        "p50_px": round(dists[len(dists) // 2], 2) if dists else None,
        "p90_px": round(dists[min(len(dists) - 1, int(0.9 * len(dists)))], 2) if dists else None,
        "max_px": round(dists[-1], 2) if dists else None,
        "at_keyframe": sum(1 for f in flagged if f["keyframe"]),
        "items": flagged,
    }


def lifecycle(task: dict) -> dict:
    """Vòng đời track và dùng ``occluded`` (QCV-24)."""
    last = C.task_last_frame(task)
    issues = []
    stats = Counter()
    for track in task["tracks"]:
        keys = sorted(track["shapes"])
        if not keys:
            continue
        stats["tracks"] += 1
        inside = [f for f in keys if not track["shapes"][f].get("outside")]
        if not inside:
            issues.append({"track_id": track["id"], "label": track["label"],
                           "code": "QCV-24", "issue": "track chi co frame outside"})
            continue
        if min(inside) > 0 and track["shapes"][min(inside)].get("keyframe"):
            stats["bat_dau_muon"] += 1
        if max(inside) < last:
            closed = (max(inside) + 1) in keys and track["shapes"][max(inside) + 1].get("outside")
            if not closed:
                issues.append({"track_id": track["id"], "label": track["label"],
                               "code": "QCV-24",
                               "issue": f"track ket thuc o f{max(inside)} nhung khong dat outside"})
            else:
                stats["dong_dung"] += 1
        else:
            stats["den_het_clip"] += 1
        occ = [f for f in inside if track["shapes"][f].get("occluded")]
        if occ:
            stats["track_co_occluded"] += 1
            if len(occ) == len(inside):
                issues.append({"track_id": track["id"], "label": track["label"],
                               "code": "QCV-24",
                               "issue": "occluded=1 o moi frame — kha nang gan nham"})
    return {"stats": dict(stats), "issues": issues}


def duplicate_ids(task: dict, iou_thr: float = 0.6) -> dict:
    """Nghi van QCV-21: hai track cung lop trung nhau gan hoan toan (mot vat the, hai ID)."""
    pf = C.per_frame_shapes(task)
    pairs: dict = {}
    for fr, shapes in pf.items():
        by_label = _by_class(shapes)
        for label, lst in by_label.items():
            for i in range(len(lst)):
                for j in range(i + 1, len(lst)):
                    a, b = lst[i], lst[j]
                    ta, tb = a.get("track_id"), b.get("track_id")
                    if ta is None or tb is None or ta == tb:
                        continue
                    score = (G.box_iou(a, b) if a["type"] == "rectangle" == b["type"]
                             else G.polyline_similarity(a, b)
                             if a["type"] == "polyline" == b["type"] else G.iou(a, b))
                    if score >= iou_thr:
                        key = (min(ta, tb), max(ta, tb))
                        pairs.setdefault(key, {"label": label, "frames": []})["frames"].append(fr)
    return {
        "count": len(pairs),
        "items": [
            {"track_a": k[0], "track_b": k[1], "label": v["label"],
             "n_frame": len(v["frames"]), "frames": v["frames"][:8]}
            for k, v in sorted(pairs.items(), key=lambda kv: -len(kv[1]["frames"]))
        ],
    }
