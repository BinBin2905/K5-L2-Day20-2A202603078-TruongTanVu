"""Hình học cho nhãn đường: IoU theo mặt nạ, độ lệch polyline, kappa, Hungari."""

from __future__ import annotations

import numpy as np

# Độ rộng "băm" một polyline ra mặt để vẫn tính được IoU (px, hai bên tâm nét).
LINE_THICKNESS = 8


# --------------------------------------------------------------------------- #
# Bao quanh và raster
# --------------------------------------------------------------------------- #
def bbox_of(shape: dict) -> tuple[float, float, float, float]:
    pts = shape["points"]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def _raster(shape: dict, origin, size, thickness: int) -> np.ndarray:
    ox, oy = origin
    w, h = max(1, int(size[0])), max(1, int(size[1]))
    mask = np.zeros((h, w), dtype=np.uint8)
    raw = [[x - ox, y - oy] for x, y in shape["points"]]
    if not raw:
        return mask
    pts = np.round(np.array(raw, dtype=float)).astype(np.int32)
    stype = shape["type"]
    if stype == "polygon":
        if len(pts) >= 3:
            _cv2.fillPoly(mask, [pts], 1)
    elif stype == "polyline":
        if len(pts) >= 2:
            _cv2.polylines(mask, [pts], False, 1, thickness=thickness)
        else:
            x, y = pts[0]
            if 0 <= y < h and 0 <= x < w:
                mask[y, x] = 1
    else:  # rectangle
        x1, y1, x2, y2 = bbox_of(shape)
        _cv2.rectangle(
            mask,
            (int(round(x1 - ox)), int(round(y1 - oy))),
            (int(round(x2 - ox)), int(round(y2 - oy))),
            1,
            -1,
        )
    return mask


def iou(a: dict, b: dict, thickness: int = LINE_THICKNESS) -> float:
    """IoU theo mặt nạ: polygon dùng miền kín, polyline dùng nét dày ``thickness`` px."""
    if a["type"] != b["type"]:
        return 0.0
    b1, b2 = bbox_of(a), bbox_of(b)
    pad = thickness / 2.0 + 1
    ox = min(b1[0], b2[0]) - pad
    oy = min(b1[1], b2[1]) - pad
    w = int(round(max(b1[2], b2[2]) - ox + pad)) + 1
    h = int(round(max(b1[3], b2[3]) - oy + pad)) + 1
    if w <= 1 or h <= 1:
        return 0.0
    ma = _raster(a, (ox, oy), (w, h), thickness)
    mb = _raster(b, (ox, oy), (w, h), thickness)
    union = int(np.logical_or(ma, mb).sum())
    if not union:
        return 0.0
    return float(np.logical_and(ma, mb).sum()) / union


def box_iou(a: dict, b: dict) -> float:
    """IoU của hai box, tính trực tiếp trên toạ độ (nhanh, không cần raster)."""
    ax1, ay1, ax2, ay2 = bbox_of(a)
    bx1, by1, bx2, by2 = bbox_of(b)
    iw = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    ih = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    union = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1) + max(0.0, bx2 - bx1) * max(0.0, by2 - by1) - inter
    return inter / union if union > 0 else 0.0


# --------------------------------------------------------------------------- #
# Polyline: lấy mẫu lại, độ lệch
# --------------------------------------------------------------------------- #
def resample(points: list, n: int = 64) -> np.ndarray:
    """Lấy mẫu lại đường gấp theo độ dài cung về ``n`` điểm cách đều."""
    pts = np.asarray(points, dtype=float)
    if len(pts) == 0:
        return np.zeros((n, 2))
    if len(pts) == 1:
        return np.repeat(pts, n, axis=0)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = cum[-1]
    if total <= 0:
        return np.repeat(pts[:1], n, axis=0)
    targets = np.linspace(0.0, total, n)
    out = np.empty((n, 2))
    for k, t in enumerate(targets):
        i = int(np.searchsorted(cum, t, side="right")) - 1
        i = min(max(i, 0), len(pts) - 2)
        span = cum[i + 1] - cum[i]
        f = 0.0 if span <= 0 else (t - cum[i]) / span
        out[k] = pts[i] + f * (pts[i + 1] - pts[i])
    return out


