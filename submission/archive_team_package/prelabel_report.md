# Báo cáo pre-label

Nguồn dùng để rà là `prelabel_5classes_tracks_200.zip`. Đã xác minh 40 hash trong manifest.
Theo báo cáo trong ZIP, SAM2.1-B dùng điểm gợi ý và bộ nhớ video cho vùng đường, vạch và mép đường. Grounding DINO cho box đèn và biển, ghép ID theo IoU. Bản rà dùng các đề xuất trong ZIP và lưu bản đầu vào để đối chiếu.

Đầu vào có 200 frame, 404 track và 1633 hình thô (1.627 hình hợp lệ sau khi loại 6 hình lỗi hình học). Loại 6 hình khỏi phép ghép do hình học, ZIP gốc giữ làm bằng chứng.

> **Đọc kèm** [Tóm tắt toàn bộ 404 track](../prelabel_acceptance_summary.md). Bảng dưới chỉ là
> **10 track đầu của C01**; trên toàn bộ 404 track thì kết quả xấu hơn nhiều:
> **0 accept · 44 edit · 360 delete (89,1%)**, và bản rà có **21/65 track (32,3%)** bị model bỏ sót.

## C01 · 20 frame

10 track đầu theo thứ tự xuất hiện: **0 giữ, 3 sửa, 7 xóa khỏi bản nháp**. Bản rà có 5 track thiếu đối ứng. ID switch quan sát trước sửa là 12.

| ID máy | Lớp | Frame | Kết quả | Track bản rà | IoU cao nhất |
|---:|---|---|---|---:|---:|
| 0 | `drivable` | 1–20 | Sửa | 0 | 0.772 |
| 1 | `lane` | 1–19 | Xóa |  |  |
| 2 | `traffic_light` | 1–6 | Sửa | 5 | 0.916 |
| 3 | `traffic_light` | 1–5 | Xóa |  |  |
| 4 | `traffic_light` | 1–12 | Xóa |  |  |
| 5 | `traffic_light` | 1–10 | Xóa |  |  |
| 6 | `traffic_sign` | 1–4 | Xóa |  |  |
| 7 | `traffic_light` | 1–1 | Xóa |  |  |
| 8 | `traffic_light` | 1–1 | Xóa |  |  |
| 9 | `traffic_sign` | 1–5 | Sửa | 8 | 0.914 |

## Ba chỗ bỏ sót hoặc sai đường biên rõ

- EC09 · C01 f01–f13, track nháp 1. Vạch trắng trái thiếu polyline khớp trên tâm sơn.
- EC10 · C01 f01–f13, track nháp 2. Vạch trắng phải thiếu polyline khớp qua đoạn xe máy che.
- EC11 · C01 f01–f06, track nháp 3. Chân bó vỉa của đảo nhỏ bên trái thiếu track tương ứng.

Track máy và track nháp cùng lớp được ghép một-một theo IoU trung bình trên phần frame giao nhau. Cặp xét cần ít nhất một frame có IoU ≥ 0,30. Giữ cả track cần IoU trung bình ≥ 0,96, cùng khoảng frame và cùng thuộc tính. Xóa nghĩa là không có đối ứng trong bản rà hiện tại. Các đề xuất xa hoặc mờ vẫn có thể cần reviewer xem lại.

Dùng pre-label này làm gợi ý ở Round 1. Rà biên vùng đường và tâm vạch trước, rồi xác minh box đèn và biển. Điền màu, nhóm biển và trạng thái che khuất khi có căn cứ từ ảnh.
