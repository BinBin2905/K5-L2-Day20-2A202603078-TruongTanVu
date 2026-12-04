"""Heuristic phát hiện phần tử đường cho pipeline pre-label dự phòng (Day 20).

Đây KHÔNG phải model học: chỉ dùng màu, độ tương phản cục bộ và định dạng hình
học. Mục đích là cung cấp hình khởi đầu để annotator sửa, đúng vai "pipeline dự
phòng chạy offline" trong mục 4.4 của lab. Sai số của nó là thật và có chủ đích
(vạch mờ, hẻm không vạch, ban đêm, đèn đỏ đuôi xe) — đó chính là nội dung Task 2.

Ngưỡng ở ``Params`` tinh chỉnh trên gói clip C01–C10 (1280×720, 5 fps).
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class Params:
    top_limit: float = 0.34      # không tìm mặt đường / vạch phía trên tỉ lệ cao ảnh này
    roi_top: float = 0.05        # vùng trên để tìm đèn / biển
    roi_bottom: float = 0.58
    neutral_a: int = 16          # dung sai trục a* của "nền trung tính" (asphalt, bê tông)
    neutral_b: int = 18
    v_min: int = 38              # tối hơn mức này thì coi là bóng đổ / không đo được
    paint_ratio: float = 1.30    # sáng hơn nền cục bộ bao nhiêu lần thì là sơn
    min_lane_area: int = 220
    min_lane_span: float = 0.20  # chiều dài đứng tối thiểu của một vạch (theo chiều cao)
    max_lane_width: float = 0.26
    max_lane_count: int = 8
    min_top_width: float = 0.05  # bản rộng mặt đường tối thiểu ở biên trên (theo chiều rộng ảnh)
    occ_frac: float = 0.12       # bao nhiêu % hình nằm trong vùng che thì bật occluded

    # Biển báo: tấm biển là mảng màu phẳng, cạnh giới hạn, không nằm trong khối xe.
    sign_min_side: int = 18
    sign_max_side: int = 150
    sign_min_area: int = 340
    sign_max_s_std: float = 48.0
    sign_max_v_std: float = 48.0
    sign_min_fill: float = 0.42
    sign_max_count: int = 6

    # Đèn tín hiệu: bóng đèn nhỏ, sáng hơn hẳn nền xung quanh, nằm trong vỏ tối.
    light_min_blob_area: int = 20
    light_max_blob_area: int = 900
    light_max_blob_side: int = 55
    light_min_glow: float = 1.25  # v bóng đèn / v vành đai xung quanh
    light_min_v: float = 120.0
    light_max_box_w: float = 0.07
    light_max_box_h: float = 0.24
    light_max_v_housing: float = 175.0
    light_max_count: int = 5


P = Params()


# --------------------------------------------------------------------------- #
# Tiện ích
# --------------------------------------------------------------------------- #
def _hsv(img: np.ndarray):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.int16)
    return hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]


def _lab_ab(img: np.ndarray):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2Lab).astype(np.int16)
    return lab[:, :, 1] - 128, lab[:, :, 2] - 128


def _u8(flag: np.ndarray) -> np.ndarray:
    return flag.astype(np.uint8) * 255


def _smooth1d(arr: np.ndarray, win: int) -> np.ndarray:
    if win <= 1 or arr.size == 0:
        return arr
    pad = win // 2
    ext = np.concatenate([np.full(pad, arr[0]), arr, np.full(pad, arr[-1])])
    kernel = np.ones(win) / win
    return np.convolve(ext, kernel, mode="valid")


def _runs_above(profile: np.ndarray, threshold: float) -> list[tuple[int, int]]:
    runs, start = [], None
    for i, value in enumerate(profile):
        if value > threshold and start is None:
            start = i
        elif value <= threshold and start is not None:
            runs.append((start, i - 1))
            start = None
    if start is not None:
        runs.append((start, len(profile) - 1))
    return runs


def _simplify_polyline(pts: list, eps_ratio: float = 0.02) -> list:
    if len(pts) < 3:
        return list(pts)
    arr = np.array(pts, dtype=np.int32).reshape(-1, 1, 2)
    eps = max(3.0, eps_ratio * cv2.arcLength(arr, closed=False))
    out = cv2.approxPolyDP(arr, eps, closed=False)
    return [(float(x), float(y)) for x, y in out.reshape(-1, 2)]


def _simplify_polygon(pts: list, eps_ratio: float = 0.01) -> list:
    if len(pts) < 4:
        return list(pts)
    arr = np.array(pts, dtype=np.int32).reshape(-1, 1, 2)
    eps = max(4.0, eps_ratio * cv2.arcLength(arr, closed=True))
    out = cv2.approxPolyDP(arr, eps, closed=True)
    return [(float(x), float(y)) for x, y in out.reshape(-1, 2)]


def _keep_bottom_component(mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return np.zeros_like(mask)
    cand = set(np.unique(lab[h - 3:h, :]).tolist()) - {0}
    if not cand:
        centre = int(lab[int(h * 0.8), w // 2])
        cand = {centre} - {0}
    if not cand:
        return np.zeros_like(mask)
    best = max(cand, key=lambda l: stats[l, cv2.CC_STAT_AREA])
    return np.where(lab == best, 255, 0).astype(np.uint8)


def raster(shape: dict, width: int, height: int, thickness: int = 12) -> np.ndarray:
    """Vẽ một hình (polygon/polyline/rectangle) lên mặt nạ uint8 0/255."""
    mask = np.zeros((height, width), np.uint8)
    pts = np.round(np.asarray(shape["points"], dtype=float)).astype(np.int32)
    if pts.size == 0:
        return mask
    if shape["type"] == "polygon":
        if len(pts) >= 3:
            cv2.fillPoly(mask, [pts.reshape(-1, 1, 2)], 255)
    elif shape["type"] == "polyline":
        if len(pts) >= 2:
            cv2.polylines(mask, [pts.reshape(-1, 1, 2)], False, 255, thickness=thickness)
        else:
            x, y = pts[0]
            if 0 <= y < height and 0 <= x < width:
                mask[y, x] = 255
    else:
        (x1, y1), (x2, y2) = pts[0], pts[1]
        cv2.rectangle(mask, (int(min(x1, x2)), int(min(y1, y2))),
                      (int(max(x1, x2)), int(max(y1, y2))), 255, -1)
    return mask


def occluded_by(shape: dict, occluder: np.ndarray, thickness: int = 12,
                frac: float = P.occ_frac) -> bool:
    """Tỉ lệ hình nằm trong vùng che (xe, cây) vượt ngưỡng thì bật ``occluded``."""
    if occluder is None or not shape["points"]:
        return False
    footprint = raster(shape, occluder.shape[1], occluder.shape[0], thickness)
    total = int(np.count_nonzero(footprint))
    if total == 0:
        return False
    inside = int(np.count_nonzero(cv2.bitwise_and(footprint, occluder)))
    return inside / total > frac


# --------------------------------------------------------------------------- #
# Mặt đường / vùng xe chạy được
# --------------------------------------------------------------------------- #
def _top_connected(flag: np.ndarray, grow: int = 2) -> np.ndarray:
    """Thành phần của ``flag`` nối liền với mép trên ảnh (bầu trời, khoảng sáng)."""
    mask = _u8(flag)
    n, lab, _stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return np.zeros(mask.shape, dtype=bool)
    seeds = set(np.unique(lab[0:4, :]).tolist()) - {0}
    if not seeds:
        return np.zeros(mask.shape, dtype=bool)
    region = np.isin(lab, list(seeds)).astype(np.uint8) * 255
    region = cv2.dilate(region, np.ones((9, 9), np.uint8), iterations=grow)
    return region > 0


def road_mask(img: np.ndarray, p: Params = P) -> np.ndarray:
    h, w = img.shape[:2]
    a, b = _lab_ab(img)
    hue, s, v = _hsv(img)
    neutral = (np.abs(a) <= p.neutral_a) & (np.abs(b) <= p.neutral_b)
    # Trời/cửa sáng: rất sáng, bão hoà thấp và nối ra mép trên — không phải mặt đường.
    sky = _top_connected((v > 182) & (s < 62))
    # Cây/cỏ: sắc độ xanh lá — không bao giờ là phần đường xe chạy.
    veg = (hue >= 22) & (hue <= 95) & (s > 55)
    mask = _u8(neutral & (v >= p.v_min) & ~sky & ~veg)
    mask[: int(h * p.top_limit), :] = 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=4)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k, iterations=2)
    return _keep_bottom_component(mask)


def vehicle_mask(img: np.ndarray, p: Params = P) -> np.ndarray:
    """Vùng "không phải nền đường" và rực rỡ: phương tiện, cây, người — nguồn gây che."""
    h, w = img.shape[:2]
    a, b = _lab_ab(img)
    _hue, s, v = _hsv(img)
    non_neutral = ~((np.abs(a) <= p.neutral_a) & (np.abs(b) <= p.neutral_b))
    mask = _u8(non_neutral & (s > 90) & (v > 45))
    mask[: int(h * p.top_limit), :] = 0
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8), iterations=2)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    out = np.zeros_like(mask)
    min_area = 0.006 * h * w
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= min_area:
            out[lab == i] = 255
    return out


def road_boundary(mask: np.ndarray, p: Params = P, step: int = 8):
    """Biên trái/phải của mặt đường, ép theo tiên nghiệm phối cảnh.

    Đi từ đáy ảnh lên, biên trái chỉ được đi vào trong và biên phải chỉ được
    đi vào trong. Nhờ vậy vùng mặt đường không "loang" lên hàng cây, toà nhà
    hay trời — vốn cũng có màu trung tính. Dừng ở hàng mà bản rộng còn quá nhỏ
    (gần điểm tụ).
    """
    h, w = mask.shape
    step = max(2, step)
    ys, left, right = [], [], []
    for y in range(h - 1, -1, -step):
        xs = np.flatnonzero(mask[y])
        if xs.size == 0:
            continue
        ys.append(float(y))
        left.append(float(xs.min()))
        right.append(float(xs.max()))
    if len(ys) < 4:
        return [], []
    left = _median_vals(left)
    right = _median_vals(right)
    clamped_l, clamped_r = list(left), list(right)
    for i in range(1, len(ys)):
        clamped_l[i] = max(clamped_l[i], clamped_l[i - 1])
        clamped_r[i] = min(clamped_r[i], clamped_r[i - 1])
    cut = len(ys)
    for i in range(1, len(ys)):
        if clamped_r[i] - clamped_l[i] < p.min_top_width * w:
            cut = i
            break
    left_seq = list(zip(clamped_l[:cut], ys[:cut]))
    right_seq = list(zip(clamped_r[:cut], ys[:cut]))
    if len(left_seq) < 3:
        return [], []
    return left_seq, right_seq


def _median_vals(vals: list[float], win: int = 5) -> list[float]:
    if len(vals) < win:
        return list(vals)
    half = win // 2
    return [float(np.median(vals[max(0, i - half): i + half + 1])) for i in range(len(vals))]


def detect_drivable(mask: np.ndarray, p: Params = P) -> dict | None:
    h, w = mask.shape
    left, right = road_boundary(mask)
    if len(left) < 3:
        return None
    span = left[0][1] - left[-1][1]
    if span < 0.12 * h:
        return None
    pts = _simplify_polygon(left + right[::-1])
    if len(pts) < 4:
        return None
    area = cv2.contourArea(np.array(pts, np.float32).reshape(-1, 1, 2))
    hull = cv2.convexHull(np.array(pts, np.int32).reshape(-1, 1, 2))
    hull_area = cv2.contourArea(hull) or 1.0
    return {
        "type": "polygon",
        "points": pts,
        "attrs": {"area_type": "direct"},
        "fill_ratio": round(float(area / hull_area), 3),
        "coverage": round(float(area / (w * h)), 3),
    }


def detect_curbs(mask: np.ndarray, p: Params = P) -> list[dict]:
    h = mask.shape[0]
    left, right = road_boundary(mask)
    out = []
    for side, seq in (("left", left), ("right", right)):
        if len(seq) < 4:
            continue
        pts = _simplify_polyline(seq, eps_ratio=0.03)  # từ gần camera ra xa
        if len(pts) < 2:
            continue
        if abs(pts[0][1] - pts[-1][1]) < 0.20 * h:
            continue
        out.append({"type": "polyline", "points": pts,
                    "attrs": {"side": side}, "source_boundary": True})
    return out


# --------------------------------------------------------------------------- #
# Vạch sơn
# --------------------------------------------------------------------------- #
def paint_masks(img: np.ndarray, road: np.ndarray, p: Params = P):
    h = img.shape[0]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    bg = cv2.medianBlur(gray, 41)
    ratio = gray.astype(np.float32) / (bg.astype(np.float32) + 1.0)
    hue, s, v = _hsv(img)
    yellow = (hue >= 12) & (hue <= 40) & (s > 70) & (v > 55)
    white = (ratio > p.paint_ratio) & (s < 70) & (v > 60)
    paint = _u8(yellow | white)
    zone = cv2.dilate(road, np.ones((9, 9), np.uint8), iterations=2)
    paint = cv2.bitwise_and(paint, zone)
    paint[: int(h * p.top_limit), :] = 0
    paint = cv2.morphologyEx(paint, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return paint, yellow, white


def detect_lanes(img: np.ndarray, road: np.ndarray, p: Params = P) -> list[dict]:
    h, w = img.shape[:2]
    paint, yellow, _white = paint_masks(img, road, p)
    strong = cv2.morphologyEx(paint, cv2.MORPH_OPEN, np.ones((17, 3), np.uint8))
    profile = _smooth1d((strong.sum(axis=0) / 255.0).astype(np.float32), 9)
    threshold = max(3.0, 0.010 * h)
    out: list[dict] = []
    for x0, x1 in _runs_above(profile, threshold):
        if (x1 - x0) > p.max_lane_width * w:
            continue
        sub = strong[:, x0:x1 + 1]
        rows = np.flatnonzero(sub.sum(axis=1) > 0)
        if rows.size == 0:
            continue
        y_top, y_bot = int(rows.min()), int(rows.max())
        span = y_bot - y_top
        if span < p.min_lane_span * h:
            continue
        area = float(sub.sum()) / 255.0
        if area < p.min_lane_area:
            continue

        ys_idx, xs_idx = np.nonzero(sub)
        bands = 6
        pts = []
        for i in range(bands):                      # từ gần camera ra xa
            lo = y_bot - (i + 1) * span / bands
            hi = y_bot - i * span / bands
            sel = (ys_idx > lo) & (ys_idx <= hi)
            if int(sel.sum()) < 6:
                continue
            pts.append((float(xs_idx[sel].mean()) + x0, float(ys_idx[sel].mean())))
        pts = _simplify_polyline(pts, eps_ratio=0.04)
        if len(pts) < 2:
            continue

        rows_with = int(np.count_nonzero(sub.sum(axis=1)))
        coverage = rows_with / max(1, span)
        band_y = y_bot - int(0.12 * span)
        row_paint = paint[max(0, band_y - 3): band_y + 3, x0:x1 + 1]
        runs = _runs_above((row_paint.sum(axis=0) / 255.0), 0.0)
        kind = "double" if 2 <= len(runs) <= 3 and (x1 - x0) < 0.10 * w else "single"

        win = paint[:, max(0, x0 - 4): x1 + 5]
        sel_rows = slice(y_top, y_bot + 1)
        y_count = float(np.count_nonzero(yellow[sel_rows, max(0, x0 - 4): x1 + 5]))
        total = float(np.count_nonzero(win[sel_rows])) or 1.0
        color = "yellow" if y_count / total > 0.35 else "white"

        bottom_x = pts[0][0]
        if abs(bottom_x - w / 2) < 0.06 * w:
            side = "center"
        else:
            side = "left" if bottom_x < w / 2 else "right"

        out.append({
            "type": "polyline",
            "points": pts,
            "attrs": {"color": color, "style": "solid" if coverage >= 0.55 else "dashed",
                      "kind": kind, "side": side},
            "coverage": round(coverage, 3),
            "area": int(area),
        })
    out.sort(key=lambda d: -d["area"])
    return out[: p.max_lane_count]


# --------------------------------------------------------------------------- #
# Đèn tín hiệu và biển báo
# --------------------------------------------------------------------------- #
def _iou_box(a, b) -> float:
    iw = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = iw * ih
    union = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1]) + \
        max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def _stat_row(row) -> tuple[float, float, float, float, int]:
    return (
        float(row[cv2.CC_STAT_LEFT]), float(row[cv2.CC_STAT_TOP]),
        float(row[cv2.CC_STAT_WIDTH]), float(row[cv2.CC_STAT_HEIGHT]),
        int(row[cv2.CC_STAT_AREA]),
    )


def _box_coverage(box, mask: np.ndarray) -> float:
    """Tỉ lệ diện tích box nằm trong một mặt nạ (dùng để loại khối xe, kiểm che)."""
    if mask is None:
        return 0.0
    h, w = mask.shape
    xi, yi = max(0, int(box[0])), max(0, int(box[1]))
    xf, yf = min(w, int(round(box[2]))), min(h, int(round(box[3])))
    if xf <= xi or yf <= yi:
        return 0.0
    sub = mask[yi:yf, xi:xf]
    return float(np.count_nonzero(sub)) / float(sub.size)


def _glow_ratio(box, v: np.ndarray) -> float:
    """Độ sáng trung bình trong box so với vành đai quanh nó.

    Bóng đèn tín hiệu phát sáng mạnh hơn hẳn vỏ và nền xung quanh; lá cây, sơn
    tường, đèn hậu mờ thì không. Đây là tiêu chí chính để bớt nhận nhầm.
    """
    x1, y1, x2, y2 = box
    h, w = v.shape
    mx, my = (x2 - x1) * 0.8, (y2 - y1) * 0.8
    ex1, ey1 = max(0, int(x1 - mx)), max(0, int(y1 - my))
    ex2, ey2 = min(w, int(round(x2 + mx))), min(h, int(round(y2 + my)))
    ix1, iy1 = max(ex1, int(x1)), max(ey1, int(y1))
    ix2, iy2 = min(ex2, int(round(x2))), min(ey2, int(round(y2)))
    if ex2 <= ex1 or ey2 <= ey1 or ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    region = v[ey1:ey2, ex1:ex2].astype(np.float32)
    outer_sum, outer_n = float(region.sum()), region.size
    inner = region[iy1 - ey1:iy2 - ey1, ix1 - ex1:ix2 - ex1]
    inner_sum, inner_n = float(inner.sum()), max(1, inner.size)
    ring_n = max(1, outer_n - inner_n)
    ring_mean = (outer_sum - inner_sum) / ring_n
    if ring_mean <= 1.0:
        return 0.0
    return (inner_sum / inner_n) / ring_mean


def detect_lights(img: np.ndarray, p: Params = P) -> list[dict]:
    """Cụm đèn tín hiệu: bóng nhỏ, phát sáng, xếp chồng trong vỏ tối màu."""
    h, w = img.shape[:2]
    hue, s, v = _hsv(img)
    y0, y1 = int(h * p.roi_top), int(h * p.roi_bottom)

    def roi(flag):
        z = np.zeros_like(flag)
        z[y0:y1] = flag[y0:y1]
        return z

    chans = {
        "red": roi(((hue <= 8) | (hue >= 172)) & (s > 140) & (v > 90)),
        "yellow": roi((hue >= 10) & (hue <= 32) & (s > 150) & (v > 150)),
        "green": roi((hue >= 45) & (hue <= 95) & (s > 150) & (v > 110)),
    }
    blobs: list[dict] = []
    for color, flag in chans.items():
        mask = cv2.morphologyEx(_u8(flag), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
        for i in range(1, n):
            x, y, bw, bh, area = _stat_row(stats[i])
            if not p.light_min_blob_area <= area <= p.light_max_blob_area:
                continue
            if bw > p.light_max_blob_side or bh > p.light_max_blob_side:
                continue
            box = (x, y, x + bw, y + bh)
            inner_v = float(v[int(y):int(y + bh), int(x):int(x + bw)].mean())
            if inner_v < p.light_min_v or _glow_ratio(box, v) < p.light_min_glow:
                continue
            cx, cy = float(cent[i][0]), float(cent[i][1])
            blobs.append({
                "box": box, "area": area, "color": color, "center": (cx, cy),
                "strength": area * inner_v * float(max(1, int(s[int(cy), int(cx)]))),
            })
    if not blobs:
        return []

    # Gom bóng cùng vỏ: thẳng cột và gối nhau theo đứng (không nối dây chuyền xa).
    parent = list(range(len(blobs)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(blobs)):
        for j in range(i + 1, len(blobs)):
            bi, bj = blobs[i]["box"], blobs[j]["box"]
            if _iou_box(bi, bj) > 0.05:
                parent[find(j)] = find(i)
                continue
            dx = abs(blobs[i]["center"][0] - blobs[j]["center"][0])
            dy = abs(blobs[i]["center"][1] - blobs[j]["center"][1])
            wide = max(bi[2] - bi[0], bj[2] - bj[0])
            tall = ((bi[3] - bi[1]) + (bj[3] - bj[1])) / 2.0
            if dx <= 0.5 * wide + 8 and dy <= 0.8 * tall + 6:
                parent[find(j)] = find(i)

    groups: dict[int, list] = {}
    for i, b in enumerate(blobs):
        groups.setdefault(find(i), []).append(b)

    out: list[dict] = []
    for members in groups.values():
        best = max(members, key=lambda m: m["strength"])
        x1 = min(m["box"][0] for m in members)
        y1 = min(m["box"][1] for m in members)
        x2 = max(m["box"][2] for m in members)
        y2 = max(m["box"][3] for m in members)
        pad = 0.18 * max(x2 - x1, y2 - y1, 8.0)
        x1, y1 = max(0.0, x1 - pad), max(0.0, y1 - pad)
        x2, y2 = min(float(w), x2 + pad), min(float(h), y2 + pad)
        bw, bh = x2 - x1, y2 - y1
        if bw < 10 or bh < 10 or bw > p.light_max_box_w * w or bh > p.light_max_box_h * h:
            continue
        if bw / bh > 2.2:                       # cụm đèn cao hơn rộng; ngang quá là đối tượng khác
            continue
        if _box_coverage((x1, y1, x2, y2), _u8(v < p.light_max_v_housing)) < 0.55:
            continue                            # sau bóng đèn phải là vỏ tối, không phải mặt đường/nền sáng
        out.append({
            "label": "traffic_light",
            "type": "rectangle",
            "points": [(round(x1, 2), round(y1, 2)), (round(x2, 2), round(y2, 2))],
            "attrs": {"color": best["color"]},
            "area": sum(m["area"] for m in members),
            "box": (x1, y1, x2, y2),
        })
    out = _nms(out, 0.5)
    return out[: p.light_max_count]


def detect_signs(img: np.ndarray, lights: list[dict], occluder: np.ndarray | None = None,
                 p: Params = P) -> list[dict]:
    """Biển báo: mảng màu phẳng, cạnh gọn, không nằm trong khối phương tiện."""
    h, w = img.shape[:2]
    hue, s, v = _hsv(img)
    y0, y1 = int(h * p.roi_top), int(h * p.roi_bottom)

    def roi(flag):
        z = np.zeros_like(flag)
        z[y0:y1] = flag[y0:y1]
        return z

    chans = {
        "blue": roi((hue >= 95) & (hue <= 130) & (s > 110) & (v > 70)),
        "yellow": roi((hue >= 20) & (hue <= 35) & (s > 145) & (v > 130)),
        "red": roi(((hue <= 8) | (hue >= 172)) & (s > 150) & (v > 90)),
    }
    candidates: list[dict] = []
    for name, flag in chans.items():
        mask = cv2.morphologyEx(_u8(flag), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab, stats, _cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
        for i in range(1, n):
            x1, y1b, bw, bh, area = _stat_row(stats[i])
            if area < p.sign_min_area:
                continue
            if not (p.sign_min_side <= bw <= p.sign_max_side):
                continue
            if not (p.sign_min_side <= bh <= p.sign_max_side):
                continue
            x2, y2b = x1 + bw, y1b + bh
            aspect, fill = bw / bh, area / (bw * bh)
            if not (0.35 <= aspect <= 3.0) or not (p.sign_min_fill <= fill <= 0.95):
                continue
            box = (x1, y1b, x2, y2b)
            group = _sign_group(name, aspect, fill)
            if group == "other":
                continue
            if any(_iou_box(box, l["box"]) > 0.15 for l in lights):
                continue
            if _box_coverage(box, occluder) > 0.5:
                continue                        # phần lớn box nằm trong khối xe → đèn hậu/đồ vật, không phải biển
            xi, yi, xf, yf = int(x1), int(y1b), int(x2), int(y2b)
            comp = lab[yi:yf, xi:xf] == i
            if int(comp.sum()) < 24:
                continue
            s_std = float(np.std(s[yi:yf, xi:xf][comp]))
            v_std = float(np.std(v[yi:yf, xi:xf][comp]))
            if s_std > p.sign_max_s_std or v_std > p.sign_max_v_std:
                continue                        # mặt biển phải phẳng màu, không phải tán cây/xe nhiều sắc độ
            candidates.append({
                "label": "traffic_sign",
                "type": "rectangle",
                "points": [(round(x1, 2), round(y1b, 2)), (round(x2, 2), round(y2b, 2))],
                # CVAT project của lớp không có thuộc tính "cắt mép"; biển sát biên
                # ảnh được đưa vào danh sách ca cần reviewer chốt thay vì gắn cờ.
                "attrs": {"group": group},
                "edge_of_frame": x1 <= 3 or y1b <= 3 or x2 >= w - 3,
                "area": area,
                "box": box,
            })
    kept = _nms(candidates, 0.45)
    return kept[: p.sign_max_count]


def _sign_group(channel: str, aspect: float, fill: float) -> str:
    """Nhóm biển theo từ vựng CVAT project: prohibitory / mandatory / warning / information / supplementary."""
    square = 0.72 <= aspect <= 1.4
    if channel == "blue":
        if square and fill > 0.62:
            return "mandatory"          # xanh tròn: hiệu lệnh
        return "information"            # xanh chữ nhật: chỉ dẫn
    if channel == "red":
        if square and 0.50 <= fill <= 0.85:
            return "prohibitory"        # tròn viền đỏ: cấm
        if square and fill < 0.50:
            return "warning"            # tam giác viền đỏ: cảnh báo
        return "prohibitory"
    if channel == "yellow":
        return "warning" if fill < 0.72 else "information"
    return "other"


def _nms(items: list[dict], iou_thr: float) -> list[dict]:
    def box_of(item: dict):
        if "box" in item:
            return item["box"]
        return tuple(item["points"][0]) + tuple(item["points"][1])

    items = sorted(items, key=lambda d: -d.get("area", 0))
    kept: list[dict] = []
    for item in items:
        box = box_of(item)
        if any(_iou_box(box, box_of(k)) > iou_thr for k in kept):
            continue
        kept.append(item)
    return kept
