# Tóm tắt bảng rà pre-label · toàn bộ 404 track

**Nguồn:** [`prelabel_acceptance.csv`](prelabel_acceptance.csv) (404 dòng, một dòng / track model)
đối chiếu với [`audit/cvat_parser.json`](audit/cvat_parser.json) (65 track bản rà).
Sinh lại bằng `script/consistency_check.py` · kiểm nhất quán: **22 PASS · 4 WARN · 0 FAIL**.

> Mục 2 của [`report.md`](../report.md) và [`prelabel_report.md`](prelabel_report.md) chỉ nêu
> **10 track đầu của C01** (0 giữ / 3 sửa / 7 xóa). Bảng dưới là toàn bộ 404 track —
> kết luận khác hẳn, xem mục "Vì sao con số toàn bộ tệ hơn".

---

## 1. Toàn bộ gói, theo lớp

| Lớp | Track model | accept | edit | delete | edit % | delete % | mean IoU cặp đã ghép |
|---|---:|---:|---:|---:|---:|---:|---:|
| `drivable` | 10 | 0 | 10 | 0 | 100% | 0% | 0,639 |
| `lane` | 4 | 0 | 2 | 2 | 50% | 50% | 0,450 |
| `road_curb` | 3 | 0 | 1 | 2 | 33% | 67% | 0,279 |
| `traffic_light` | 213 | 0 | 10 | 203 | 4,7% | **95,3%** | 0,614 |
| `traffic_sign` | 174 | 0 | 21 | 153 | 12,1% | **87,9%** | 0,851 |
| **Tổng** | **404** | **0** | **44** | **360** | **10,9%** | **89,1%** | 0,718 |

**Không một track nào được giữ nguyên.** Ngưỡng "giữ" là mean IoU ≥ 0,96 + cùng khoảng frame +
cùng thuộc tính; SAM2.1-B và Grounding DINO **không vượt qua được một track nào** trong 200 frame.

## 2. Theo clip, kèm số bản rà model **bỏ sót**

`missed` = số track của bản rà không có đối ứng trong pre-label
= `draft_tracks` − số `draft_track` xuất hiện ở dòng `edit`.

| Clip | Vai trò | Track model | Track bản rà | Ghớp được | **Bỏ sót** | missed % | edit | delete |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| C01 | clip_rieng | 80 | 10 | 5 | 5 | 50,0% | 5 | 75 |
| C02 | **overlap** | 40 | 11 | 8 | 3 | 27,3% | 8 | 32 |
| C03 | clip_rieng | 8 | 6 | 2 | 4 | 66,7% | 2 | 6 |
| C04 | clip_rieng | 34 | 5 | 5 | 0 | 0,0% | 5 | 29 |
| C05 | clip_rieng | 3 | 2 | 1 | 1 | 50,0% | 1 | 2 |
| C06 | **overlap** | 26 | 4 | 1 | 3 | **75,0%** | 1 | 25 |
| C07 | clip_rieng | 125 | 15 | 12 | 3 | 20,0% | 12 | 113 |
| C08 | clip_rieng | 36 | 6 | 6 | 0 | 0,0% | 6 | 30 |
| C09 | clip_rieng | 36 | 3 | 2 | 1 | 33,3% | 2 | 34 |
| C10 | clip_rieng | 16 | 3 | 2 | 1 | 33,3% | 2 | 14 |
| **Tổng** | | **404** | **65** | **44** | **21** | **32,3%** | **44** | **360** |

Cột "Bỏ sót = 5" của C01 trùng khớp con số đã công bố trong `report.md` §2 → phép tính tương thích.

## 3. Ba kết luận chỉ ra được từ số toàn bộ

1. **Model gần như không giúp gì cho `lane` và `road_curb`.**
   Cả gói chỉ có **4 track vạch làn** và **3 track mép đường**, trong khi bản rà chứa
   **109 hình `lane`** và **242 hình `road_curb`** (report.md §1). Điểm gợi ý video của
   SAM2.1-B evidently không được sinh ra cho hai lớp nét mảnh. → **Toàn bộ phần việc vạch/mép
   là vẽ tay**, pre-label không giảm được thời gian cho hai lớp chiếm 1/3 số hình.

2. **77% số track bị xóa là "track một lần nhấp nháy".**
   276/360 track bị xóa có span ≤ 2 frame (median span của nhóm xóa = **1,0 frame**,
   trong khi nhóm giữ-lại-sau-sửa có median = **17,5 frame**). Grounding DINO phát hiện
   rời rạc theo frame rồi ghép ID theo IoU → sinh ra hàng loạt track sống 1–2 frame.
   **Đây là lỗi tiền xử lý, không phải lỗi nhận thức**: chỉ cần lọc `span < 3 frame` trước khi
   giao pre-label là bỏ được ~77% rác, và số track annotator phải xoá tay giảm từ 360 xuống ~84.
   → Đã đưa thành `CR-08`.

3. **Vì sao con số toàn bộ tệ hơn con số 10 track đầu.**
   Nhóm "first_ten" (91 track) có tỉ lệ edit 27/91 = 30%, phần còn lại (313 track) chỉ 17/313 = 5%.
   Lý do: 10 track đầu của mọi clip luôn gồm `drivable` và các track dài, còn lại là vụn.
   Bảng 10 track đầu **đánh giá lạc quan sai lầm về pre-label**; từ lần báo cáo sau phải dùng
   toàn bộ track, hoặc ít nhất nêu rõ mẫu là 10 track đầu.

## 4. Hệ quả cho Round 1

| Lớp | Cách dùng pre-label |
|---|---|
| `drivable` | Dùng làm khung khởi đầu, **sửa biên** (mean IoU 0,639) — 10/10 track đều phải sửa |
| `lane`, `road_curb` | **Bỏ pre-label, vẽ tay.** mean IoU chỉ 0,45 / 0,28 và cả gói vỏn vẹn 7/404 track |
| `traffic_light` | Lọc span < 3 frame rồi mới xem; 95% là rác, và phần lớn là đèn phương tiện |
| `traffic_sign` | Có tín hiệu tốt nhất (mean IoU 0,851) nhưng vẫn 88% bị xóa — dùng làm gợi ý vị trí, tự quyết `group` |

## 5. Chạy lại / kiểm lại

```powershell
python script/consistency_check.py        # đối chiếu số đã công bố với tệp nguồn
python script/prelabel_acceptance.py <prelabel.xml> <ban_ra.xml>   # khi có XML mới
```