def polyline_deviation(a: dict, b: dict, n: int = 64) -> dict:
    """Độ lệch trung bình / lớn nhất theo hàng ảnh giữa hai polyline cùng phần tử."""
    ra, rb = resample(a["points"], n), resample(b["points"], n)
    d = np.linalg.norm(ra - rb, axis=1)
    return {
        "mean_px": float(d.mean()),
        "p90_px": float(np.percentile(d, 90)),
        "max_px": float(d.max()),
    }


def _x_of_y(points: list, ys: np.ndarray) -> np.ndarray:
    """Nội suy hoành độ của đường gấp tại các tung độ ``ys`` (polyline vạch gần đứng)."""
    pts = sorted(points, key=lambda p: p[1])
    py = [p[1] for p in pts]
    px = [p[0] for p in pts]
    return np.interp(ys, py, px)


def polyline_similarity(a: dict, b: dict, n: int = 24, scale: float = 20.0) -> float:
    """Điểm giống nhau của hai polyline vạch/mép đường: giao đoạn theo đứng × lệch ngang.

    Ổn định hơn IoU khi hai bên cắt nét khác số điểm (vạch đứt, đoạn bị che),
    nên dùng để ghớp track qua các frame.
    """
    pa, pb = a["points"], b["points"]
    if len(pa) < 2 or len(pb) < 2:
        return 0.0
    a_lo, a_hi = min(p[1] for p in pa), max(p[1] for p in pa)
    b_lo, b_hi = min(p[1] for p in pb), max(p[1] for p in pb)
    lo, hi = max(a_lo, b_lo), min(a_hi, b_hi)
    if hi <= lo:
        return 0.0
    union = max(a_hi, b_hi) - min(a_lo, b_lo)
    cov = (hi - lo) / union if union > 0 else 0.0
    ys = np.linspace(lo, hi, n)
    dx = np.abs(_x_of_y(pa, ys) - _x_of_y(pb, ys))
    return float(cov * np.exp(-dx.mean() / scale))


def ring_displacement(a_pts: list, b_pts: list, n: int = 64) -> float:
    """Khoảng cách trung bình hai chiều giữa hai vòng kín (an toàn với điểm mở đầu khác nhau).

    Polygon có số điểm và điểm bắt đầu thay đổi giữa các frame nên so sánh từng
    cặp điểm theo chỉ mục sẽ vô nghĩa; ở đây lấy mẫu lại theo chu vi rồi đo
    khoảng cách gần nhất hai chiều.
    """
    ra = _closed_resample(a_pts, n)
    rb = _closed_resample(b_pts, n)
    da = np.linalg.norm(ra[:, None, :] - rb[None, :, :], axis=2)
    return float(0.5 * (da.min(axis=1).mean() + da.min(axis=0).mean()))


def _closed_resample(points: list, n: int) -> np.ndarray:
    pts = np.asarray(list(points) + [points[0]], dtype=float)
    return resample(pts.tolist(), n)


def point_jump(a: dict, b: dict, n: int = 64) -> float:
    """Độ nhảy hình học giữa hai frame liền kề (dùng cho QCV-23)."""
    if a["type"] != b["type"]:
        return 0.0
    if a["type"] == "rectangle":
        return float(max(abs(a["points"][0][0] - b["points"][0][0]),
                         abs(a["points"][0][1] - b["points"][0][1]),
                         abs(a["points"][1][0] - b["points"][1][0]),
                         abs(a["points"][1][1] - b["points"][1][1])))
    if a["type"] == "polygon" and len(a["points"]) >= 3 and len(b["points"]) >= 3:
        return ring_displacement(a["points"], b["points"], n)
    ra, rb = resample(a["points"], n), resample(b["points"], n)
    return float(np.linalg.norm(ra - rb, axis=1).max())


