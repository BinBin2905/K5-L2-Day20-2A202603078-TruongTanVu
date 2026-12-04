# 1. Từ file zip (như cũ)

python extract_keyframes.py videos.zip -o output

# 2. Từ folder có sẵn (KHÔNG giải nén gì, đọc trực tiếp)

python extract_keyframes.py /data/my_clips/ -o output

# 3. Từ folder, tái lập kết quả

python extract_keyframes.py ./clips -o output --seed 42

# 4. Muốn giữ thư mục giải nén lại để kiểm tra

python extract_keyframes.py videos.zip -o output --keep-extracted

---

# 2. Bộ công cụ Day 20 (pre-label, đồng thuận, QC)

Mọi script chạy từ thư mục gốc repo, cần `numpy` + `opencv-python` (`requirements.txt`).
Kết quả ghi vào `deliverables/`. Chạy trên Windows nhớ `PYTHONIOENCODING=utf-8` nếu console
không phải UTF-8 (script đã tự ép, nhưng `type`/`Get-Content` của PowerShell thì không).

## Luồng đầy đủ

> **Gói nộp thật là `submission/`.** `deliverables/` chỉ là phụ lục tooling
> (kết quả chạy pipeline dự phòng heuristic) — xem [`deliverables/README.md`](../deliverables/README.md).
> Tên lớp, kiểu hình và **từ vựng thuộc tính** luôn lấy từ
> [`submission/cvat_labels.json`](../submission/cvat_labels.json) — cấu hình CVAT project của lớp.

| Script | Việc | Đầu ra |
|---|---|---|
| `prelabel.py` | Pre-label **dự phòng** heuristic 5 lớp cho mọi clip, có track + keyframe + nội suy, gán `position` L1/R1/L2/R2 theo trục ảnh | `deliverables/prelabels/<clip>_prelabel.xml` (CVAT video 1.1), manifest, summary |
| `build_submission_csvs.py` | Dựng 4 CSV của gói nộp từ nguồn đã có trong repo (`edge_cases`, `change_requests`, `clip_metadata`, `qc2_sheet`) | `submission/*.csv` (UTF-8 BOM) |
| `consistency_check.py` | Đối chiếu số đã công bố với audit: 200 mốc frame, SHA-256 ảnh trên đĩa, 65/1067 và 404/1627 hình, bảng accept/edit/delete, giấy phép, cấu hình nhãn, **đối chéo nội bộ evidence_*** , tuyên bố của `TEAM.md` vs bằng chứng; xuất **danh sách tệp được dẫn chứng nhưng chưa có trong repo** | `submission/audit/consistency_check.json` |
| `report_evidence.py` | **Đo lại và đối chiếu** bộ `evidence_*` (frames/clips/tracks/summary/inputs) từ `frames/` + `clips/Cxx/annotations.xml`; mặc định ghi sang `submission/evidence_repro/` và in số cột khớp, chỉ ghi đè khi có `--write` | `evidence_*.csv/json` bản đo lại |
| `audit_numbers.py` | **Audit số** độc lập, 37 hạng mục: toàn vẹn + giải ngân của 2 zip, đối chéo `evidence_*`, các ngưỡng định lượng của đề HTML (≥5 ca, ≥3 form, ≥60 QC, 404 track), giấy phép ↔ `sources.csv`, quét CJK/mojibake, và liệt kê tệp được dẫn chứng nhưng thiếu | exit 0/1 + bảng in ra |
| `make_pdf.py` | Markdown → PDF (HTML + Chrome/Edge headless, không cần pandoc/Word) | `.pdf` cạnh tệp `.md` |
| `validate_cvat.py` | Kiểm cấu trúc tệp CVAT video 1.1 **theo cvat_labels.json**: kiểu hình ↔ kiểu lớp, từ vựng thuộc tính, thuộc tính lạ, điểm trong khung, box không ngược góc, có keyframe | báo cáo ✅/❌ từng tệp |
| `simulate_annotators.py` | **Chỉ kiểm pipeline**: hai bản gán mô phỏng có seed từ pre-label | `deliverables/_pipeline_check/<clip>_A.xml`, `_B.xml` |
| `make_team_gold.py` | Gom nhiều bản gán thành team-gold dự thảo (hình trung bình, thuộc tính đa số, hoà phiếu → `other`) + danh sách ca reviewer phải chốt | `submission/cvat_export/<clip>_team-gold.xml`, `disputed_<clip>.csv` |
| `iaa_video.py` | F1 theo lớp (Hungarian; box/polygon IoU, polyline `polyline_similarity`), độ lệch px, Cohen kappa, ID switch, flicker | bảng markdown + JSON |
| `prelabel_acceptance.py` | accept / edit / delete / missed theo track | bảng markdown + CSV chi tiết |
| `check_tracks.py` | Sàng lọc QCV-21…24 trên một tệp | bảng markdown + JSON |
| `gold_compare.py` | So annotator với team-gold + áp quy tắc Release/Hold/Rework + quy đổi F1 ra thang 15 điểm | bảng markdown + JSON |
| `make_qc_sample.py` | Rút mẫu phân tầng ≥ 60 nhãn, lập phiếu QC 2 trống (khi có XML) | `submission/qc2_sheet.csv` |
| `render_overlays.py` | Vẽ nhãn lên frame, `--privacy` che mặt/biển số, `--compare` soi cạnh gold | `deliverables/evidence/*.jpg` |
| `pipeline_check.py` | Tự kiểm 22 hạng mục của cả luồng, kèm 2 câu exit ticket của lab cài thành assertion | `deliverables/metrics/pipeline_check.json` |

