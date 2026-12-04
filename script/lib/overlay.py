"""Vẽ đè nhãn lên ảnh và dựng contact sheet làm ảnh bằng chứng."""

from __future__ import annotations

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

from .cvat_xml import COLORS

FONT = None  # đặt bằng cv2.FONT_HERSHEY_SIMPLEX khi dùng


def _bgr(hex_color: str) -> tuple[int, int, int]:
    hex_color = (hex_color or "ffffff").lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return (b, g, r)


def shape_label(shape: dict) -> str:
    label = shape.get("label", "?")
    tid = shape.get("track_id")
    tag = f"{label}#{tid}" if tid is not None else label
    attrs = shape.get("attrs") or {}
    if attrs:
        key = "color" if "color" in attrs else ("group" if "group" in attrs else None)
        if key and attrs[key] != "unknown":
            tag += f" {key}={attrs[key]}"
    if shape.get("occluded"):
        tag += " [occ]"
    return tag


def draw_overlay(img: np.ndarray, shapes: list, alpha: float = 0.30,
                 line: int = 3, text: bool = True) -> np.ndarray:
    """Trả về ảnh đã vẽ đè: polygon tô mờ, polyline/box nét liền, kèm nhãn."""
    out = img.copy()
    fill = img.copy()
    h, w = out.shape[:2]
    for shape in shapes:
        color = _bgr(COLORS.get(shape.get("label", ""), "FFFFFF"))
        pts = np.round(np.asarray(shape["points"], dtype=float)).astype(np.int32)
        if pts.size == 0:
            continue
        if shape["type"] == "polygon" and len(pts) >= 3:
            cv2.fillPoly(fill, [pts.reshape(-1, 1, 2)], color)
    out = cv2.addWeighted(fill, alpha, out, 1.0 - alpha, 0.0)
    for shape in shapes:
        color = _bgr(COLORS.get(shape.get("label", ""), "FFFFFF"))
        pts = np.round(np.asarray(shape["points"], dtype=float)).astype(np.int32)
        if pts.size == 0:
            continue
        if shape["type"] == "polyline" and len(pts) >= 2:
            cv2.polylines(out, [pts.reshape(-1, 1, 2)], False, color, thickness=line,
                          lineType=cv2.LINE_AA)
            for x, y in pts:
                if 0 <= x < w and 0 <= y < h:
                    cv2.circle(out, (int(x), int(y)), max(2, line), color, -1)
        elif shape["type"] == "rectangle":
            cv2.rectangle(out, tuple(pts[0]), tuple(pts[1]), color, thickness=line,
                          lineType=cv2.LINE_AA)
        if text:
            x0, y0 = int(pts[0][0]), int(pts[0][1])
            for px, py in pts:
                x0, y0 = min(x0, int(px)), min(y0, int(py))
            y0 = max(14, y0 - 5)
            cv2.putText(out, shape_label(shape), (x0, y0), cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(out, shape_label(shape), (x0, y0), cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return out


def contact_sheet(items: list, out_path, cols: int = 4, tile_width: int = 480,
                  caption_height: int = 26) -> None:
    """``items`` = [(caption, BGR ảnh), …] → một ảnh lưới, ghi ra ``out_path``."""
    if not items:
        return
    tiles = []
    for caption, image in items:
        scale = tile_width / max(1, image.shape[1])
        size = (tile_width, max(1, int(round(image.shape[0] * scale))))
        tile = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
        tile = cv2.copyMakeBorder(tile, 0, 0, 0, 0, cv2.BORDER_CONSTANT, value=(24, 24, 24))
        cv2.rectangle(tile, (0, 0), (size[0], caption_height), (20, 20, 20), -1)
        cv2.putText(tile, caption, (6, caption_height - 8), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (235, 235, 235), 1, cv2.LINE_AA)
        tiles.append(tile)
    rows = int(np.ceil(len(tiles) / cols))
    while len(tiles) < rows * cols:
        tiles.append(np.zeros_like(tiles[0]))
    row_imgs = [np.hstack(tiles[i * cols:(i + 1) * cols]) for i in range(rows)]
    cv2.imwrite(str(out_path), np.vstack(row_imgs))
