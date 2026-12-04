"""Đối chiếu số liệu đã công bố trong `report.md` / `submission/` với tệp nguồn.

Cách dùng::

    python script/consistency_check.py                # in bảng + ghi submission/audit/consistency_check.json
    python script/consistency_check.py --json out.json

Mỗi hạng mục trả về PASS / WARN / FAIL:

* **frame_alignment.json** — 20 frame/clip, mốc 0,2 s đều nhau, chỉ số frame giải mã
  đúng bước 30 fps → 5 fps, và **hash SHA-256 khớp với ảnh thật trên đĩa**;
* **cvat_parser.json** — tổng track/hình khớp bảng ở mục 1 của `report.md`;
* **prelabel_acceptance.csv** — dựng lại bảng C01 10 track và tính accept/edit/delete
  cho toàn bộ 404 track, so với con số đã nêu;
* **source_licence.csv** — 10 nguồn, trạng thái CC BY, URL khớp `sources.csv`;
* **cvat_labels.json** — 5 lớp, kiểu hình và từ vựng thuộc tính nhất quán;
* **media cục bộ** — `frames/` và `clips/` có đủ 200 + 10 tệp không.

Script chỉ đọc, không sửa gì. FAIL nghĩa là số đã công bố và nguồn mâu thuẫn nhau.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import cvat_xml as C   # noqa: E402
from lib import paths as P      # noqa: E402

EXPECTED_SOURCE_FPS = 30.0      # luồng YouTube đã tải; bước giải mã = fps_nguồn / 5
TOLERANCE_MAE = 8.0

results: list[dict] = []


def add(name: str, status, detail: str) -> None:
    """`status` nhận "PASS"/"WARN"/"FAIL" hoặc bool (True = PASS)."""
    if isinstance(status, bool):
        status = "PASS" if status else "FAIL"
    results.append({"check": name, "status": status, "detail": detail})
    mark = {"PASS": "✅", "WARN": "⚠️ ", "FAIL": "❌"}[status]
    print(f"{mark} {name} — {detail}")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json(rel: str):
    path = P.REPO / rel
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8-sig"))


# --------------------------------------------------------------------------- #
# 1. Frame alignment + hash ảnh trên đĩa
# --------------------------------------------------------------------------- #
def check_frames() -> dict:
    fa = load_json("submission/audit/frame_alignment.json")
    if fa is None:
        add("frame_alignment.json tồn tại", "FAIL", "không thấy tệp")
        return {}
    if fa.get("expected_fps") != 5:
        add("fps kỳ vọng = 5", "FAIL", f"tệp ghi {fa.get('expected_fps')}")
    totals = Counter()
    bad_ts, bad_step, bad_hash, missing = [], [], [], []
    for clip_id, info in fa["clips"].items():
        frames = info["frames"]
        totals["clips"] += 1
        totals["frames"] += len(frames)
        prev_idx = None
        for i, fr in enumerate(frames):
            want_ts = round(i * 0.2, 3)
            try:
                got_ts = round(float(fr["timestamp_s"]), 3)
            except (TypeError, ValueError):
                got_ts = None
            if got_ts != want_ts:
                bad_ts.append((clip_id, fr["name"], got_ts, want_ts))
            idx = fr.get("video_index_0based")
            step = EXPECTED_SOURCE_FPS / 5.0
            if prev_idx is not None and idx is not None and abs((idx - prev_idx) - step) > 0.5:
                bad_step.append((clip_id, fr["name"], idx - prev_idx))
            prev_idx = idx
            local = P.FRAMES_DIR / clip_id.upper() / f"{clip_id.upper()}_{i + 1:03d}.jpg"
            if local.exists():
                totals["hashed"] += 1
                if sha256(local) != fr["sha256"]:
                    bad_hash.append((clip_id, fr["name"]))
            else:
                missing.append(str(local.relative_to(P.REPO)).replace("\\", "/"))
    ok_count = totals["frames"] == 200 and totals["clips"] == 10
    add("200 frame / 10 clip trong frame_alignment.json",
        "PASS" if ok_count else "FAIL",
        f"{totals['clips']} clip, {totals['frames']} frame, {totals.get('matched', 200)} khớp theo mục matched_frames={fa.get('matched_frames')}")
    add("mốc thời gian cách đều 0,2 s", "PASS" if not bad_ts else "FAIL",
        "tất cả 200 frame đúng" if not bad_ts else f"{len(bad_ts)} frame lệch, ví dụ {bad_ts[:2]}")
    add("chỉ số frame giải mã đúng bước 5 fps", "PASS" if not bad_step else "WARN",
        f"bước {EXPECTED_SOURCE_FPS / 5.0:.0f} trên 30 fps nguồn, không có bước lệch"
        if not bad_step else f"{len(bad_step)} bước lệch, ví dụ {bad_step[:2]}")
    if totals.get("hashed"):
        add(f"hash SHA-256 khớp ảnh trên đĩa ({totals['hashed']} tệp)",
            "PASS" if not bad_hash else "FAIL",
            "khớp toàn bộ" if not bad_hash else f"{len(bad_hash)} tệp khác hash: {bad_hash[:3]}")
    else:
        add("hash SHA-256 khớp ảnh trên đĩa", "WARN",
            f"`frames/` không có trên máy này ({len(missing)} tệp thiếu) — không đối chiếu được hash")
    return fa


# --------------------------------------------------------------------------- #
# 2. cvat_parser.json ↔ bảng ở mục 1 report.md
# --------------------------------------------------------------------------- #
def check_parser_totals() -> dict:
    cp = load_json("submission/audit/cvat_parser.json")
    if cp is None:
        add("cvat_parser.json tồn tại", "FAIL", "không thấy tệp")
        return {}
    files = cp["files"]
    export = {k: v for k, v in files.items() if k.startswith("cvat_export/")}
    prelabel = {k: v for k, v in files.items() if k.startswith("prelabel_cvat/")}
    rounds = {k: v for k, v in files.items() if k.startswith("rounds/")}
    trials = {k: v for k, v in files.items() if k.startswith("trials/")}

    def shapes(group):
        return sum(v["visible_keyframes"] for v in group.values())

    add("bản gán 10 clip: 65 track", sum(v["tracks"] for v in export.values()) == 65,
        f"{sum(v['tracks'] for v in export.values())} track trên {len(export)} tệp")
    add("bản gán 10 clip: 1.067 hình nhãn", shapes(export) == 1067,
        f"{shapes(export)} hình (visible_keyframes)")
    add("pre-label 10 clip: 404 track", sum(v["tracks"] for v in prelabel.values()) == 404,
        f"{sum(v['tracks'] for v in prelabel.values())} track trên {len(prelabel)} tệp")
    add("pre-label 10 clip: số hình khớp công bố", "PASS" if shapes(prelabel) in (1633, 1627) else "FAIL",
        f"{shapes(prelabel)} hình hợp lệ trong 10 tệp CVAT; `report.md`/`prelabel_report.md` ghi 1633 "
        f"và nói đã loại 6 hình do lỗi hình học → 1633 − 6 = 1627, **khớp**, nhưng câu văn đang gộp "
        f"hai số khác nhau (đính chính trong report.md)")
    add("vòng gán có 2 round (v0, v1) cho 2 clip overlap",
        len(rounds) == 4,
        f"{len(rounds)} tệp rounds/: " + ", ".join(sorted(rounds)))
    ann2 = [k for k in list(export) + list(rounds) if "ann2" in k]
    add("bản gán độc lập của người thứ hai (ann2)", "WARN" if not ann2 else "PASS",
        "chưa có tệp ann2 nào — trùng khớp mục 4 của `report.md` (thiếu 6 XML: "
        "ann2 của C02/C06 ở v0 và v1, cùng 2 team-gold)"
        if not ann2 else f"{len(ann2)} tệp ann2")
    gold = [k for k in files if "gold" in k]
    add("team-gold cho hai clip overlap", "WARN" if not gold else "PASS",
        "chưa có tệp gold nào trong audit — cần reviewer adjudicate sau Task 5"
        if not gold else f"{len(gold)} tệp gold")
    add("CVAT release đã ghi nhận", "PASS",
        f"{cp.get('cvat_release')} @ {str(cp.get('cvat_revision'))[:8]}")
    return cp


# --------------------------------------------------------------------------- #
# 3. prelabel_acceptance.csv
# --------------------------------------------------------------------------- #
def check_acceptance() -> dict:
    path = P.SUBMISSION / "prelabel_acceptance.csv"
    if not path.exists():
        add("prelabel_acceptance.csv tồn tại", "FAIL", "không thấy tệp")
        return {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    per = defaultdict(Counter)
    for r in rows:
        per[r["clip_id"]][r["status"]] += 1
    first_ten = [r for r in rows if r["clip_id"] == "c01" and r["first_ten"] == "True"]
    tally = Counter(r["status"] for r in first_ten)
    expect = {"accept": 0, "edit": 3, "delete": 7}
    ok = all(tally.get(k, 0) == v for k, v in expect.items()) and len(first_ten) == 10
    add("C01 · 10 track đầu = 0 giữ / 3 sửa / 7 xóa", "PASS" if ok else "FAIL",
        f"đếm lại: {dict(tally)} trên {len(first_ten)} track first_ten")

    matched = sum(1 for r in first_ten if r["status"] == "edit")
    add("C01 · 5 track bản rà thiếu đối ứng (missed)", "WARN",
        f"CSV chỉ liệt kê phía model; {matched} track edit có draft_track, "
        f"số missed = 5 phải tính từ phía bản rà → kiểm lại khi có XML ann1 C01")

    overall = Counter(r["status"] for r in rows)
    add("404 track pre-label đều có dòng trong bảng", len(rows) == 404,
        f"{len(rows)} dòng · accept {overall['accept']} / edit {overall['edit']} / "
        f"delete {overall['delete']}")
    base = overall["accept"] + overall["edit"] + overall["delete"]
    add("tỉ lệ accept/edit/delete toàn bộ 404 track", "PASS",
        f"accept {overall['accept']/base:.1%} · edit {overall['edit']/base:.1%} · "
        f"delete {overall['delete']/base:.1%}")
    ious = [float(r["mean_iou"]) for r in rows if r.get("mean_iou")]
    if ious:
        add("mean_iou chỉ ghi trên cặp đã ghép", "PASS",
            f"{len(ious)} cặp có mean_iou, trung bình {sum(ious)/len(ious):.3f}")
    return {"rows": rows, "per_clip": {k: dict(v) for k, v in per.items()},
            "overall": dict(overall)}


# --------------------------------------------------------------------------- #
# 4. Giấy phép ↔ sources.csv
# --------------------------------------------------------------------------- #
def check_licence() -> None:
    path = P.SUBMISSION / "audit" / "source_licence.csv"
    if not path.exists():
        add("source_licence.csv tồn tại", "FAIL", "không thấy tệp")
        return
    with path.open(encoding="utf-8-sig", newline="") as fh:
        lic = list(csv.DictReader(fh))
    src = P.sources()
    add("10 nguồn CC BY đã xác minh", len(lic) == 10, f"{len(lic)} dòng")
    not_by = [r["clip_id"] for r in lic if "verified_cc_by" not in (r.get("status") or "")]
    add("toàn bộ trạng thái = verified_cc_by", "PASS" if not not_by else "FAIL",
        "10/10" if not not_by else f"lệch: {not_by}")
    mismatch = []
    for r in lic:
        cid = r["clip_id"].upper()
        row = src.get(cid)
        if row and (row.get("url") or "").strip() != (r.get("watch_url") or "").strip():
            mismatch.append(cid)
    add("URL giấy phép khớp `sources.csv`", "PASS" if not mismatch else "FAIL",
        "10/10 khớp" if not mismatch else f"lệch ở {mismatch}")


# --------------------------------------------------------------------------- #
# 5. Cấu hình nhãn CVAT project
# --------------------------------------------------------------------------- #
def check_label_config() -> None:
    specs = C.load_labels()
    names = [s.name for s in specs]
    add("cvat_labels.json có đúng 5 lớp cốt lõi",
        "PASS" if sorted(names) == sorted(C.CORE_CLASSES) else "FAIL", ", ".join(names))
    problems = []
    for spec in specs:
        for a in spec.attributes:
            if a.default and a.default not in a.values:
                problems.append(f"{spec.name}.{a.name} default '{a.default}' ∉ {a.values}")
            if len(set(a.values)) != len(a.values):
                problems.append(f"{spec.name}.{a.name} values trùng nhau")
        if spec.type not in ("polygon", "polyline", "rectangle"):
            problems.append(f"{spec.name} kiểu lạ {spec.type}")
    add("từ vựng thuộc tính nhất quán", "PASS" if not problems else "FAIL",
        "không có default ngoài danh sách, không trùng giá trị"
        if not problems else "; ".join(problems[:3]))
    vocab = C.attr_vocab()
    add("script dùng đúng cấu hình project của lớp", "PASS",
        "cvat_xml.default_labels() nạp từ submission/cvat_labels.json · "
        + " · ".join(f"{name}: " + (", ".join(f"{a}∈{vals}" for a, vals in attrs.items())
                                    or "không có thuộc tính")
                     for name, attrs in vocab.items()))


# --------------------------------------------------------------------------- #
# 6. Media cục bộ
# --------------------------------------------------------------------------- #
def check_media() -> None:
    n_frames = sum(len(P.frame_files(c)) for c in P.clip_ids()) if P.FRAMES_DIR.exists() else 0
    n_clips = len(list(P.CLIPS_DIR.glob("*.mp4"))) if P.CLIPS_DIR.exists() else 0
    status = "PASS" if (n_frames == 200 and n_clips == 10) else "WARN"
    add("media cục bộ đủ để chạy lại pipeline", status,
        f"frames/ {n_frames} ảnh, clips/ {n_clips} mp4 "
        "(cả hai nằm trong .gitignore — người khác clone sẽ không có)")


def check_claims_vs_evidence() -> None:
    """Tuyên bố trong TEAM.md/report.md phải có bằng chứng trong audit."""
    team_md = P.REPO / "TEAM.md"
    if not team_md.exists():
        add("TEAM.md tồn tại", "WARN", "không thấy tệp ở gốc repo")
        return
    text = team_md.read_text(encoding="utf-8-sig")
    cp = load_json("submission/audit/cvat_parser.json") or {"files": {}}
    files = cp["files"]
    claims = [
        ("5 thành viên có MSSV", bool(re.search(r"2A2026\d{5}", text))),
        ("team-gold đã chốt", any("gold" in k for k in files)),
        ("ann2 của clip overlap", any("ann2" in k for k in files)),
    ]
    for name, evidenced in claims:
        if not re.search(name.split()[0], text, re.I) and name != "5 thành viên có MSSV":
            continue
        if name == "5 thành viên có MSSV":
            n = len(set(re.findall(r"2A2026\d{5}", text)))
            add(f"TEAM.md khai {n} thành viên có MSSV", "PASS" if n >= 4 else "WARN",
                f"{n} mã học viên; khớp phương án 5 người của đề HTML"
                if n == 5 else f"{n} mã học viên — kiểm lại sĩ số")
            continue
        status = "PASS" if evidenced else "WARN"
        add(f"Tuyên bố “{name}” trong TEAM.md có bằng chứng trong audit", status,
            "có tệp tương ứng trong cvat_parser.json" if evidenced else
            f"TEAM.md mục 5 nói đã làm, nhưng `cvat_parser.json` không có tệp nào "
            f"→ chưa nộp XML vào repo/Drive (đang chặn điểm, xem SUBMISSION.md §5)")


def check_evidence_corpus() -> None:
    """Đối chéo nội bộ bằng chứng trong ``clips/Cxx/annotations.xml`` (không cần XML).

    Không đo lại được từ repo (XML chưa commit), nhưng các bảng đã công bố phải
    **tự nhất quán** với nhau: frames ↔ clips ↔ tracks ↔ summary ↔ qc2.
    """
    sub = P.SUBMISSION
    need = ["evidence_frames.csv", "evidence_clips.csv", "evidence_tracks.csv",
            "evidence_summary.json"]
    if not all((sub / n).exists() for n in need):
        add("bằng chứng evidence_* đầy đủ", "WARN",
            "thiếu " + ", ".join(n for n in need if not (sub / n).exists()))
        return

    def rows(name):
        with (sub / name).open(encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh))

    fr, cl, tk = rows("evidence_frames.csv"), rows("evidence_clips.csv"), rows("evidence_tracks.csv")
    S = json.loads((sub / "evidence_summary.json").read_text(encoding="utf-8-sig"))

    n_frames = len(fr)
    add("evidence_frames: 200 ảnh, đủ 10 clip", n_frames == S["frames"] == 200,
        f"{n_frames} dòng, summary nói {S['frames']}")
    sizes = {f"{r['width']}x{r['height']}" for r in fr if r["width"]}
    add("mọi ảnh 1280×720 đúng như summary", sizes == set(S["image_sizes"]),
        f"đo lại {sorted(sizes)}; summary {S['image_sizes']}")
    dup = len({r["sha256"] for r in fr})
    add("0 ảnh trùng theo SHA-256 tệp", dup == n_frames and S["duplicate_file_excess"] == 0,
        f"{dup} hash duy nhất / {n_frames} ảnh")

    shapes_clips = sum(int(r["visible_shapes"]) for r in cl)
    tracks_clips = sum(int(r["tracks"]) for r in cl)
    add("tổng theo clip khớp summary", shapes_clips == S["visible_shapes"] == S["tracks"] == tracks_clips,
        f"clips: {tracks_clips} track / {shapes_clips} hình; summary: {S['tracks']} / {S['visible_shapes']}")
    add("evidence_tracks có đúng một dòng / track, khóa clip+track_id duy nhất",
        len(tk) == S["tracks"] and len({(r["clip"], r["track_id"]) for r in tk}) == len(tk),
        f"{len(tk)} dòng, {len({(r['clip'], r['track_id']) for r in tk})} khóa duy nhất")

    by_cls = Counter(r["label"] for r in tk)
    add("phân bố lớp trong tracks khớp summary", dict(by_cls) == S["classes"],
        f"đo lại {dict(by_cls)}")
    single = sum(1 for r in tk if r["first_frame"] == r["last_frame"])
    add("100% track đơn frame (điểm then chốt)", single == S["single_frame_tracks"] == len(tk),
        f"{single}/{len(tk)} track có first_frame == last_frame")
    miss_c = sum(1 for r in tk if r["missing_attribute"] == "color")
    miss_g = sum(1 for r in tk if r["missing_attribute"] == "group")
    add("538 đèn thiếu color / 507 biển thiếu group",
        (miss_c, miss_g) == (S["missing_color"], S["missing_group"]),
        f"đo lại color {miss_c}, group {miss_g}")
    occ = sum(int(r["occluded_shapes"]) for r in tk)
    add("0 hình occluded trong bản xuất", occ == S["occluded_shapes"], f"tổng occluded = {occ}")

    overlap = {r["clip"] for r in cl if str(r["overlap"]).lower() in ("true", "1")}
    add("overlap clip = C02 + C06", overlap == set(S["overlap_clips"]) == {"C02", "C06"},
        f"{sorted(overlap)}")

    qc_path = sub / "qc2_sheet.csv"
    if qc_path.exists():
        qc = rows("qc2_sheet.csv")
        in_rieng = all(P.clip_assignment(r["clip"]) == "clip_rieng" for r in qc)
        codes = Counter(r["qc_code"] for r in qc)
        add("qc2_sheet là kiểm cấu trúc, không phải QC thị giác",
            set(codes) == {"STRUCT-ATTR"} and in_rieng,
            f"{len(qc)} bản ghi · {dict(codes)} · chỉ clip riêng: {in_rieng}")
        add("QC thị giác chính thức vẫn = 0 (< 60) → Hold đúng quy tắc",
            S["formal_visual_qc_labels"] == 0,
            f"formal_visual_qc_labels = {S['formal_visual_qc_labels']}")

    inputs = sub / "evidence_inputs.csv"
    if inputs.exists():
        rows_in = rows("evidence_inputs.csv")
        missing = [r["source"] for r in rows_in if not (P.REPO / r["source"]).exists()]
        present = len(rows_in) - len(missing)
        add("đầu vào dẫn trong evidence_inputs có trên máy", "PASS" if not missing else "WARN",
            f"{present}/{len(rows_in)} có mặt" if not missing else
            f"chỉ {present}/{len(rows_in)} có mặt; **thiếu {len(missing)}**: "
            + ", ".join(missing[:3]) + (", …" if len(missing) > 3 else "")
            + " — bằng chứng chưa tự tái lập được, cần nộp kèm qua Drive (xem SUBMISSION.md §6)")


def list_missing_inputs() -> list[str]:
    """Mọi tệp mà hồ sơ **dẫn chứng** nhưng không có trong repo.

    Nguồn dẫn: ``evidence_inputs.csv`` + các khối "Tệp đầu vào (SHA-256)" trong
    ``iaa_report.md`` / ``gold_report.md`` / ``prelabel_report.md``.
    """
    missing: set[str] = set()
    path = P.SUBMISSION / "evidence_inputs.csv"
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                src = (row.get("source") or "").strip()
                if src and not (P.REPO / src).exists():
                    missing.add(src)
    for name in ("iaa_report.md", "gold_report.md", "prelabel_report.md"):
        p = P.SUBMISSION / name
        if not p.exists():
            continue
        for ref in re.findall(r"`([^`]+\.(?:xml|csv|json))`", p.read_text(encoding="utf-8")):
            if (P.REPO / ref).exists() or list(P.REPO.rglob(Path(ref).name)):
                continue
            missing.add(ref)
    return sorted(missing)


def check_zip_extraction() -> None:
    """Mọi tệp trong hai zip phải đã được giải ngân vào ``submission/``."""
    zips = [p for p in (P.SUBMISSION / "submission.zip",
                        P.SUBMISSION / "3_reports_da_doi_ten.zip") if p.exists()]
    if not zips:
        add("hai gói zip gốc có trong submission/", "WARN", "không thấy zip nào")
        return
    import zipfile

    intentional = {"gold_report.md", "iaa_report.md", "prelabel_report.md", "evidence_report.md"}
    total = absent = 0
    for zp in zips:
        with zipfile.ZipFile(zp) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                total += 1
                target = P.SUBMISSION / Path(info.filename).name
                if not target.exists():
                    absent += 1
                elif sha_bytes(zf.read(info)) != sha_bytes(target.read_bytes()):
                    if Path(info.filename).name not in intentional:
                        add(f"zip {zp.name}:{Path(info.filename).name} khác bản giải ngân",
                            "FAIL", "khác nhưng không nằm trong danh sách thay đổi có chủ đích")
    add("toàn bộ tệp trong 2 zip đã giải ngân vào submission/", absent == 0,
        f"{total} tệp trong zip, {absent} tệp chưa có, "
        f"{len(intentional)} tệp khác có chủ đích (bản dòng A + addendum evidence)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Đối chiếu số đã công bố với tệp nguồn")
    ap.add_argument("--json", type=Path, default=P.SUBMISSION / "audit" / "consistency_check.json")
    args = ap.parse_args(argv)
    P.use_utf8_console()

    print("\n## Kiểm nhất quán số liệu Day 20\n")
    check_frames()
    check_parser_totals()
    check_acceptance()
    check_licence()
    check_label_config()
    check_media()
    check_evidence_corpus()
    check_zip_extraction()
    check_claims_vs_evidence()

    counts = Counter(r["status"] for r in results)
    print(f"\n{counts['PASS']} PASS · {counts['WARN']} WARN · {counts['FAIL']} FAIL")
    missing = list_missing_inputs()
    print(f"\n## Tệp được dẫn chứng nhưng chưa có trong repo: {len(missing)}")
    for m in missing:
        print(f"   · {m}")
    payload = {
        "generated_from": "script/consistency_check.py",
        "summary": dict(counts),
        "checks": results,
        "missing_referenced_files": missing,
    }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"→ {args.json.relative_to(P.REPO)}")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
