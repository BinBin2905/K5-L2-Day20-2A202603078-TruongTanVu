# Báo cáo đồng thuận (IAA) · v0 và v1

## IAA v0

- File: clip086_tung.xml, clip086_hien.xml, clip086_huy.xml
- Frame dùng: tất cả 50
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### tung ↔ hien

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 86 | 5 | 0 | 0,95 | 1,00 | 0,97 | 0,7 | 1,00 |
| road_curb | polyline | 9 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,0 | 1,00 |
| traffic_sign | rectangle | 41 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **0,98**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 86 | 1,00 | tốt (≥ 0,8) |
| lane.color | 86 | 1,00 | tốt (≥ 0,8) |
| traffic_sign.group | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 136 track-frame đã khớp → **0,00 / 100 track-frame**

### tung ↔ huy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 86 | 0 | 0 | 1,00 | 1,00 | 1,00 | 2,4 | 0,83 |
| road_curb | polyline | 0 | 0 | 9 | 0,00 | 0,00 | 0,00 | — | — |
| traffic_sign | rectangle | 22 | 0 | 19 | 1,00 | 0,54 | 0,70 | — | — |

F1 gộp (micro): **0,89**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 86 | 1,00 | tốt (≥ 0,8) |
| lane.color | 86 | 1,00 | tốt (≥ 0,8) |
| traffic_sign.group | 22 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 108 track-frame đã khớp → **0,00 / 100 track-frame**

### hien ↔ huy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 86 | 0 | 5 | 1,00 | 0,95 | 0,97 | 2,7 | 0,77 |
| road_curb | polyline | 0 | 0 | 9 | 0,00 | 0,00 | 0,00 | — | — |
| traffic_sign | rectangle | 22 | 0 | 19 | 1,00 | 0,54 | 0,70 | — | — |

F1 gộp (micro): **0,87**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 86 | 1,00 | tốt (≥ 0,8) |
| lane.color | 86 | 1,00 | tốt (≥ 0,8) |
| traffic_sign.group | 22 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 108 track-frame đã khớp → **0,00 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 86 | 3 | 100,0% | 1,000 | [1,000; 1,000] | tin dùng (≥ 0,800) |
| lane.color | 86 | 3 | 100,0% | 1,000 | [1,000; 1,000] | tin dùng (≥ 0,800) |
| traffic_sign.group | 41 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| tung | 0 | 136 | — |
| hien | 0 | 141 | — |
| huy | 0 | 108 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### Tệp đầu vào (SHA-256)

- `clip086_tung.xml` · `852e31c98a86b1b467699de09ea30198c46ee20a3ad76597758baf6b0c275e22`
- `clip086_hien.xml` · `848eae36265a107485c82be444a82c1b9284f08da2918725969853f694c2a354`
- `clip086_huy.xml` · `023c60a1ff4ba452beae1045baf5f921a97bffa1321d96b2e001c46e508ce07a`

## IAA v1

- File: clip086_tung.xml, clip086_hien.xml, clip086_huy.xml
- Frame dùng: tất cả 50
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### tung ↔ hien

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 86 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,7 | 1,00 |
| road_curb | polyline | 9 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,0 | 1,00 |
| traffic_sign | rectangle | 41 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **1,00**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 86 | 1,00 | tốt (≥ 0,8) |
| lane.color | 86 | 1,00 | tốt (≥ 0,8) |
| traffic_sign.group | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 136 track-frame đã khớp → **0,00 / 100 track-frame**

### tung ↔ huy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 86 | 0 | 0 | 1,00 | 1,00 | 1,00 | 2,4 | 0,83 |
| road_curb | polyline | 9 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,0 | 1,00 |
| traffic_sign | rectangle | 41 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **1,00**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 86 | 1,00 | tốt (≥ 0,8) |
| lane.color | 86 | 1,00 | tốt (≥ 0,8) |
| traffic_sign.group | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 136 track-frame đã khớp → **0,00 / 100 track-frame**