# --------------------------------------------------------------------------- #
# Ghớp cặp nhãn giữa hai người gán
# --------------------------------------------------------------------------- #
def hungarian(cost: np.ndarray) -> list:
    """Bài toán gán cực tiểu (e-maxx). Trả về [(i, j), …]; mê trận vuông hoá tự động.

    Ô padding dùng giá trị hữu hạn rất lớn — ``np.inf`` sẽ làm thuật toán không hội tụ.
    """
    if cost.size == 0:
        return []
    n, m = cost.shape
    size = max(n, m)
    big = float(np.nanmax(cost)) + 1e3 if np.isfinite(cost).any() else 1e3
    c = np.full((size, size), big)
    c[:n, :m] = np.nan_to_num(cost, nan=big, posinf=big, neginf=-big)
    INF = float("inf")
    u = np.zeros(size + 1)
    v = np.zeros(size + 1)
    p = np.zeros(size + 1, dtype=int)
    way = np.zeros(size + 1, dtype=int)
    for i in range(1, size + 1):
        p[0] = i
        j0 = 0
        minv = np.full(size + 1, INF)
        used = np.zeros(size + 1, dtype=bool)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], INF, -1
            for j in range(1, size + 1):
                if used[j]:
                    continue
                cur = c[i0 - 1, j - 1] - u[i0] - v[j]
                if cur < minv[j]:
                    minv[j], way[j] = cur, j0
                if minv[j] < delta:
                    delta, j1 = minv[j], j
            for j in range(size + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    pairs = []
    for j in range(1, size + 1):
        if p[j] and p[j] <= n and j <= m:
            pairs.append((int(p[j]) - 1, j - 1))
    return sorted(pairs)


def match_shapes(left: list, right: list, threshold: float = 0.5) -> dict:
    """Ghớp nhãn hai bên: box/polygon theo IoU, polyline theo ``polyline_similarity``.

    Chi phí gán là 1 − điểm giống nhau (Hungarian cực tiểu).
    """
    if not left or not right:
        return {"pairs": [], "left_only": list(range(len(left))), "right_only": list(range(len(right)))}
    cost = np.array([[1.0 - _iou_safely(a, b) for b in right] for a in left], dtype=float)
    pairs, used_l, used_r = [], set(), set()
    for i, j in hungarian(cost):
        score = 1.0 - cost[i, j]
        if score >= threshold:
            pairs.append((i, j, float(score)))
            used_l.add(i)
            used_r.add(j)
    return {
        "pairs": pairs,
        "left_only": [i for i in range(len(left)) if i not in used_l],
        "right_only": [j for j in range(len(right)) if j not in used_r],
    }


def similarity(a: dict, b: dict) -> float:
    """Điểm giống nhau giữa hai nhãn bất kỳ: IoU cho box/polygon, similarity cho polyline."""
    return _iou_safely(a, b)


def _iou_safely(a: dict, b: dict) -> float:
    if a["type"] == "rectangle" and b["type"] == "rectangle":
        return box_iou(a, b)
    if a["type"] == "polyline" and b["type"] == "polyline":
        return polyline_similarity(a, b)
    return iou(a, b)


# --------------------------------------------------------------------------- #
# Hệ số đồng thuận
# --------------------------------------------------------------------------- #
def cohen_kappa(pairs: list) -> float | None:
    """Cohen's kappa cho cặp nhãn rời rạc ``[(a, b), …]``; ``None`` nếu không có dữ liệu."""
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    if not pairs:
        return None
    n = len(pairs)
    cats = sorted({x for pair in pairs for x in pair})
    po = sum(1 for a, b in pairs if a == b) / n
    pe = sum(
        (sum(1 for a, _ in pairs if a == c) / n) * (sum(1 for _, b in pairs if b == c) / n)
        for c in cats
    )
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def precision_recall_f1(tp: int, fp: int, fn: int) -> dict:
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4),
            "tp": tp, "fp": fp, "fn": fn}


