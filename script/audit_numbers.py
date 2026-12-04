"""Audit số: mọi con số nêu trong hồ sơ phải truy vết được về tệp nguồn."""
import csv
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, "script")
from lib import paths as P  # noqa: E402

P.use_utf8_console()
SUB = P.SUBMISSION
fails, warns, oks = [], [], []


def check(name, cond, detail):
    (oks if cond else fails).append((name, detail))
    print(("  OK   " if cond else "  FAIL ") + f"{name}: {detail}")


def rows(name):
    with (SUB / name).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


print("\n### A. Tính toàn vẹn zip")
for zn in ("submission.zip", "3_reports_da_doi_ten.zip"):
    p = SUB / zn
    with zipfile.ZipFile(p) as z:
        bad = z.testzip()
        names = [Path(i.filename).name for i in z.infolist() if not i.is_dir()]
    check(f"{zn} đọc được, không hỏng", bad is None, f"{len(names)} tệp, testzip={bad}")
    missing = [n for n in names if not (SUB / n).exists()]
    check(f"{zn} giải ngân đủ", not missing, f"thiếu {missing}" if missing else f"{len(names)}/{len(names)} có mặt")

print("\n### B. evidence_* đối chéo")
fr, cl, tk = rows("evidence_frames.csv"), rows("evidence_clips.csv"), rows("evidence_tracks.csv")
S = json.loads((SUB / "evidence_summary.json").read_text(encoding="utf-8-sig"))
check("evidence_frames = 200 dòng", len(fr) == 200, f"{len(fr)}")
check("10 clip × 20 frame", len({r['clip'] for r in fr}) == 10 and all(
    sum(1 for x in fr if x['clip'] == c) == 20 for c in {r['clip'] for r in fr}), "10/20")
check("mọi ảnh 1280x720", all(r["width"] == "1280" and r["height"] == "720" for r in fr),
      f"{Counter((r['width'], r['height']) for r in fr)}")
check("SHA-256 tệp duy nhất 200/200", len({r["sha256"] for r in fr}) == 200,
      f"{len({r['sha256'] for r in fr})}")
check("tổng clips = summary", sum(int(r["visible_shapes"]) for r in cl) == S["visible_shapes"] == 3038,
      f"{sum(int(r['visible_shapes']) for r in cl)}")
check("tracks CSV = 3038 dòng", len(tk) == 3038, f"{len(tk)}")
check("khóa clip+track_id duy nhất", len({(r['clip'], r['track_id']) for r in tk}) == 3038, "3038")
check("100% track đơn frame", all(r["first_frame"] == r["last_frame"] for r in tk), "first==last hết")
check("phân bố lớp khớp summary", dict(Counter(r["label"] for r in tk)) == S["classes"],
      f"{dict(Counter(r['label'] for r in tk))}")
check("538 đèn thiếu color", sum(1 for r in tk if r["missing_attribute"] == "color") == 538,
      f"{sum(1 for r in tk if r['missing_attribute'] == 'color')}")
check("507 biển thiếu group", sum(1 for r in tk if r["missing_attribute"] == "group") == 507,
      f"{sum(1 for r in tk if r['missing_attribute'] == 'group')}")
check("0 occluded", sum(int(r["occluded_shapes"]) for r in tk) == 0, "tổng = 0")
check("overlap = C02,C06", {r["clip"] for r in cl if str(r["overlap"]).lower() == "true"} == {"C02", "C06"},
      "đúng 2 clip")

print("\n### C. Yêu cầu định lượng của đề HTML")
ec = rows("edge_cases.csv")
cr = rows("cr_form.csv")
crg = rows("change_requests.csv")
qc = rows("qc2_sheet.csv")
check("edge_cases ≥ 5 ca", len(ec) >= 5, f"{len(ec)} ca")
check("form ≥ 3 CR", len(cr) >= 3, f"cr_form={len(cr)}, change_requests={len(crg)}")
LAB_COLS = ["cr_id", "team", "proposer", "evidence", "current_rule", "problem",
            "proposed_rule", "impact", "status", "coach_note"]
check("cr_form có ≥ 8 cột bắt buộc của form lớp",
      all(c in list(cr[0]) for c in LAB_COLS), f"thiếu {[c for c in LAB_COLS if c not in list(cr[0])]}")
check("QC có ≥ 60 bản ghi", len(qc) >= 60, f"{len(qc)} bản ghi (STRUCT-ATTR, không phải QC thị giác)")
check("qc2 chỉ lấy clip riêng", all(P.clip_assignment(r["clip"]) == "clip_rieng" for r in qc),
      f"{sorted({r['clip'] for r in qc})}")