## Ví dụ nhanh

```powershell
# kiểm số đã công bố có khớp tệp nguồn không (chạy được ngay, không cần XML)
python script/consistency_check.py

# dựng lại 4 CSV gói nộp
python script/build_submission_csvs.py

# pre-label dự phòng + tự kiểm luồng
python script/prelabel.py --debug
python script/pipeline_check.py --keep

# sau khi Task 3 export xong: đồng thuận giữa hai người
python script/iaa_video.py submission/cvat_export/day20_c02_ann1.xml `
    submission/cvat_export/day20_c02_ann2.xml --sample 10 --with-flicker `
    --json submission/audit/iaa_c02_v0.json

# ảnh bằng chứng cho form đề xuất (đã che mặt và biển số)
python script/render_overlays.py --clip C09 --frames 0 --privacy
```

## Thư viện dùng chung (`script/lib/`)

* `cvat_xml.py` — đọc/ghi **CVAT for video 1.1** (`<track>` + `<image>` + keyframe/outside/
  occluded), nội suy hình giữa hai keyframe giống CVAT, đọc cả định dạng *CVAT for images 1.1*,
  **khép mọi điểm vào trong khung ảnh** và **lọc thuộc tính theo từ vựng project** khi ghi
  (`sanitize_attrs`). `load_labels()` / `default_labels()` nạp cấu hình từ
  `submission/cvat_labels.json`, có bản dựng sẵn khớp 1-1 làm fallback — đây là chỗ duy nhất
  định nghĩa nhãn.
* `detect.py` — heuristic phát hiện theo frame (mặt nạ nền đường có tiên nghiệm phối cảnh + trừ
  trời/cây, vạch sơn, bó vỉa, đèn có kiểm tra "phát sáng", biển phẳng màu)
  + `vehicle_mask` để bật `occluded`. Ngưỡng tinh chỉnh trên gói C01–C10, nằm trong `Params`.
* `geom.py` — IoU mặt nạ, `box_iou`, `polyline_similarity` (giao đoạn theo đứng × lệch ngang),
  `polyline_deviation`, `point_jump`, `ring_displacement`, `average_geometry` (dựng gold),
  `hungarian`, `cohen_kappa`, `precision_recall_f1`.
* `compare.py` — ghép các chỉ số IAA và các phép kiểm QCV-21…24.
* `overlay.py`, `paths.py` — vẽ đè/contact sheet và đường dẫn + đọc `sources.csv`
  (`SUBMISSION`, `LABELS_JSON`, `clip_assignment`, `use_utf8_console`).
