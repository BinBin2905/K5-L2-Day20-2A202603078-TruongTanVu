# SUBMISSION.md · Checklist gói nộp Day 20

**Nhóm:** 033+066 · **Cập nhật:** 05/12/2026 · **Trạng thái tổng:** **HOLD — chưa nộp được**
**Kiểm tự động:** `python script/consistency_check.py` → **22 PASS · 4 WARN · 0 FAIL**
([`audit/consistency_check.json`](audit/consistency_check.json))

## 1. Theo đề HTML (mục 7 — "Gói nộp của nhóm")

| # | Mục đề yêu cầu | Tệp trong gói | Trạng thái | Còn thiếu |
|---|---|---|---|---|
| 1 | `guideline_v0.pdf` + `guideline_v1.pdf` kèm `changelog.md` | [`guideline_v0.pdf`](guideline_v0.pdf) · [`guideline_v1.pdf`](guideline_v1.pdf) ([nguồn md](guideline_v1.md)) · [`changelog.md`](changelog.md) | 🟡 | đủ 3 tệp; 9/9 form chưa có mã → v1 vẫn là **dự thảo**, hết HOLD mới chốt nội dung |
| 2 | `cvat_export/` CVAT video 1.1 từng clip (overlap: mỗi annotator một file; team-gold một file) | [`cvat_export/`](cvat_export) | 🔴 | **6 XML**: ann2 của C02/C06 ở v0 và v1, + 2 team-gold |
| 3 | `iaa_report.md` đồng thuận v0 và v1 | [`iaa_report.md`](iaa_report.md) | 🟡 | mới có pre-label ↔ bản rà (0,219 → 0,269); chưa có IAA hai người |
| 4 | `prelabel_report.md` model + accept/edit/delete/missed + 3 chỗ bỏ sót | [`prelabel_report.md`](prelabel_report.md) · [`prelabel_acceptance.csv`](prelabel_acceptance.csv) · [`prelabel_acceptance_summary.md`](prelabel_acceptance_summary.md) | 🟢 | đủ 404 track; 3 chỗ bỏ sót EC09–EC11 |
| 5 | `edge_cases.csv` ≥ 5 ca + ID các form đã gửi ≥ 3 | [`edge_cases.csv`](edge_cases.csv) (12) · [`change_requests.csv`](change_requests.csv) (9) | 🟡 | **mã form thật** và ≥ 1 lượt coach duyệt |
| 6 | `qc2_sheet.csv` + `decision.md` | [`qc2_sheet.csv`](qc2_sheet.csv) · [`qc2_codes.md`](qc2_codes.md) · [`decision.md`](decision.md) | 🟡 | sheet đang là **bản ghi tổng hợp 5 dòng** (123 nhãn), chưa phải per-shape; 6 dòng `cho_reviewer` |
| 7 | `present.pdf` khuôn 5 slide | [`present.pdf`](present.pdf) ([nguồn md](present.md)) | 🟡 | đủ 5 slide; các ô ⏳ (IAA hai người, mã form, điểm gold) phải thay số thật trước khi trình bày |

## 2. Theo tên tệp của repo mẫu nhóm 57 (đối chiếu thêm)

| Tên mẫu | Trong gói này | Ghi chú |
|---|---|---|
| `SUBMISSION.md` | ✅ tệp này | — |
| `TEAM.md` | ✅ [`../TEAM.md`](../TEAM.md) (ở gốc repo) | đủ 5 thành viên, MSSV, clip riêng, kiểm chéo, phụ trách hồ sơ |
| `session.md` | ✅ [`session.md`](session.md) | có exit ticket + retro |
| `clip_metadata.csv` | ✅ [`clip_metadata.csv`](clip_metadata.csv) | ghép `sources.csv` × audit, có SHA-256 video |
| `guideline_v0.pdf` / `guideline_v1.pdf` | ✅ cả hai PDF ([nguồn v1](guideline_v1.md)) | xuất bằng `python script/make_pdf.py submission/guideline_v1.md` |
| `iaa_v0.md` / `iaa_v1.md` | 🟡 gộp trong [`iaa_report.md`](iaa_report.md) | tách tệp nếu coach yêu cầu |
| `gold_report.md` | ✅ [`gold_report.md`](gold_report.md) | gold chưa tồn tại, giải thích + lệnh dựng sẵn |
| `prelabel_report.md` | ✅ | — |
| `decision.md` | ✅ | HOLD, đủ 5 dòng |

