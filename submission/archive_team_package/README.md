# `archive_team_package/` · Bản bị thay khi nạp hai gói zip

Chứa **bản cũ** của các hồ sơ mà [`submission.zip`](../submission.zip) và
[`3_reports_da_doi_ten.zip`](../3_reports_da_doi_ten.zip) đã thay bằng bản mới
(05/12). Giữ lại để đối chiếu, **không phải** phần của gói nộp.

| Tệp cũ ở đây | Bản đang dùng | Vì sao thay |
|---|---|---|
| [`iaa_report.md`](iaa_report.md) | [`../iaa_report.md`](../iaa_report.md) | bản mới có **IAA v0 và v1 thật** trên clip_086 (50 frame, 3 annotator, Krippendorff α, flicker, SHA-256 đầu vào); bản cũ chỉ là phép thử pre-label ↔ bản rà và bảng trống |
| [`gold_report.md`](gold_report.md) | [`../gold_report.md`](../gold_report.md) | bản mới có **team-gold `209_clip_086_team-gold.xml`**, F1 so gold 1,00 cho cả ba người, QC 66 nhãn → Hold; bản cũ nói "chưa có gold" |
| [`prelabel_report.md`](prelabel_report.md) | [`../prelabel_report.md`](../prelabel_report.md) | bản mới dùng **YOLOE-26s-seg** trên clip_084 với accept/edit/delete/missed thật; bản cũ dựa trên SAM2.1-B + Grounding DINO (dòng C) |
| [`changelog.md`](changelog.md) | [`../changelog.md`](../changelog.md) | bản mới ghi đúng trạng thái: **0 CR được duyệt, v1 chưa ban hành** |
| [`guideline_v1.md`](guideline_v1.md) | [`../guideline_v1.md`](../guideline_v1.md) | như trên — bản cũ là dự thảo 9 quy tắc chưa được duyệt |
| [`decision.md`](decision.md) | [`../decision.md`](../decision.md) | bản mới là memo 5 dòng theo template |
| [`edge_cases.csv`](edge_cases.csv) | [`../edge_cases.csv`](../edge_cases.csv) | bản mới theo template 9 cột, 5 ca EC-01…05 kèm toạ độ box/đỉnh hình |
| [`clip_metadata.csv`](clip_metadata.csv) | [`../clip_metadata.csv`](../clip_metadata.csv) | bản mới theo template 10 cột, có `difficulty_notes` dẫn từ evidence |
| [`qc2_sheet.csv`](qc2_sheet.csv) | [`../qc2_sheet.csv`](../qc2_sheet.csv) | bản mới là 60 bản ghi STRUCT-ATTR per-track (có `rule_id`, `ambiguous_pending`), thay vì 5 dòng tổng hợp |

## Lưu ý khi đọc

Hai dòng dữ liệu **không cùng corpus**: bản cũ đo trên `cvat_export/day20_cXX_ann1.xml`
(65 track / 1.067 hình), bản mới đo trên pool coach `clip_0xx` (50 frame) và
`clips/Cxx/annotations.xml` (3.038 track). Xem [`../SUBMISSION.md`](../SUBMISSION.md) mục 0.
