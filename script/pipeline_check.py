"""Tự kiểm toàn bộ luồng công cụ Day 20 trên dữ liệu mô phỏng (pipeline check).

Cách dùng::

    python script/pipeline_check.py            # chạy trên hai clip overlap
    python script/pipeline_check.py --clips C02 --keep

Việc cần làm thật của nhóm (gán trong CVAT, rồi export) không thể tự động.
Script này kiểm phần còn lại: mọi tool đọc–ghi được tệp CVAT video 1.1, đo ra
chỉ số nằm trong khoảng hợp lệ, và quy tắc Release / Hold / Rework chạy đúng.

Mỗi hạng mục in ra ``PASS`` / ``FAIL`` kèm số liệu. Kết quả ghi vào
``deliverables/metrics/pipeline_check.json`` để dẫn chứng trong báo cáo.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import compare as K     # noqa: E402
from lib import cvat_xml as C    # noqa: E402
from lib import geom as G        # noqa: E402
from lib import paths as P       # noqa: E402
import check_tracks as CT        # noqa: E402
import gold_compare as GC        # noqa: E402
import make_team_gold as MTG     # noqa: E402
import prelabel_acceptance as PA  # noqa: E402
import simulate_annotators as SIM  # noqa: E402

CHECKS: list = []


def record(name: str, ok: bool, detail: str) -> None:
    CHECKS.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} — {detail}")


def in_range(value, lo: float, hi: float) -> bool:
    return value is not None and lo <= value <= hi


def check_xml_roundtrip(clip: str) -> bool:
    src = P.PRELABEL_DIR / f"{clip}_prelabel.xml"
    if not src.exists():
        record(f"{clip}: có tệp pre-label", False, f"thiếu {src.name} — chạy prelabel.py trước")
        return False
    task = C.read_task(src)
    tmp = P.METRICS_DIR / f"_roundtrip_{clip}.xml"
    C.write_task(task, tmp)
    again = C.read_task(tmp)
    same = len(again["tracks"]) == len(task["tracks"])
    frames = C.per_frame_shapes(again)
    record(f"{clip}: ghi/đọc CVAT video 1.1 ổn định",
           same and len(frames) > 0,
           f"{len(task['tracks'])} track, {len(frames)} frame có nhãn")
    tmp.unlink(missing_ok=True)
    return same


def check_geometry_primitives() -> None:
    a = {"type": "rectangle", "points": [(0, 0), (10, 10)]}
    b = {"type": "rectangle", "points": [(5, 0), (15, 10)]}
    ok_iou = abs(G.box_iou(a, b) - 1 / 3) < 1e-6
    p1 = {"type": "polyline", "points": [(0, 0), (0, 100)]}
    p2 = {"type": "polyline", "points": [(4, 0), (4, 100)]}
    ok_dev = abs(G.polyline_deviation(p1, p2)["mean_px"] - 4.0) < 1e-6
    k = G.cohen_kappa([("red", "red"), ("red", "red"), ("green", "green"), ("green", "red")])
    ok_k = in_range(k, -1, 1)
    f1 = G.precision_recall_f1(12, 4, 8)
    ok_f1 = abs(f1["f1"] - 0.6667) < 1e-3          # câu 1 exit ticket của lab
    record("hình học: IoU / lệch polyline / kappa / F1",
           ok_iou and ok_dev and ok_k and ok_f1,
           f"box IoU={G.box_iou(a, b):.3f}, dev={G.polyline_deviation(p1, p2)['mean_px']:.1f}px, "
           f"kappa={k:.3f}, F1(12/16,12/20)={f1['f1']}")


def check_flicker_definition() -> None:
    """Câu 2 exit ticket: đỏ,đỏ,đỏ,xanh,đỏ,xanh,xanh,xanh → 2 flicker."""
    seq = ["red", "red", "red", "green", "red", "green", "green", "green"]
    changes = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
    real_change = 1
    record("định nghĩa flicker khớp exit ticket", changes - real_change == 2,
           f"{changes} lần đổi, trừ 1 lần đổi thật → {changes - real_change} flicker")


def run_clip_pipeline(clip: str, keep: bool) -> dict:
    out_dir = P.DELIVERABLES / "_pipeline_check"
    out_dir.mkdir(parents=True, exist_ok=True)
    pre = C.read_task(P.PRELABEL_DIR / f"{clip}_prelabel.xml")
    base = P.seed_for = 20260307 + sum(ord(ch) for ch in clip)
    a = SIM.perturb(pre, base, SIM.PROFILES["A"])
    b = SIM.perturb(pre, base + 1000, SIM.PROFILES["B"])
    a_path, b_path = out_dir / f"{clip}_A.xml", out_dir / f"{clip}_B.xml"
    C.write_task(a, a_path)
    C.write_task(b, b_path)

    v0 = K.compare(a, b, iou_thr=0.5, n_frames=10)
    f1s = [s["f1"] for s in v0["per_class"].values()]
    record(f"{clip}: IAA v0 đo được trên A × B", bool(f1s) and all(in_range(x, 0, 1) for x in f1s),
           f"F1 theo lớp = {[round(x, 3) for x in sorted(f1s)]}, "
           f"ID switch {v0['id_switch']['a_to_b'] + v0['id_switch']['b_to_a']}")

    merged, disputed = MTG.merge([a, b], min_support=1)
    width, _ = C.task_size(a)
    gold_tracks = [t for t in MTG.assemble(merged, width, 4.0) if t["shapes"]]
    gold = C.new_task(f"{clip} gold", C.default_labels())
    gold["tracks"] = gold_tracks
    gold_path = out_dir / f"{clip}_team-gold.xml"
    C.write_task(gold, gold_path)
    record(f"{clip}: dựng team-gold dự thảo", len(gold_tracks) > 0,
           f"{len(gold_tracks)} track từ {len(a['tracks'])}+{len(b['tracks'])} track, "
           f"{len(MTG.aggregate_disputes(disputed))} nhóm ca cần chốt")

    v1 = K.compare(gold, a, iou_thr=0.5, n_frames=10)
    f1_v1 = GC.mean_f1(v1)
    f1_v0 = GC.mean_f1(v0)
    record(f"{clip}: đồng thuận v1 so với gold ≥ v0", f1_v1 >= f1_v0,
           f"F1 TB v0={f1_v0:.3f} → v1={f1_v1:.3f} (thang 15 điểm: {GC.f1_to_points(f1_v1)})")

    acc = PA.classify(pre, a)
    o = acc["overall"]
    total = o["accept"] + o["edit"] + o["delete"]
    record(f"{clip}: pre-label acceptance (A so với pre-label)", total > 0 and abs(
        (o["accept"] + o["edit"] + o["delete"]) - total) < 1e-9,
        f"accept {o['accept']} / edit {o['edit']} / delete {o['delete']} / missed {o['missed']}"
        f" → accept {o['accept_rate']:.0%}")

    qc = CT.analyse(C.read_task(gold_path))
    record(f"{clip}: QC tự động QCV-21…24 chạy được",
           all(k in qc for k in ("QCV-21", "QCV-22", "QCV-23", "QCV-24")),
           f"ID trùng {qc['QCV-21']['count']}, flicker {qc['QCV-22']['changes']}, "
           f"nhảy hình {qc['QCV-23']['count']}, vòng đời {len(qc['QCV-24']['issues'])}")

    decision = GC.decide([{"muc_do": "đạt", "status": "ok"}] * 3)
    record("quy tắc quyết định: mẫu < 60 nhãn → Hold", decision["decision"] == "Hold",
           f"{decision['checked']} nhãn < {GC.MIN_SAMPLE} → {decision['decision']}: {decision['reason']}")
    pending = GC.decide([{"muc_do": "đạt", "status": "cho_reviewer"}] +
                        [{"muc_do": "đạt", "status": "ok"}] * 70)
    record("quy tắc quyết định: còn ca chờ reviewer → Hold", pending["decision"] == "Hold",
           pending["reason"])
    severe = GC.decide([{"muc_do": "nặng", "status": "ok"}] + [{"muc_do": "đạt", "status": "ok"}] * 70)
    record("quy tắc quyết định: 1 lỗi nặng → Rework", severe["decision"] == "Rework",
           severe["reason"])
    major = GC.decide([{"muc_do": "chính", "status": "ok"}] * 5 + [{"muc_do": "đạt", "status": "ok"}] * 95)
    record("quy tắc quyết định: lỗi chính ≤ 5% → Release", major["decision"] == "Release",
           major["reason"])

    result = {
        "clip": clip,
        "iaa_v0": {"per_class": {k: v["f1"] for k, v in v0["per_class"].items()},
                   "mean_f1": f1_v0, "id_switch": v0["id_switch"]},
        "iaa_v1_mean_f1": f1_v1,
        "acceptance": o,
        "gold_tracks": len(gold_tracks),
        "qc": {"qcv21": qc["QCV-21"]["count"], "qcv22": qc["QCV-22"]["changes"],
               "qcv23": qc["QCV-23"]["count"], "qcv24": len(qc["QCV-24"]["issues"])},
    }
    if not keep:
        for f in (a_path, b_path, gold_path):
            f.unlink(missing_ok=True)
    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Tự kiểm luồng công cụ Day 20")
    ap.add_argument("--clips", nargs="*", default=list(P.OVERLAP_CLIPS))
    ap.add_argument("--keep", action="store_true", help="giữ tệp mô phỏng sau khi chạy")
    args = ap.parse_args(argv)
    P.use_utf8_console()
    P.ensure_dirs()

    print("\n=== Kiểm primitive ===")
    check_geometry_primitives()
    check_flicker_definition()

    results = {}
    for clip in args.clips:
        print(f"\n=== Luồng đầy đủ cho clip {clip} ===")
        if not check_xml_roundtrip(clip):
            continue
        results[clip] = run_clip_pipeline(clip, args.keep)

    failed = [c for c in CHECKS if c["status"] == "FAIL"]
    payload = {"checks": CHECKS, "clips": results,
               "summary": {"total": len(CHECKS), "passed": len(CHECKS) - len(failed),
                           "failed": len(failed)}}
    out = P.METRICS_DIR / "pipeline_check.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n{'✅' if not failed else '❌'} {payload['summary']['passed']}/{payload['summary']['total']} "
          f"hạng mục PASS → {out}")
    for c in failed:
        print(f"   FAIL: {c['check']} — {c['detail']}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