## 3. Dữ liệu và bằng chứng

| Hạng mục | Trạng thái | Kiểm được bằng |
|---|---|---|
| 10 clip 4 s @ 5 fps, 200 frame 1280×720 | 🟢 | `audit/frame_alignment.json` — 200/200 mốc 0,2 s đúng, bước giải mã 6/30 fps, **SHA-256 khớp ảnh trên đĩa** |
| 10 nguồn CC BY đã xác minh | 🟢 | `audit/source_licence.csv` — 10/10 `verified_cc_by`, URL khớp `sources.csv` |
| Parser CVAT 2.81.0 | 🟢 | `audit/cvat_parser.json` — 27 tệp, sha256 nguồn format + bindings |
| `clips/` và `frames/` | 🟡 | **không commit** (`.gitignore`) → người clone không có; cần nộp qua Drive lớp |
| Watermark/GPS in đè khi đính ảnh | 🟡 | `render_overlays.py --privacy` đã che mặt/biển số; **chưa chạy trên ảnh của gói này** |

## 4. Ba sửa đổi nội bộ đã ghi trong kỳ này

1. `report.md` §1 ghi "1633 hình" cho pre-label — thực tế **1627 hình hợp lệ** (đã loại 6 hình lỗi
   hình học). Câu gốc gộp hai số khác nhau; đã đính chính trong `report.md` và
   `consistency_check.py`.
2. Bảng accept/edit/delete công bố chỉ dùng **10 track đầu C01** (0/3/7). Tính lại trên **toàn bộ
   404 track**: **0 accept · 44 edit · 360 delete (89,1%)** → kết luận về giá trị pre-label đổi hẳn.
   Xem [`prelabel_acceptance_summary.md`](prelabel_acceptance_summary.md) §3.
3. Bộ công cụ trong `script/` trước đây tự khai tên thuộc tính (`type`, `side`, `truncated`,
   `prohibition`, `guidance`) **không khớp** CVAT project. Nay `cvat_xml.default_labels()` nạp trực tiếp
   [`cvat_labels.json`](cvat_labels.json) và `validate_cvat.py` chặn mọi tệp có thuộc tính lạ.

5. **Ba tệp PDF bắt buộc đã có.** `guideline_v0.pdf` (đã có từ trước), `guideline_v1.pdf` và
   `present.pdf` mới xuất bằng `python script/make_pdf.py submission/guideline_v1.md submission/present.md`
   (Markdown → HTML → Chrome headless, không cần pandoc/Word).
   **Phạm vi commit:** repo chỉ chứa `submission/`, `script/`, `report.md`, `sources.csv`,
   `guideline-day 20.md`, `README.md`. Không commit: `clips/`, `frames/` (dữ liệu CC BY,
   đã `.gitignore`), `deliverables/` (phụ lục chạy thử tooling, **không phải** sản phẩm nộp),
   và `Lab_Day_20.html` (đề bài, là tài liệu dành cho lab coach).

## 5. Nút chặn cuối cùng

```
[ ] 9 form có mã + ≥ 1 Approve của coach          → mở 15 điểm "Edge case và form"
[ ] ann2 gán độc lập C02/C06 (v0 + v1)            → mở 13 điểm "Đo đồng thuận"
[ ] 2 team-gold sau adjudicate                    → mở 25 điểm "Kết quả nhãn"
[ ] qc2 per-shape, người kiểm ≠ người gán          → mở 15 điểm "QA và quyết định"
[ ] present.pdf + xác nhận nộp Drive + exit ticket → mở 10 + 10 điểm còn lại
```

**Tổng currently blocked: 68/100 điểm.** Ba mục đầu thuộc về việc của người thật trong buổi;
toàn bộ script dựng/report đã chuẩn bị sẵn, chạy là ra số.
