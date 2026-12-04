# `submission/cvat_export/` · Tệp XML CVAT for video 1.1

Thư mục này **đang trống** vì các XML thật chưa được đưa vào repo — đó chính là 6 tệp còn
thiếu mà [`report.md`](../../report.md) mục 4 và [`SUBMISSION.md`](../SUBMISSION.md) đã nêu.

## Cần có gì

| Tệp | Ai tạo | Vòng | Số lượng |
|---|---|---|---:|
| `day20_c02_ann1.xml` · `day20_c02_ann2.xml` | hai annotator, gán **độc lập** | v0 | 2 |
| `day20_c06_ann1.xml` · `day20_c06_ann2.xml` | hai annotator, gán **độc lập** | v0 | 2 |
| `day20_c02_gold.xml` · `day20_c06_gold.xml` | Reviewer adjudicate | v1 | 2 |
| `day20_c02_ann1/v1.xml` … `day20_c06_ann2_v1.xml` | sau Round 2 | v1 | 4 |

Nhóm đã kiểm 27 XML ở máy nội bộ — danh sách, SHA-256, số track và số keyframe của từng tệp
nằm trong [`../audit/cvat_parser.json`](../audit/cvat_parser.json). Nếu chỉ cần bằng chứng
số lượng thì tệp audit đó đủ; đưa XML vào đây là để **tái lập được phép đo**.

## Định dạng bắt buộc

**CVAT for video 1.1** (CVAT → *Actions → Export annotations → CVAT for video 1.1*).
Bản *CVAT for images 1.1* vẫn đọc được nhưng mất `<track>`, khiến ID switch và flicker
(QCV-21, QCV-22, QCV-24) không đo được nữa.

Kiểm trước khi commit:

```powershell
python script/validate_cvat.py submission/cvat_export
```

Script so kiểu hình với kiểu lớp, từ vựng thuộc tính với
[`../cvat_labels.json`](../cvat_labels.json), điểm ảnh trong khung, box không ngược góc,
và sự hiện diện của keyframe.

## Chạy khi đã có tệp

```powershell
# đồng thuận giữa hai người trên cùng overlap clip
python script/iaa_video.py submission/cvat_export/day20_c02_ann1.xml `
    submission/cvat_export/day20_c02_ann2.xml --sample 10 --with-flicker `
    --json submission/audit/iaa_c02_v0.json

# team-gold dự thảo + danh sách ca reviewer phải chốt
python script/make_team_gold.py --clip C02 `
    submission/cvat_export/day20_c02_ann1.xml submission/cvat_export/day20_c02_ann2.xml

# sàng lọc QCV-21…24 và quyết định lô
python script/check_tracks.py submission/cvat_export/day20_c02_gold.xml
python script/gold_compare.py submission/cvat_export/day20_c02_gold.xml `
    submission/cvat_export/day20_c02_ann1.xml --qc submission/qc2_sheet.csv
```