def average_geometry(shapes: list, n: int = 32) -> list:
    """Trung bình hình học một cụm shape cùng kiểu (dựng team-gold từ nhiều annotator)."""
    shapes = [s for s in shapes if s.get("points")]
    if not shapes:
        return []
    if len(shapes) == 1:
        return list(shapes[0]["points"])
    kind = shapes[0]["type"]
    if kind == "polyline":
        return _average_polyline(shapes, n)
    if kind == "rectangle":
        boxes = [bbox_of(s) for s in shapes]
        return [
            (round(float(np.mean([b[0] for b in boxes])), 2), round(float(np.mean([b[1] for b in boxes])), 2)),
            (round(float(np.mean([b[2] for b in boxes])), 2), round(float(np.mean([b[3] for b in boxes])), 2)),
        ]
    return _average_polygon(shapes, n)


def _common_yrange(shapes: list):
    lows = [min(p[1] for p in s["points"]) for s in shapes]
    highs = [max(p[1] for p in s["points"]) for s in shapes]
    lo, hi = max(lows), min(highs)
    return lo, hi


def _average_polyline(shapes: list, n: int) -> list:
    lo, hi = _common_yrange(shapes)
    if hi <= lo:
        return list(shapes[0]["points"])
    ys = np.linspace(lo, hi, n)
    xs = np.stack([_x_of_y(s["points"], ys) for s in shapes]).mean(axis=0)
    pts = [(round(float(x), 2), round(float(y), 2)) for x, y in zip(xs, ys)]
    pts.reverse()                     # trả về theo hướng "gần camera → ra xa" như lúc phát hiện
    return pts


def _average_polygon(shapes: list, n: int) -> list:
    """Trung bình polygon theo hàng ảnh (biên trái/phải), an toàn với điểm mở đầu khác nhau."""
    lo, hi = _common_yrange(shapes)
    if hi <= lo:
        return list(shapes[0]["points"])
    ox = min(bbox_of(s)[0] for s in shapes)
    oy = min(bbox_of(s)[1] for s in shapes)
    ex = max(bbox_of(s)[2] for s in shapes)
    ey = max(bbox_of(s)[3] for s in shapes)
    size = (int(round(ex - ox)) + 1, int(round(ey - oy)) + 1)
    ys = np.linspace(lo, hi, n)

    rows_per_shape = _per_shape_rows(shapes, (ox, oy), size, ys)
    pts_left, pts_right = [], []
    for idx in range(n):
        vals = [rows[idx] for rows in rows_per_shape if rows[idx] is not None]
        if not vals:
            continue
        pts_left.append((float(np.mean([v[0] for v in vals])), float(ys[idx])))
        pts_right.append((float(np.mean([v[1] for v in vals])), float(ys[idx])))
    if len(pts_left) < 3:
        return list(shapes[0]["points"])
    ring = pts_left[::-1] + pts_right      # đáy → đỉnh theo biên trái, rồi đỉnh → đáy theo biên phải
    return _simplify_ring(ring)


def _per_shape_rows(shapes: list, origin, size, ys: np.ndarray) -> list:
    ox, oy = origin
    out = []
    for s in shapes:
        mask = _raster(s, origin, size, 1)
        rows = []
        for y in ys:
            r = int(round(y - oy))
            xs = np.flatnonzero(mask[r]) if 0 <= r < size[1] else np.array([], int)
            rows.append((xs.min() + ox, xs.max() + ox) if xs.size else None)
        out.append(rows)
    return out


def _simplify_ring(pts: list, eps_ratio: float = 0.01) -> list:
    if len(pts) < 4:
        return pts
    arr = np.array(pts, dtype=np.int32).reshape(-1, 1, 2)
    eps = max(4.0, eps_ratio * _cv2.arcLength(arr, closed=True))
    out = _cv2.approxPolyDP(arr, eps, closed=True)
    return [(float(x), float(y)) for x, y in out.reshape(-1, 2)]


try:  # pragma: no cover
    import cv2 as _cv2
except ImportError:  # pragma: no cover
    _cv2 = None
