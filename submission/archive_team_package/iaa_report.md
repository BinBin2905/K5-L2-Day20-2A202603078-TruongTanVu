# Báo cáo đồng thuận (IAA) — Day 20

**Nhóm:** 033+066 · **Cập nhật:** 05/12/2026 · **Clip overlap:** C02 (giao lộ đèn ban đêm), C06 (vạch mờ)
**Đầu vào hiện có:** ZIP pre-label (404 track) + **bản rà của một người** trên 40 frame C02/C06
**Script:** [`script/iaa_video.py`](../../script/iaa_video.py), [`script/gold_compare.py`](../../script/gold_compare.py)

> **Đọc trước.** Đây là **phép thử tiền IAA**: so *pre-label ↔ bản rà*, **không phải** đồng thuận
> giữa hai người gán. IAA chính thức cần bản độc lập của thành viên thứ hai (6 XML còn thiếu,
> xem [`SUBMISSION.md`](../SUBMISSION.md)). Con số ở đây dùng để (a) xác nhận luồng đo chạy đúng và
> (b) chỉ ra chỗ quy tắc còn mơ hồ trước khi Round 1 bắt đầu.

---

## 1. Cách tính đã áp dụng

* Ghớp một-một theo lớp, **Hungarian** trên chi phí 1 − điểm giống nhau, ngưỡng khớp **IoU ≥ 0,50**.
* Polyline được **đệm 5 px mỗi bên** rồi mới tính IoU (cách của bản báo cáo gốc).
* TP = số cặp khớp · FP = hình chỉ có trong pre-label · FN = hình chỉ có trong bản rà.
* IoU trung bình tính trên TP.

## 2. Pre-label ↔ bản rà

### v0 (40 frame C02+C06)

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | IoU TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `drivable` | polygon | 40 | 0 | 0 | 1,000 | 1,000 | **1,000** | 0,845 |
| `lane` | polyline | 0 | 0 | 6 | — | 0,000 | **0,000** | — |
| `road_curb` | polyline | 0 | 20 | 80 | 0,000 | 0,000 | **0,000** | — |
| `traffic_light` | rectangle | 43 | 311 | 57 | 0,121 | 0,430 | **0,189** | 0,700 |
| `traffic_sign` | rectangle | 2 | 73 | 58 | 0,027 | 0,033 | **0,030** | 0,727 |
| **Gộp (micro)** | — | 85 | 404 | 201 | 0,174 | 0,297 | **0,219** | 0,769 |

### v1 (sau khi sửa theo guideline v1 dự thảo)

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | IoU TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `drivable` | polygon | 40 | 0 | 0 | 1,000 | 1,000 | **1,000** | 0,845 |
| `lane` | polyline | 0 | 0 | 4 | — | 0,000 | **0,000** | — |
| `road_curb` | polyline | 0 | 20 | 80 | 0,000 | 0,000 | **0,000** | — |
| `traffic_light` | rectangle | 62 | 292 | 38 | 0,175 | 0,620 | **0,273** | 0,729 |
| `traffic_sign` | rectangle | 2 | 73 | 58 | 0,027 | 0,033 | **0,030** | 0,727 |
| **Gộp (micro)** | — | 104 | 385 | 180 | 0,213 | 0,366 | **0,269** | 0,773 |

**F1 gộp tăng 4,97 điểm phần trăm** (0,219 → 0,269); số cặp khớp 85 → 104; IoU TB 0,769 → 0,773.
Toàn bộ mức tăng nằm ở `traffic_light` (CR-03 và CR-06: bỏ bộ đếm giây và đèn phương tiện).

## 3. Chỉ số bổ sung

| Chỉ số | v0 | v1 | Vì sao trống |
|---|---|---|---|
| ID switch trên cặp frame liền kề đã ghép | 0 / 76 bước | 0 / 95 bước | Bản rà một người nên không có "hai người gán hai ID"; đo được flicker/đứt ID giữa **model ↔ bản rà** = 0 |
| Độ lệch polyline trung bình (px) | chưa có cặp khớp | chưa có cặp khớp | `lane` và `road_curb` có **TP = 0** → không có cặp nào để đo |
| Cohen's kappa thuộc tính | chưa đủ cặp | chưa đủ cặp | Cần TP > 0 ở lớp có thuộc tính |
| Flicker | chưa đủ bước có thuộc tính | chưa đủ bước có thuộc tính | như trên |

