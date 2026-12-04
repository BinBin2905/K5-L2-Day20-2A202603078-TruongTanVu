# K5-L2-Day20-2A202603078-TruongTanVu

Lab Ngày 20 — **Xưởng nhãn video Road/SVM** (AI20K K5, L2–L3).
Đề bài: [`Lab_Day_20.html`](Lab_Day_20.html) · Quy tắc gán nhãn: [`guideline-day 20.md`](guideline-day%2020.md)

## Hồ sơ Day 20

- **[Report tổng hợp và số IoU/F1](report.md)** — đọc file này trước
- [Checklist gói nộp](submission/SUBMISSION.md) · [TEAM & phân vai](TEAM.md) · [Nhật ký buổi](submission/session.md)
- [Guideline v0](submission/guideline_v0.pdf) · [Guideline v1 (dự thảo)](submission/guideline_v1.md) · [Changelog v0→v1](submission/changelog.md)
- [Báo cáo và bảng rà pre-label](submission/prelabel_report.md) · [Bảng chi tiết 404 track](submission/prelabel_acceptance.csv) · [Tóm tắt theo clip/lớp](submission/prelabel_acceptance_summary.md)
- [Báo cáo đồng thuận IAA](submission/iaa_report.md) · [Báo cáo gold](submission/gold_report.md)
- [Ca khó](submission/edge_cases.csv) · [Form đề xuất](submission/change_requests.csv)
- [Phiếu QC 2](submission/qc2_sheet.csv) · [Mã lỗi QC](submission/qc2_codes.md) · [Memo quyết định](submission/decision.md)
- [Khuôn present 5 slide](submission/present.md) · [Metadata clip](submission/clip_metadata.csv)
- Bằng chứng kiểm: [`submission/audit/`](submission/audit) — giấy phép, 5 fps, parser CVAT, [kiểm nhất quán số liệu](submission/audit/consistency_check.json)

Trạng thái **HOLD**. Còn chờ bản gán độc lập của người thứ hai (6 XML), team-gold cho hai overlap clip, mã form và phản hồi duyệt của coach.

## Môi trường

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Cần Python 3.10+ (`numpy`, `opencv-python`).

## Repo này có gì

```
report.md          báo cáo tổng hợp + số IoU/F1  ← điểm vào chính
submission/        gói nộp theo đề HTML (guideline, báo cáo, CSV, memo, audit)
script/            extract_keyframes.py + bộ công cụ đo (xem script/readme.md)
deliverables/      phụ lục tooling: pre-label heuristic + ảnh bằng chứng + metrics
sources.csv        nhật ký nguồn: cảnh, URL, mốc cắt, giấy phép CC BY, phân công overlap/riêng
guideline-day 20.md quy tắc Road v2.0
Lab_Day_20.html    đề bài của buổi
clips/  frames/    10 clip (4 s @ 5 fps) và 200 ảnh 1280×720 — **không commit** (xem .gitignore)
```

`clips/` và `frames/` được giữ ở `.gitignore` vì là dữ liệu CC BY dung lượng lớn;
muốn tái tạo: chạy `script/extract_keyframes.py` trên bộ clip nguồn (xem [`script/readme.md`](script/readme.md)).

## Bộ công cụ `script/`

Toàn bộ chỉ số trong `report.md` và `submission/` tính được bằng tay bằng CVAT;
`script/` là phần tự động để không phải cộng tay và để chạy lại khi có XML mới.

```powershell
python script/prelabel.py --debug                 # pipeline DỰ PHÒNG (heuristic OpenCV) → deliverables/prelabels
python script/validate_cvat.py submission         # kiểm cấu trúc tệp CVAT theo cvat_labels.json
python script/prelabel_acceptance.py ...          # accept / edit / delete / missed theo track
python script/iaa_video.py A.xml B.xml            # F1, lệch polyline, kappa, ID switch, flicker
python script/make_team_gold.py --clip C02 A.xml B.xml
python script/check_tracks.py <file>.xml          # sàng lọc QCV-21…24
python script/gold_compare.py gold.xml ann.xml --qc submission/qc2_sheet.csv
python script/pipeline_check.py                   # tự kiểm toàn bộ luồng
python script/consistency_check.py                # đối chiếu số đã công bố với tệp nguồn
```

Cấu hình lớp nhãn **lấy từ** [`submission/cvat_labels.json`](submission/cvat_labels.json) —
đây là cấu hình CVAT project thật của lớp (`area_type`, `position` L1/R1/L2/R2,
`group` prohibitory/mandatory/warning/information/supplementary). Script không tự bịa tên thuộc tính.
