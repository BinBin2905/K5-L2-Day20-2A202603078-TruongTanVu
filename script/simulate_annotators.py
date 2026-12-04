"""Sinh hai bản "annotator giả lập" từ tệp pre-label để kiểm luồng số liệu.

⚠️  Đây là công cụ KIỂM PIPELINE, không phải kết quả gán thật của nhóm.
    Nó lấy tệp pre-label của một clip, áp nhiễu có chủ đích (tịnh tiến hình,
    sửa thuộc tính, xoá track sai, vẽ thêm track model bỏ sót) bằng RNG có seed
    để cho ra hai bản gán độc lập A và B. Chạy ``iaa_video.py`` /
    ``prelabel_acceptance.py`` / ``check_tracks.py`` trên đó để chắc rằng
    script đo đúng trước khi số liệu thật xuất hiện ở Task 3.

Cách dùng::

    python script/simulate_annotators.py --clip C02
    python script/simulate_annotators.py --clip C06 --out deliverables/_pipeline_check
"""

from __future__ import annotations

import argparse
import copy
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import paths as P      # noqa: E402

# Hồ sơ hành vi: xác suất xoá / sửa track, độ lệch hình và thuộc tính.
PROFILES = {
    "A": {"delete": 0.10, "edit": 0.45, "shift_px": 6.0, "jitter_px": 2.0,
          "attr_change": 0.18, "add_tracks": 2, "split": 0.18},
    "B": {"delete": 0.16, "edit": 0.38, "shift_px": 9.0, "jitter_px": 3.0,
          "attr_change": 0.26, "add_tracks": 3, "split": 0.24},
}
CLASS_SHIFT = {"drivable": 1.4, "lane": 1.0, "road_curb": 0.8,
               "traffic_light": 1.8, "traffic_sign": 1.5}
# Người gán bất đồng về nét/màu/vị trí vạch/nhóm biển — không đảo ``side`` của bó
# vỉa vì trái/phải suy ra được từ vị trí, và CVAT project cũng không có trường đó.
ATTR_SWAP = {
    "drivable": {"area_type": ("direct", "alternative")},
    "lane": {"style": ("solid", "dashed"), "color": ("white", "yellow"),
             "position": ("L1", "R1", "L2", "R2")},
    "traffic_light": {"color": ("red", "green", "yellow", "off")},
    "traffic_sign": {"group": ("prohibitory", "warning", "information", "mandatory")},
}


def _shift_points(shape: dict, dx: float, dy: float, jitter: float,
                  rng: random.Random) -> None:
    scale = CLASS_SHIFT.get(shape.get("_label", ""), 1.0)
    pts = []
    for x, y in shape["points"]:
        jx = rng.gauss(0.0, jitter) * scale
        jy = rng.gauss(0.0, jitter) * scale
        pts.append((round(x + dx * scale + jx, 2), round(y + dy * scale + jy, 2)))
    shape["points"] = pts


def _swap_attr(shape: dict, rng: random.Random, prob: float) -> None:
    label = shape.get("_label", "")
    swaps = ATTR_SWAP.get(label, {})
    if not swaps or rng.random() > prob:
        return
    name, values = rng.choice(list(swaps.items()))
    current = shape.setdefault("attrs", {}).get(name)
    candidates = [v for v in values if v != current]
    if candidates:
        shape["attrs"][name] = rng.choice(candidates)


def perturb(task: dict, seed: int, profile: dict) -> dict:
    """Áp nhiễu lên mọi track của ``task``; trả về task mới (không sửa bản gốc)."""
    rng = random.Random(seed)
    out = copy.deepcopy(task)
    kept = []
    for track in out["tracks"]:
        roll = rng.random()
        # Không xoá cả vùng mặt đường: người thật sửa polygon chứ không bỏ lớp này.
        if roll < profile["delete"] and track["label"] != "drivable":
            continue                                   # annotator xoá track sai của model
        is_edit = roll < profile["delete"] + profile["edit"]
        dx = rng.gauss(0.0, profile["shift_px"]) if is_edit else rng.gauss(0.0, 1.0)
        dy = rng.gauss(0.0, profile["shift_px"] / 2.0) if is_edit else 0.0
        jitter = profile["jitter_px"] if is_edit else 0.6
        for shape in track["shapes"].values():
            shape["_label"] = track["label"]
            _shift_points(shape, dx, dy, jitter, rng)
            _swap_attr(shape, rng, profile["attr_change"] if is_edit else 0.04)
            shape.pop("_label")
        kept.append(track)

    next_id = max((t["id"] for t in kept), default=-1) + 1

    # Cắt track khi bị che: cùng một vật thể nhưng hai ID khác nhau → ID switch.
    for track in list(kept):
        keys = sorted(track["shapes"])
        if len(keys) < 6 or rng.random() > profile["split"]:
            continue
        cut = keys[len(keys) // 2]
        tail = {f: copy.deepcopy(track["shapes"][f]) for f in keys if f >= cut}
        for f in keys:
            if f >= cut:
                del track["shapes"][f]
        for shape in tail.values():
            shape["keyframe"] = 1
        kept.append({"id": next_id, "label": track["label"], "source": "manual",
                     "shapes": tail})
        next_id += 1

    # Model bỏ sót → annotator vẽ thêm. Giả lập bằng một track dịch khỏi track có sẵn.
    by_label: dict = {}
    for track in kept:
        by_label.setdefault(track["label"], []).append(track)
    for _ in range(profile["add_tracks"]):
        pool = by_label.get("lane") or by_label.get("traffic_sign") or by_label.get("road_curb")
        if not pool:
            break
        src = rng.choice(pool)
        clone = copy.deepcopy(src)
        clone["id"] = next_id
        next_id += 1
        off = rng.choice([-160.0, -110.0, 110.0, 160.0])
        for shape in clone["shapes"].values():
            shape["_label"] = clone["label"]
            _shift_points(shape, off, 0.0, 2.0, rng)
            shape.pop("_label")
        kept.append(clone)

    out["tracks"] = kept
    out["name"] = f"{task['name']} · mô phỏng"
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sinh A/B giả lập từ pre-label (kiểm pipeline)")
    ap.add_argument("--clip", required=True)
    ap.add_argument("--in", dest="src", type=Path, default=None,
                    help="mặc định deliverables/prelabels/<clip>_prelabel.xml")
    ap.add_argument("--out", type=Path, default=P.DELIVERABLES / "_pipeline_check")
    ap.add_argument("--seed", type=int, default=20260307)
    args = ap.parse_args(argv)
    P.use_utf8_console()

    src = args.src or (P.PRELABEL_DIR / f"{args.clip}_prelabel.xml")
    if not src.exists():
        raise SystemExit(f"Không thấy pre-label: {src}\n  chạy: python script/prelabel.py --clips {args.clip}")
    task = C.read_task(src)
    args.out.mkdir(parents=True, exist_ok=True)

    base_seed = args.seed + sum(ord(ch) for ch in args.clip)
    for who, profile in PROFILES.items():
        variant = perturb(task, base_seed + (0 if who == "A" else 1000), profile)
        variant["name"] = f"{args.clip} · annotator {who} (mô phỏng)"
        path = args.out / f"{args.clip}_{who}.xml"
        C.write_task(variant, path)
        print(f"  ✓ {path.name}: {len(variant['tracks'])}/{len(task['tracks'])} track giữ lại")
    print(f"\n⚠️  Tệp mô phỏng — chỉ dùng để kiểm script, không nộp làm kết quả gán.")
    print(f"   Kiểm: python script/iaa_video.py {args.out}/{args.clip}_A.xml {args.out}/{args.clip}_B.xml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
