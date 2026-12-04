"""Vẽ nhãn lên ảnh để làm bằng chứng (edge case, form đề xuất, slide present).

Cách dùng::

    python script/render_overlays.py --clip C06 --frames 0,8,19
    python script/render_overlays.py --clip C02 --source deliverables/prelabels/C02_prelabel.xml \\
        --compare deliverables/cvat_export/C02_team-gold.xml --frames 4,12 --privacy

Mặc định nguồn là tệp pre-label của clip; ``--compare`` vẽ thêm cột thứ hai để
thấy ngay hình nào lệch. ``--privacy`` làm mờ vùng có phương tiện/người (che mặt
và biển số) theo mục 6.4 của guideline — ảnh đính kèm form/bảng chung bắt buộc
phải qua bước này.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import detect as D     # noqa: E402
from lib import overlay as O    # noqa: E402
from lib import paths as P      # noqa: E402


def blur_privacy(img: np.ndarray) -> np.ndarray:
    """Làm mờ mọi khối phương tiện/người phát hiện được trong khung hình."""
    mask = D.vehicle_mask(img)
    mask = cv2.dilate(mask, np.ones((21, 21), np.uint8), iterations=2)
    blurred = cv2.GaussianBlur(img, (61, 61), 0)
    out = img.copy()
    sel = mask > 0
    out[sel] = blurred[sel]
    return out


def parse_frames(spec: str | None, total: int) -> list[int]:
    if not spec:
        step = max(1, total // 4)
        return list(range(0, total, step))[:4]
    out = []
    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        idx = int(token)
        if idx < 0:
            idx += total
        out.append(max(0, min(total - 1, idx)))
    return out


def shapes_at(task: dict, frame: int) -> list:
    return C.per_frame_shapes(task).get(frame, [])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Vẽ đè nhãn lên frame, xuất ảnh bằng chứng")
    ap.add_argument("--clip", required=True)
    ap.add_argument("--source", type=Path, default=None,
                    help="mặc định deliverables/prelabels/<clip>_prelabel.xml")
    ap.add_argument("--compare", type=Path, default=None, help="tệp thứ hai để vẽ cạnh nhau")
    ap.add_argument("--frames", default=None, help="chỉ số frame 0-based, phân cách bởi dấu phẩy")
    ap.add_argument("--out", type=Path, default=P.EVIDENCE_DIR)
    ap.add_argument("--privacy", action="store_true", help="làm mờ mặt và biển số")
    ap.add_argument("--no-sheet", action="store_true", help="không ghép contact sheet")
    args = ap.parse_args(argv)
    P.use_utf8_console()

    files = P.frame_files(args.clip)
    total = len(files)
    frames = parse_frames(args.frames, total)

    src = args.source or (P.PRELABEL_DIR / f"{args.clip}_prelabel.xml")
    if not src.exists():
        raise SystemExit(f"Không thấy nguồn: {src}\n  chạy: python script/prelabel.py --clips {args.clip}")
    task = C.read_task(src)
    other = C.read_task(args.compare) if args.compare else None

    args.out.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    if stem == f"{args.clip}_prelabel":
        stem = "prelabel"
    elif stem.startswith(f"{args.clip}_"):
        stem = stem[len(args.clip) + 1:]
    items, singles = [], []
    for fr in frames:
        img = cv2.imread(str(files[fr]))
        if img is None:
            print(f"  ⚠ bỏ qua f{fr}: không đọc được ảnh")
            continue
        if args.privacy:
            img = blur_privacy(img)
        left = O.draw_overlay(img, shapes_at(task, fr))
        caption = f"{stem} f{fr:02d} · {len(shapes_at(task, fr))} nhãn"
        if other is not None:
            right = O.draw_overlay(img.copy(), shapes_at(other, fr))
            sep = np.full((left.shape[0], 6, 3), 255, np.uint8)
            tile = np.hstack([left, sep, right])
            caption = f"{stem} f{fr:02d} · pre-label | gold ({len(shapes_at(other, fr))} nhãn)"
        else:
            tile = left
        path = args.out / f"{args.clip}_f{fr:02d}_{stem}.jpg"
        cv2.imwrite(str(path), tile)
        singles.append(path)
        items.append((caption, tile))

    if not args.no_sheet and items:
        sheet = args.out / f"{args.clip}_{stem}_evidence.jpg"
        O.contact_sheet(items, sheet, cols=2, tile_width=760)
        singles.append(sheet)

    print(f"✅ {len(items)} ảnh ({args.clip}, {stem}"
          f"{', có ảnh gold bên phải' if other is not None else ''}"
          f"{', đã làm mờ mặt/biển số' if args.privacy else ''})")
    for p in singles:
        print(f"   {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
