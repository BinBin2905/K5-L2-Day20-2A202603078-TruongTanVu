"""So từng annotator với team-gold và ra quyết định Release / Hold / Rework.

Cách dùng::

    python script/gold_compare.py submission/cvat_export/day20_c02_gold.xml \\
        submission/cvat_export/day20_c02_ann1.xml submission/cvat_export/day20_c02_ann2.xml \\
        --qc submission/qc2_sheet.csv --md submission/decision.md

Quy tắc quyết định (mục 7 của lab, giữ nguyên như Day 20):

* ``qc2_sheet.csv`` có ≥ 1 lỗi **nặng** → **Rework**
* tỉ lệ lỗi **chính** > 5% số nhãn kiểm → **Rework**
* còn ca mơ hồ ``status = cho_reviewer`` → **Hold**
* còn lại → **Release**
* mẫu < 60 nhãn → cảnh báo "kiểm thêm", chưa đủ căn cứ chốt

Điểm kết quả nhãn quy đổi theo thang của mục 8: F1 0,50 → 0 điểm, 0,85 → 15 điểm (tuyến tính).

``qc2_sheet.csv`` cần các cột: ``mau_id, clip, frame, nhan, track_id, ma_qc, muc_do, mo_ta, status``
với ``muc_do`` ∈ {nặng, chính, nhẹ, đạt} và ``status`` ∈ {ok, cho_reviewer}.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import compare as K   # noqa: E402
from lib import cvat_xml as C  # noqa: E402
from lib import paths as P     # noqa: E402

SEVERE = {"nặng", "nang", "severe", "critical"}
MAJOR = {"chính", "chin", "major"}
MINOR = {"nhẹ", "nhe", "minor"}
PASS = {"đạt", "dat", "ok", "pass", ""}
MIN_SAMPLE = 60


def read_qc(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return [row for row in csv.DictReader(fh) if (row.get("mau_id") or "").strip()]


def decide(qc_rows: list[dict]) -> dict:
    checked = len(qc_rows)
    severe = sum(1 for r in qc_rows if (r.get("muc_do") or "").strip().lower() in SEVERE)
    major = sum(1 for r in qc_rows if (r.get("muc_do") or "").strip().lower() in MAJOR)
    minor = sum(1 for r in qc_rows if (r.get("muc_do") or "").strip().lower() in MINOR)
    pending = sum(1 for r in qc_rows if (r.get("status") or "").strip().lower() == "cho_reviewer")
    major_rate = major / checked if checked else 0.0

    if severe >= 1:
        verdict, reason = "Rework", f"{severe} lỗi nặng (≥ 1 lỗi nặng → Rework)"
    elif major_rate > 0.05:
        verdict, reason = "Rework", f"lỗi chính {major}/{checked} = {major_rate:.1%} (> 5% → Rework)"
    elif pending > 0:
        verdict, reason = "Hold", f"còn {pending} ca mơ hồ chờ reviewer chốt"
    elif checked < MIN_SAMPLE:
        verdict, reason = "Hold", f"mẫu {checked} < {MIN_SAMPLE} nhãn — chưa đủ căn cứ, kiểm thêm"
    else:
        verdict, reason = "Release", (f"mẫu {checked} nhãn, 0 lỗi nặng, "
                                      f"lỗi chính {major_rate:.1%} ≤ 5%, không còn ca chờ")
    return {
        "decision": verdict, "reason": reason, "checked": checked,
        "severe": severe, "major": major, "minor": minor,
        "major_rate": round(major_rate, 4), "pending_reviewer": pending,
        "sample_enough": checked >= MIN_SAMPLE,
    }


def f1_to_points(f1: float) -> float:
    """Thang mục 8: F1 0,50 → 0 điểm; 0,85 → 15 điểm; tuyến tính, chặn hai đầu."""
    return round(max(0.0, min(15.0, (f1 - 0.50) / 0.35 * 15.0)), 2)


def mean_f1(res: dict) -> float:
    """F1 trung bình có trọng số theo số nhãn thật (TP+FN) của gold."""
    num = den = 0.0
    for stats in res["per_class"].values():
        weight = stats["tp"] + stats["fn"]
        num += weight * stats["f1"]
        den += weight
    return round(num / den, 4) if den else 0.0


def compare_with_gold(gold: dict, annot: dict, sample: int | None) -> dict:
    res = K.compare(gold, annot, iou_thr=0.5, n_frames=sample)
    f1 = mean_f1(res)
    kappas = [v["kappa"] for attrs in res["kappa"].values() for v in attrs.values()
              if v["kappa"] is not None]
    return {
        "annotator": None,
        "mean_f1": f1,
        "points_estimate": f1_to_points(f1),
        "kappa_min": round(min(kappas), 3) if kappas else None,
        "kappa_mean": round(sum(kappas) / len(kappas), 3) if kappas else None,
        "id_switch": res["id_switch"],
        "per_class": res["per_class"],
        "kappa": res["kappa"],
        "frames_used": res["frames_used"],
    }


def render_markdown(gold_name: str, rows: list[dict], decision: dict | None) -> list[str]:
    lines = [
        f"### So với team-gold — `{gold_name}`",
        "",
        "| Người gán | F1 TB | Điểm quy đổi (thang 15) | Kappa TB | Kappa thấp nhất | ID switch |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        sw = r["id_switch"]["a_to_b"] + r["id_switch"]["b_to_a"]
        lines.append(f"| `{r['annotator']}` | **{r['mean_f1']:.3f}** | {r['points_estimate']} | "
                     f"{r['kappa_mean'] if r['kappa_mean'] is not None else '—'} | "
                     f"{r['kappa_min'] if r['kappa_min'] is not None else '—'} | {sw} |")
    lines += ["", "F1 theo lớp:", "", "| Người gán | " + " | ".join(f"`{c}`" for c in rows[0]["classes"] if rows) + " |",
              "|---" * (len(rows[0].get("classes", [])) + 1) + "|"]
    for r in rows:
        cells = " | ".join(f"{r['per_class'][c]['f1']:.3f}" for c in r["classes"])
        lines.append(f"| `{r['annotator']}` | {cells} |")

    if decision:
        lines += [
            "",
            f"**Quyết định: {decision['decision']}** — {decision['reason']}",
            "",
            f"Mẫu kiểm: {decision['checked']} nhãn · nặng {decision['severe']} · "
            f"chính {decision['major']} ({decision['major_rate']:.1%}) · "
            f"nhẹ {decision['minor']} · chờ reviewer {decision['pending_reviewer']}",
        ]
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="gold_compare: annotator × team-gold + quyết định lô")
    ap.add_argument("gold", type=Path)
    ap.add_argument("annotators", type=Path, nargs="*")
    ap.add_argument("--sample", type=int, default=10, help="số frame cách đều (0 = mọi frame)")
    ap.add_argument("--qc", type=Path, default=None, help="qc2_sheet.csv để áp quy tắc quyết định")
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--md", type=Path, default=None)
    args = ap.parse_args(argv)
    P.use_utf8_console()

    if not args.gold.exists():
        raise SystemExit(f"Không thấy team-gold: {args.gold}")
    gold = C.read_task(args.gold)

    rows = []
    for path in args.annotators:
        if not path.exists():
            raise SystemExit(f"Không thấy tệp annotator: {path}")
        row = compare_with_gold(gold, C.read_task(path), args.sample or None)
        row["annotator"] = path.name
        row["classes"] = sorted(row["per_class"])
        rows.append(row)

    decision = None
    if args.qc:
        if not args.qc.exists():
            raise SystemExit(f"Không thấy phiếu QC: {args.qc}")
        decision = decide(read_qc(args.qc))

    print("\n## gold_compare")
    for line in render_markdown(args.gold.name, rows, decision):
        print(line)

    payload = {"gold": str(args.gold), "annotators": rows, "decision": decision}
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        block = "\n".join(render_markdown(args.gold.name, rows, decision))
        with args.md.open("a", encoding="utf-8") as fh:
            fh.write("\n" + block + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