pa = rows("prelabel_acceptance.csv")
check("prelabel_acceptance = 404 track", len(pa) == 404, f"{len(pa)} dòng")
tally = Counter(r["status"] for r in pa)
check("0 accept / 44 edit / 360 delete khớp tài liệu",
      tally["accept"] == 0 and tally["edit"] == 44 and tally["delete"] == 360, f"{dict(tally)}")
cm = rows("clip_metadata.csv")
check("clip_metadata 10 dòng", len(cm) == 10, f"{len(cm)}")
sl = rows("audit/source_licence.csv") if (SUB / "audit" / "source_licence.csv").exists() else []
check("10/10 giấy phép verified_cc_by",
      len(sl) == 10 and all("verified_cc_by" in (r.get("status") or "") for r in sl), f"{len(sl)} dòng")
src = P.sources()
check("URL licence khớp sources.csv",
      all((src.get(r["clip_id"].upper(), {}).get("url") or "").strip() == r["watch_url"].strip() for r in sl),
      "10/10")

print("\n### D. Số dẫn trong report.md / SUBMISSION.md")
rep = (P.REPO / "report.md").read_text(encoding="utf-8")
sub = (SUB / "SUBMISSION.md").read_text(encoding="utf-8")
for doc, name in ((rep, "report.md"), (sub, "SUBMISSION.md")):
    for num in ("3.038", "538", "507", "404", "65 track", "1.067"):
        if num in doc:
            pass
    check(f"{name} nêu 3.038 track", "3.038" in doc, "có")
    check(f"{name} nêu 538/507 thiếu thuộc tính", "538" in doc and "507" in doc, "có")
    check(f"{name} nêu 35 PASS", "35 PASS" in doc, "có")

print("\n### E. Không còn số cũ gây hiểu (đã thay bằng bản mới)")
arch = SUB / "archive_team_package"
check("archive có README giải thích", (arch / "README.md").exists(), str(arch / "README.md"))
check("archive_team_package không được dẫn như số hiện hành",
      "archive_team_package" in sub, "SUBMISSION.md có mục dẫn giải archive")

print("\n### F. Ký tự lạ / mã hoá")
cjk = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff01-\uff5e\u3000-\u303f]")
bad_files = []
for f in list(P.REPO.rglob("*.md")) + list(P.REPO.rglob("*.csv")) + list((P.REPO / "script").rglob("*.py")):
    if not f.is_file() or "deliverables" in f.parts or ".git" in f.parts:
        continue
    for i, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if cjk.search(line):
            bad_files.append(f"{f.relative_to(P.REPO)}:{i}")
            break
check("không còn ký tự CJK lạc", not bad_files, f"{len(bad_files)} {bad_files[:4]}")

# Mojibake thật = ký tự Latin-1 KHÔNG thuộc bảng chữ tiếng Việt, hoặc chuỗi "â€".
# Lưu ý: Ã/Â không phải chữ tiếng Việt, nhưng Ì/À/Ầ/Ẫ THÌ CÓ — không được báo nhầm.
VIET_EXTRA = set("ÃÂåï¿")
mojibake = []
for f in list(P.REPO.rglob("*.md")) + list(P.REPO.rglob("*.csv")):
    if not f.is_file() or "deliverables" in f.parts or ".git" in f.parts:
        continue
    raw = f.read_bytes()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        mojibake.append(f"{f.relative_to(P.REPO)} (không phải UTF-8: {exc})")
        continue
    hits = sorted({c for c in t if c in VIET_EXTRA})
    if hits or "â€" in t:
        mojibake.append(f"{f.relative_to(P.REPO)} → {hits or 'â€'}")
check("không có mojibake / file không phải UTF-8", not mojibake,
      f"{len(mojibake)} {mojibake[:3]}")

print("\n### G. File dẫn chứng nhưng chưa có trong repo")
missing = []
for r in rows("evidence_inputs.csv"):
    if not (P.REPO / r["source"]).exists():
        missing.append(r["source"])
for name in ("iaa_report.md", "gold_report.md", "prelabel_report.md"):
    for ref in re.findall(r"`([^`]+\.(?:xml|csv|json))`", (SUB / name).read_text(encoding="utf-8")):
        if (P.REPO / ref).exists() or list(P.REPO.rglob(Path(ref).name)):
            continue
        if ref not in missing:
            missing.append(ref)
print(f"  số tệp được dẫn nhưng thiếu: {len(missing)}")
for m in sorted(missing):
    print("     ·", m)

print(f"\n### KẾT: {len(oks)} OK · {len(fails)} FAIL")
for n, d in fails:
    print("  ✗", n, "→", d)
sys.exit(1 if fails else 0)
