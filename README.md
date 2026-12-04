# K5-L2-Day20-2A202603078-TruongTanVu

Lab Ngày 20 — **Xưởng nhãn video Road/SVM** (AI20K K5, L2–L3).
Đề bài: [`Lab_Day_20.html`](Lab_Day_20.html) · Quy tắc gán nhãn: [`guideline-day 20.md`](guideline-day%2020.md)

## Hồ sơ Day 20

- **[Report tổng hợp và số IoU/F1](report.md)** — đọc file này trước (mục 0.5 giải thích ba dòng dữ liệu)
- **[Checklist gói nộp](submission/SUBMISSION.md)** · [TEAM & phân vai](TEAM.md) · [Nhật ký buổi](submission/session.md) · [Exit ticket & retro](submission/exit_ticket_retro.md)
- [Guideline v0](submission/guideline_v0.pdf) ([md](submission/guideline_v0.md)) · [Guideline v1 — chưa ban hành](submission/guideline_v1.pdf) ([md](submission/guideline_v1.md)) · [Changelog](submission/changelog.md)
- [Báo cáo pre-label](submission/prelabel_report.md) · [Tóm tắt 404 track](submission/prelabel_acceptance_summary.md) · [Bảng chi tiết](submission/prelabel_acceptance.csv)
- [Đồng thuận IAA v0/v1](submission/iaa_report.md) · [Team-gold & quyết định](submission/gold_report.md)
- [Ca khó](submission/edge_cases.csv) · [Form đề xuất](submission/cr_form.csv) (cá nhân) · [Form nhóm](submission/change_requests.csv)
- [Phiếu QC 2](submission/qc2_sheet.csv) · [Mã lỗi QC](submission/qc2_codes.md) · [Memo quyết định](submission/decision.md)
- [Khuôn present 5 slide](submission/present.pdf) ([md](submission/present.md)) · [Metadata clip](submission/clip_metadata.csv)
- **Bằng chứng đo:** [evidence_report.md](submission/evidence_report.md) + `evidence_frames/clips/tracks/inputs.csv` + `evidence_summary.json` · [kiểm nhất quán](submission/audit/consistency_check.json)
- **Hai gói zip gốc:** [submission.zip](submission/submission.zip) · [3_reports_da_doi_ten.zip](submission/3_reports_da_doi_ten.zip)

Trạng thái **HOLD**. Nút chặn lớn nhất: **24 tệp được dẫn chứng nhưng chưa có trong repo**
(`clips/Cxx/annotations.xml`, `clip086_*.xml`, `209_clip_086_team-gold.xml`, `run.json`, …)
cộng với mã form + phê duyệt của coach.

## Môi trường

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Cần Python 3.10+ (`numpy`, `opencv-python`).

## Repo này có gì

```
report.md          báo cáo tổng hợp + số IoU/F1  ← điểm vào chính (mục 0.5: ba dòng dữ liệu)
submission/        gói nộp theo đề HTML: guideline v0/v1, IAA, gold, edge case, form, QC,
                   memo, present.pdf, evidence_* và HAI GÓI ZIP gốc
script/            extract_keyframes.py + extract pre-label + bộ công cụ đo (script/readme.md)
deliverables/      phụ lục tooling: pre-label heuristic + ảnh bằng chứng + metrics (không nộp)
TEAM.md            5 thành viên, MSSV, phân công clip, kiểm chéo, phụ trách hồ sơ
sources.csv        nhật ký nguồn: cảnh, URL, mốc cắt, giấy phép CC BY, phân công overlap/riêng
guideline-day 20.md quy tắc Road v2.0
clips/  frames/    10 clip (4 s @ 5 fps) và 200 ảnh 1280×720 — **không commit** (xem .gitignore)
```

`clips/`, `frames/` (dữ liệu CC BY nặng), `deliverables/` (chạy thử tooling) và
`Lab_Day_20.html` (đề bài, tài liệu cho lab coach) đều nằm trong `.gitignore` — **không push**.

## Chạy nhanh

```powershell
python script/consistency_check.py                   # 35 PASS · 5 WARN · 0 FAIL + danh sách 24 tệp thiếu
python script/audit_numbers.py                       # 37 OK · 0 FAIL — audit số độc lập
python script/report_evidence.py                     # đo lại evidence và đối chiếu (không ghi đè)
python script/build_submission_csvs.py               # dựng 4 CSV nhóm từ nguồn trong repo
python script/make_pdf.py submission/guideline_v1.md submission/present.md
python script/prelabel.py --debug                    # pipeline DỰ PHÒNG → deliverables/prelabels
python script/pipeline_check.py                      # tự kiểm luồng, 22 hạng mục
python script/validate_cvat.py deliverables/prelabels # kiểm tệp theo cvat_labels.json
python script/iaa_video.py A.xml B.xml --sample 0    # F1, lệch px, kappa, ID switch, flicker
python script/make_team_gold.py --clip C02 A.xml B.xml
python script/gold_compare.py gold.xml ann1.xml ann2.xml --qc submission/qc2_sheet.csv
```

Cấu hình lớp nhãn **lấy từ** [`submission/cvat_labels.json`](submission/cvat_labels.json) —
CVAT project thật của lớp (`area_type`, `position` L1/R1/L2/R2,
`group` prohibitory/mandatory/warning/information/supplementary). Script không tự bịa tên thuộc tính.
