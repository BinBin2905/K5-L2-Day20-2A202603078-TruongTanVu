# Mã lỗi Phiếu QC 2 (mở rộng cho video) và quy tắc quyết định

Giữ nguyên 12 mã Day 11 (QC1-01…QC1-12) và 8 mã Day 20 (QC2-13…QC2-20); **thêm 4 mã video**
theo mục 7 của đề HTML. Nghĩa và mức nặng **không đổi** so với bản gốc.

## 1. Mã video (mới)

| Mã | Nhóm | Kiểm tra | Mức | Sàng lọc tự động |
|---|---|---|---|---|
| **QCV-21** | ID | Cùng một vật thể một ID xuyên suốt clip; không gộp hai vật thể vào một ID | chính | `check_tracks.py` → QCV-21 (cặp track cùng lớp trùng ≥ 60%) |
| **QCV-22** | Thuộc tính | Không flicker: thuộc tính chỉ đổi khi đổi thật | chính | `check_tracks.py` → QCV-22 |
| **QCV-23** | Hình học | Polyline/polygon không giật giữa hai frame liền kề (nhảy > 10 px không do chuyển động xe) | nhẹ | `check_tracks.py` → QCV-23 |
| **QCV-24** | Vòng đời track | Track bắt đầu/kết thúc đúng lúc vật thể vào/ra khung; bị che thì dùng `occluded` | chính | `check_tracks.py` → QCV-24 |

## 2. Mã kế thừa hay gặp lại ở batch này

| Mã | Nội dung ngắn | Mức | Gặp ở |
|---|---|---|---|
| QC1-05 | Polygon tự cắt / cạnh không khép | nặng | biên `drivable` chỗ cua |
| QC1-07 | Box lấy thừa nền, ôm cả cột giá đỡ, cả vùng sáng loang | chính | C02 (loang đèn đêm), C08 (bộ đếm giây) |
| QC1-09 | Polyline lệch tâm nét sơn | chính | C06 vạch mờ, C07 sọc ngang |
| QC1-11 | Vết nứt / đường vá nhựa được gán như vạch sơn | chính | C09 đường ướt |
| QC2-16 | Sai `color` đèn tại frame đổi trạng thái | chính | C02, C10 |
| QC2-18 | Sai `group` biển (nhầm quảng cáo, nhầm nhóm chức năng) | chính | C08, C09 |
| QC2-20 | Quên bật `occluded` khi xe/người che | nhẹ | C01, C04, C05 |

> Danh sách đầy đủ 20 mã nằm ở Day 11/Day 20 của lớp. Bảng trên là phần mà bộ công cụ
> có thể tự sàng lọc một phần.

## 3. Thuộc tính nào được chấm theo project thật

Chỉ những thuộc tính có trong [`cvat_labels.json`](cvat_labels.json):

| Lớp | Thuộc tính được chấm | Không được dùng (project không có) |
|---|---|---|
| `drivable` | `area_type` ∈ direct / alternative | — |
| `lane` | `position` ∈ L1/R1/L2/R2/other · `style` ∈ solid/dashed · `color` ∈ white/yellow/other · `kind` ∈ single/double | `side`, `truncated` |
| `road_curb` | *(không có)* | `side` |
| `traffic_light` | `color` ∈ unknown/red/yellow/green/off | — |
| `traffic_sign` | `group` ∈ other/prohibitory/mandatory/warning/information/supplementary | `truncated` |

Ghi lỗi QC2-18/QC2-16 **chỉ** khi giá trị viết ra nằm ngoài dải trên, hoặc nằm trong dải nhưng
sai so với ảnh. Gán một giá trị không tồn tại trong project là lỗi nặng (import CVAT sẽ reject).

## 4. Cách chấm một dòng trong [`qc2_sheet.csv`](qc2_sheet.csv)

1. Mở clip ở `frame`, soi `nhan` / `track_id` (hoặc với dòng tổng hợp: kiểm đúng khoảng đã nêu).
2. `ma_qc`: `đạt` nếu không lỗi; nếu có lỗi thì ghi **mã nặng nhất** tìm được.
3. `muc_do` ∈ `nặng` / `chính` / `nhẹ` / `đạt` — khớp mức ở bảng 1–2.
4. `mo_ta`: một câu đủ để người khác tái hiện lỗi.
5. `status`: `ok` nếu đã chốt; `cho_reviewer` nếu là ca mơ hồ chờ quyết định guideline.
6. `nguoi_kiem`: người kiểm **khác** người đã gán track đó (bắt buộc ở round 2 — hiện sheet
   đang ghi "Annotator tự kiểm", đó chính là lý do 6 dòng còn `cho_reviewer`).

## 5. Quy tắc quyết định lô

```
≥ 1 lỗi nặng                          → Rework
lỗi chính > 5% số nhãn kiểm           → Rework
còn dòng status = cho_reviewer        → Hold
số nhãn kiểm < 60                     → Hold (chưa đủ căn cứ, kiểm thêm)
còn lại                               → Release
```

Áp tự động:

```powershell
python script/gold_compare.py submission/cvat_export/day20_c02_gold.xml `
    rounds/v1/day20_c02_ann1.xml --qc submission/qc2_sheet.csv
```

Với bản ghi hiện tại (123 nhãn, 0 lỗi nặng, 0 lỗi chính còn mở, **6+1 dòng `cho_reviewer`**)
→ máy cho **Hold**, khớp [`decision.md`](decision.md).

## 6. Lập phiếu per-shape khi có XML

`qc2_sheet.csv` hiện là **bản ghi tổng hợp** (5 dòng) vì 27 XML chưa có trong repo.
Khi XML được đưa vào, dựng phiếu theo từng nhãn:

```powershell
python script/make_qc_sample.py --source <thu_muc_chua_xml> --size 72
```