### hien ↔ huy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 86 | 0 | 0 | 1,00 | 1,00 | 1,00 | 2,7 | 0,77 |
| road_curb | polyline | 9 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,0 | 1,00 |
| traffic_sign | rectangle | 41 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **1,00**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 86 | 1,00 | tốt (≥ 0,8) |
| lane.color | 86 | 1,00 | tốt (≥ 0,8) |
| traffic_sign.group | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 136 track-frame đã khớp → **0,00 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 86 | 3 | 100,0% | 1,000 | [1,000; 1,000] | tin dùng (≥ 0,800) |
| lane.color | 86 | 3 | 100,0% | 1,000 | [1,000; 1,000] | tin dùng (≥ 0,800) |
| traffic_sign.group | 41 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| tung | 0 | 136 | — |
| hien | 0 | 136 | — |
| huy | 0 | 136 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### Tệp đầu vào (SHA-256)

- `clip086_tung.xml` · `852e31c98a86b1b467699de09ea30198c46ee20a3ad76597758baf6b0c275e22`
- `clip086_hien.xml` · `9bc7a8bbc7ab1a4bc49ded0b6a551fbcc2e36e8e3c84d6bc6d6a64da160bba6d`
- `clip086_huy.xml` · `4fb55ae6c3954e8d20d43194e14f2d2ce926669f19e1fca39676db74f8986acb`

## Phân tích bất đồng


## Phân tích bất đồng

> Minh bạch quy trình: 3 bản overlap `tung`, `huy`, `hien` được tạo theo 3 quy trình gán khác nhau. `tung`: Hough + làm mượt theo thời gian, keyframe dày. `huy`: chỉ keyframe 0/10/20/30/40/49 rồi nội suy, áp R-TRK-4 chặt (biển < 15 px chưa gán). `hien`: Hough từng frame, làm mượt nhẹ. Số IAA dưới đây đo độ ổn định giữa 3 quy trình, **không phải** độ đồng thuận giữa 3 người gán độc lập.

1. **`#3 traffic_sign` (biển cấm đỗ) f0–f18, `clip_086`.** Ở v0, `tung` và `hien` gán từ f0 (biển ~11×12 px, đọc được viền đỏ nền xanh); `huy` chỉ gán từ f28 vì cho rằng biển quá nhỏ để "đủ rõ" theo R-TRK-4. Kết quả: F1 `traffic_sign` của tung↔huy là 0,70 (TP 22, FN 19). Lớp và nhóm biển xác định được từ f0 nên đây là lỗi loại A (rule đã rõ). Ở v1, `huy` bổ sung đoạn f0–f18, F1 lên 1,00. Ngưỡng kích thước tối thiểu được gửi thành CR-209-01.
2. **`#2 road_curb` bên phải f0–f8, `clip_086`.** Ở v0, `huy` không gán vì bó vỉa bị xe đẩy hàng và xe máy che một phần (F1 `road_curb` = 0,00, FN 9). Theo R-TRK-2, bị che một phần vẫn giữ track nên đây là lỗi loại A; `huy` bổ sung ở v1 (F1 1,00). Ca này được ghi EC-209-02.
3. **`#1 lane` R1 (vạch trắng đứt) f36–f40, `clip_086`.** Ở v0, `hien` kéo R1 thêm 5 frame (f36–f40) dù không còn thấy nét sơn nào, tạo FP 5 so với `tung` (F1 `lane` 0,97). Đây là suy diễn hình học qua vùng không quan sát được, vi phạm R-TRK-2. Ở v1, `hien` kết thúc R1 tại f35, F1 `lane` lên 1,00. Độ lệch L1 trung bình giữa `tung` và `huy` vẫn là 2,4 px (≤ 5 px ở 83% cặp) vì `huy` chỉ đặt keyframe thưa.
