"""Đo đồng thuận liên annotator (IAA v0/v1) trên hai tệp CVAT for video 1.1.

Cách dùng::

    python script/iaa_video.py deliverables/cvat_export/C02_A.xml deliverables/cvat_export/C02_B.xml
    python script/iaa_video.py A.xml B.xml --sample 10 --md deliverables/iaa_report.md --json deliverables/metrics/iaa_C02.json

Chỉ số (khớp bảng Task 4 của lab):

* F1 theo lớp — hai nhãn khớp khi điểm giống nhau ≥ ``--iou`` (box/polygon: IoU;
  polyline: giao đoạn theo đứng × lệch ngang), gán cực tiểu bằng Hungarian.
* Độ lệch polyline — trung bình / p90 theo pixel giữa hai vạch cùng phần tử,
  ngưỡng quy ước Day 11 là ≤ 5 px.
* Cohen's kappa thuộc tính — đo trên các cặp nhãn đã khớp (màu đèn, nét vạch…).
* ID switch — cùng một vật thể nhưng hai người gán ID khác nhau.
* Flicker — thuộc tính của một track đổi giữa hai frame liền kề (đo riêng từng
  tệp, ở đây báo cả hai phía).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import compare as K   # noqa: E402
from lib import paths as P     # noqa: E402


def render_markdown(res: dict, a_name: str, b_name: str, title: str) -> list[str]:
    lines = [
        f"### {title}",
        "",
        f"So `{a_name}` × `{b_name}` — {res['frames_used']} frame, "
        f"ngưỡng khớp {res['iou_threshold']}.",
        "",
        "| Lớp | TP | FP | FN | Precision | Recall | F1 | Lệch vạch TB (px) | p90 | ≤5px |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, s in sorted(res["per_class"].items()):
        dev = s.get("deviation_mean_px", "—")
        p90 = s.get("deviation_p90_px", "—")
        ok = f"{s['deviation_ok_5px']}/{s['deviation_pairs']}" if "deviation_pairs" in s else "—"
        lines.append(
            f"| `{label}` | {s['tp']} | {s['fp']} | {s['fn']} | {s['precision']:.3f} | "
            f"{s['recall']:.3f} | **{s['f1']:.3f}** | {dev} | {p90} | {ok} |")

    if res["kappa"]:
        lines += ["", "| Lớp | Thuộc tính | n | Đồng thuận | Kappa | Đọc |", "|---|---|---:|---:|---:|---|"]
        for label, attrs in sorted(res["kappa"].items()):
            for name, v in sorted(attrs.items()):
                k = v["kappa"]
                verdict = ("—" if k is None else "tốt (≥0,8)" if k >= 0.8
                           else "chấp nhận được" if k >= 0.6 else "cần sửa quy tắc (<0,6)")
                lines.append(f"| `{label}` | `{name}` | {v['n']} | {v['agreement']:.3f} | "
                             f"**{k if k is not None else '—'}** | {verdict} |")

    sw = res["id_switch"]
    lines += [
        "",
        f"**ID switch:** {sw['a_to_b']} (A→B) / {sw['b_to_a']} (B→A) trên "
        f"{sw['matched_pairs']} cặp track khớp. "
        "Cao ⇒ quy tắc nối track khi bị che chưa rõ.",
        "",
        f"**Số nhãn:** {a_name} = {res['n_shapes_a']}, {b_name} = {res['n_shapes_b']} "
        "(tính theo frame × hình sau nội suy).",
    ]
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Đo IAA giữa hai tệp CVAT video 1.1")
    ap.add_argument("file_a", type=Path)
    ap.add_argument("file_b", type=Path)
    ap.add_argument("--classes", nargs="*", default=None)
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--sample", type=int, default=10, help="số frame cách đều (0 = mọi frame)")
    ap.add_argument("--label", default=None, help="nhãn đề mục, mặc định tên clip")
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--md", type=Path, default=None, help="ghi thêm vào báo cáo markdown")
    ap.add_argument("--with-flicker", action="store_true",
                    help="đo flicker và nhảy hình học của từng tệp kèm theo")
    args = ap.parse_args(argv)
    P.use_utf8_console()

    for f in (args.file_a, args.file_b):
        if not f.exists():
            raise SystemExit(f"Không thấy tệp: {f}")

    a, b = K.load(args.file_a), K.load(args.file_b)
    res = K.compare(a, b, classes=args.classes, iou_thr=args.iou,
                    n_frames=args.sample or None)
    title = args.label or f"{args.file_a.stem} × {args.file_b.stem}"

    if args.with_flicker:
        for name, task in ((args.file_a.name, a), (args.file_b.name, b)):
            fl = K.flicker(task)
            gj = K.geometry_jumps(task)
            res.setdefault("single_file", {})[name] = {
                "flicker": {"changes": fl["changes"], "pairs": fl["adjacent_pairs"],
                            "rate": fl["rate"]},
                "geometry_jump": {"over_10px": gj["count"], "pairs": gj["adjacent_pairs"],
                                  "p90_px": gj["p90_px"], "max_px": gj["max_px"]},
            }
            print(f"  flicker {name}: {fl['changes']} lần đổi / {fl['adjacent_pairs']} cặp frame "
                  f"(tỉ lệ {fl['rate']:.3f})")
            print(f"  nhảy hình {name}: {gj['count']}/{gj['adjacent_pairs']} cặp nhảy >10 px "
                  f"(p90 {gj['p90_px']} px, max {gj['max_px']} px)")

    print(f"\n## IAA — {title}")
    for line in render_markdown(res, args.file_a.name, args.file_b.name, title):
        print(line)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n→ JSON: {args.json}")
    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        block = "\n".join(render_markdown(res, args.file_a.name, args.file_b.name, title))
        with args.md.open("a", encoding="utf-8") as fh:
            fh.write("\n" + block + "\n")
        print(f"→ đã nối vào {args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
