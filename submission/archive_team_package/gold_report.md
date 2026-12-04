# Báo cáo team-gold và điểm kết quả nhãn

**Nhóm:** 033+066 · **Cập nhật:** 05/12/2026
**Trạng thái:** **CHƯA CÓ TEAM-GOLD** — đây là báo cáo về *điều kiện để có* và *cách tính điểm khi có*.

---

## 1. Vì sao chưa có

Team-gold là kết quả adjudicate của **overlap clip** sau khi hai annotator gán độc lập
(Task 3) và nhóm triage xong (Task 5). audit hiện chỉ ghi nhận 10 tệp `cvat_export/day20_cXX_ann1.xml`
và 4 tệp `rounds/{v0,v1}/day20_c0{2,6}_ann1.xml` — **toàn bộ là ann1**, không có ann2, không có gold
(xem `submission/audit/consistency_check.json`, hai dòng WARN).

| Tệp cần có | Số lượng | Hiện có |
|---|---:|---:|
| `day20_c02_ann1.xml` / `ann2.xml` (v0 và v1) | 4 | 2 (thiếu ann2 cả hai vòng) |
| `day20_c06_ann1.xml` / `ann2.xml` (v0 và v1) | 4 | 2 (thiếu ann2 cả hai vòng) |
| `day20_c02_gold.xml`, `day20_c06_gold.xml` | 2 | 0 |
| **Tổng thiếu** | | **6 XML** |

Nếu nhóm có 3 người gán thì mỗi người phải có bản độc lập cho cả hai overlap clip ở cả hai vòng;
khi đó tổng thiếu là **10 XML** (đúng như `report.md` mục 4 đã nêu).

## 2. Quy trình dựng gold đã chuẩn bị sẵn

```powershell
# 1. Reviewer gom hai bản độc lập thành gold DỰ THẢO + danh sách ca phải chốt
python script/make_team_gold.py --clip C02 `
    rounds/v0/day20_c02_ann1.xml rounds/v0/day20_c02_ann2.xml
#   → submission/cvat_export/day20_c02_team-gold.xml  (dự thảo)
#   → submission/audit/disputed_c02.csv

# 2. Reviewer chốt từng dòng trong disputed_c02.csv trực tiếp trong CVAT
#    (mỗi dòng = một cụm chỉ một người vẽ, hoặc thuộc tính bất đồng)

# 3. Xuất lại, đổi tên thành gold chính thức
#    → day20_c02_gold.xml

# 4. Chấm từng annotator so với gold + áp quy tắc Release/Hold/Rework
python script/gold_compare.py submission/cvat_export/day20_c02_gold.xml `
    rounds/v1/day20_c02_ann1.xml rounds/v1/day20_c02_ann2.xml `
    --qc submission/qc2_sheet.csv --json submission/audit/gold_c02.json
```

`make_team_gold.py` hoạt động theo đúng cấu hình nhãn của project
([`cvat_labels.json`](../cvat_labels.json)): hình học lấy trung bình theo hàng ảnh,
thuộc tính lấy theo phiếu đa số, **hoà phiếu → `other`/`unknown` và đưa vào danh sách chờ
reviewer** chứ không đoán.

## 3. Cách tính điểm khi có gold (mục 8 của đề HTML)

| Đại lượng | Công thức | Nguồn |
|---|---|---|
| F1 theo lớp | Ghớp annotator ↔ gold theo lớp, ngưỡng IoU ≥ 0,5 (box/polygon) — `lane`/`road_curb` chờ CR-09 duyệt để dùng ngưỡng lệch ≤ 10 px | `gold_compare.py` |
| Điểm kết quả nhãn | `15 × (F1 − 0,50) / 0,35`, chặn trong [0, 15] — F1 0,50 → 0 điểm; F1 0,85 → 15 điểm | `gold_compare.f1_to_points()` |
| Điểm lỗi QA | 10 điểm nếu lỗi chính ≤ 5% số nhãn kiểm | `qc2_sheet.csv` |
| Quyết định lô | ≥ 1 lỗi nặng → Rework; lỗi chính > 5% → Rework; còn `cho_reviewer` → Hold; mẫu < 60 → Hold; còn lại → Release | `gold_compare.decide()` |

Ước lượng **thận trọng** từ số đã có (không phải điểm thật):

| Lớp | F1 pre-label ↔ bản rà v1 | F1 suy ra nếu gold ≈ bản rà | Điểm quy đổi thô |
|---|---:|---:|---:|
| `drivable` | 1,000 | ~1,00 | 15,0 |
| `traffic_light` | 0,273 | 0,27–0,45 | 0,0 |
| `traffic_sign` | 0,030 | 0,03–0,20 | 0,0 |
| `lane`, `road_curb` | 0,000 (thước IoU sai — CR-09) | **không kết luận được** | — |

> **Không dùng bảng này để tự cho điểm.** Nó chỉ cho thấy: nếu không đổi thước đo cho polyline
> (CR-09) và không sửa `traffic_sign` (CR-04), điểm "Kết quả nhãn" (25 điểm, lớn nhất) sẽ sát 0
> dù công sức gán là thật.

## 4. Việc của reviewer để mục này hết trống

1. Chạy Round 1 với **hai** người độc lập trên C02 và C06, export đủ 4 tệp v0.
2. `make_team_gold.py` → chốt `disputed_c02.csv`, `disputed_c06.csv` → xuất 2 tệp gold.
3. Round 2 (đổi vai) → export 4 tệp v1.
4. Chạy `gold_compare.py` ở mục 2 bước 4, dán kết quả vào §3 của [`iaa_report.md`](iaa_report.md)
   và cập nhật [`decision.md`](decision.md).