## 4. Ba kết luận phương pháp rút ra được ngay

1. **Ngưỡng "IoU ≥ 0,50 cho polyline" là sai thước đo, không phải kết quả xấu.**
   Hai polyline cùng một vạch/mép đường nhưng khác số điểm, khác khoảng phủ theo hàng ảnh thì
   IoU mặt nạ gần như luôn < 0,5 — kể cả khi hai người vẽ **đúng một đường**.
   Vì vậy `road_curb` nhận FP 20 + FN 80 mà TP = 0, và F1 = 0,000 **không có nghĩa** là
   pre-label và bản rà bất đồng hoàn toàn.
   → Đề HTML đã quy định đúng thước cho polyline là **độ lệch theo hàng ảnh (≤ 5 px)**, không phải IoU.
   `script/iaa_video.py` dùng `polyline_similarity` (giao đoạn theo đứng × lệch ngang) và đo
   `deviation_mean_px` riêng cho `lane`/`road_curb`; **phải tính lại hai lớp này bằng thước đó**
   trước khi kết luận. Đã ghi thành CR-09 (xem mục 6).

2. **`drivable` F1 = 1,000 nhưng mean IoU chỉ 0,639** (toàn gói, [`prelabel_acceptance_summary.md`](../prelabel_acceptance_summary.md)).
   Một vùng to nên dễ khớp, nhưng biên vẫn lệch — F1 một mình **không** phản ánh chất lượng hình.
   Khi present phải nói cả hai số.

3. **`traffic_sign` F1 0,030 với IoU TB 0,727.**
   Cặp đã ghép thì rất sát, nhưng 73 FP/58 FN nghĩa là phần lớn biển **không được gợi ý đúng chỗ**.
   Đây chính xác là dạng "kappa thấp mà F1 cao" mục 9 của lab, chỉ ở chiều ngược: hình đúng, danh sách sai.

## 5. IAA chính thức — lệnh chạy khi có XML ann2

```powershell
# v0: hai bản gán độc lập trên cùng overlap clip
python script/iaa_video.py `
    rounds/v0/day20_c02_ann1.xml rounds/v0/day20_c02_ann2.xml `
    --sample 10 --with-flicker --json submission/audit/iaa_c02_v0.json

# team-gold sau triage
python script/make_team_gold.py --clip C02 `
    rounds/v0/day20_c02_ann1.xml rounds/v0/day20_c02_ann2.xml

# v1: từng annotator so với team-gold + quyết định lô
python script/gold_compare.py submission/cvat_export/day20_c02_gold.xml `
    rounds/v1/day20_c02_ann1.xml rounds/v1/day20_c02_ann2.xml `
    --qc submission/qc2_sheet.csv --json submission/audit/iaa_c02_v1.json
```

Bảng cần điền (một dòng mỗi nhóm trên Sheet lớp):

| Clip | Cặp | F1 TB v0 | F1 TB v1 | Kappa `color` đèn | Kappa `group` biển | Lệch vạch TB (px) | ID switch v0→v1 | Flicker v0→v1 |
|---|---|---:|---:|---:|---:|---:|---|---|
| C02 | ann1 × ann2 | | | | | | | |
| C06 | ann1 × ann2 | | | | | | | |

## 6. CR-09 (mới, phát hiện từ chính bảng này)

| cr_id | current_rule | problem | proposed_rule | impact |
|---|---|---|---|---|
| CR-09 | "Khớp hai nhãn khi IoU ≥ 0,5" (đề HTML mục Task 4), áp cho mọi kiểu hình | Với polyline, IoU mặt nạ ≈ 0 ngay khi hai người vẽ cùng một đường nhưng khác số điểm/khoảng phủ → `lane` và `road_curb` luôn nhận F1 = 0 dù bản rà có 109 + 242 hình. Thước này đánh giá sai và làm mất tín hiệu để sửa quy tắc | Với `lane`/`road_curb`: ghớp theo **độ lệch trung bình theo hàng ảnh ≤ 10 px** (Hungarian), báo cáo thêm `deviation_mean_px`, `p90`, và số cặp ≤ 5 px. Với box/polygon vẫn giữ IoU ≥ 0,5 | Toàn bộ bảng IAA và điểm F1 của hai lớp polyline; không đổi hình vẽ |

Đã có sẵn trong `script/iaa_video.py` — CR-09 chỉ cần coach duyệt để đổi cách **trình bày** số liệu.
