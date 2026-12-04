# Báo cáo pre-label

- Model: YOLOE-26s-seg (yoloe-26s-seg.pt, prompt 'traffic light' / 'traffic sign', conf 0.15, imgsz 1280, ByteTrack)
- Pre-label: 209_clip_084_model.xml (6 track)
- Đã sửa: 209_clip_084_review.xml (7 track)
- Đã review: 6/6 track pre-label

| Accept | Edit | Delete | Missed |
|---|---|---|---|
| 0 (0%) | 1 (17%) | 5 (83%) | 6 |

Tỉ lệ accept / edit / delete tính trên số track pre-label đã review.
Missed là số track chỉ có trong bản đã sửa. Số này phản ánh các track bỏ sót mà nhóm đã bổ sung.

## Model bỏ sót (dài nhất trước, chọn tối đa 3 điểm cho báo cáo)

| Track | Lớp | Frame | Số frame |
|---|---|---|---|
| #0 | traffic_light | f0–f49 | 50 |
| #1 | traffic_light | f0–f49 | 50 |
| #4 | traffic_sign | f0–f49 | 50 |
| #5 | traffic_sign | f0–f49 | 50 |
| #2 | traffic_light | f0–f15 | 16 |
| #3 | traffic_light | f0–f10 | 11 |

## Chi tiết theo track

| Trạng thái | Track model | Track đã sửa | Lớp | Lý do sửa |
|---|---|---|---|---|
| edit | 0 | 6 | traffic_sign | vòng đời, hình, thuộc tính |
| delete | 1 | — | traffic_light | — |
| delete | 2 | — | traffic_light | — |
| delete | 3 | — | traffic_light | — |
| delete | 4 | — | traffic_light | — |
| delete | 5 | — | traffic_sign | — |

## Nguồn & cách review

- Pre-label chạy bằng YOLOE-26s-seg (text prompt, ByteTrack) trên 50 frame `clip_084`. Nhãn model gán mặc định `color=unknown` cho đèn và `group=prohibitory` cho biển; model không có thông tin màu đèn hay nhóm biển theo QCVN.
- Bản đã sửa `209_clip_084_review.xml` trùng bản nộp `v1/clip084_tung.xml` (B gán lượt cuối sau khi E review).
- Ngưỡng ghép track của script: độ giống trung bình ≥ 0,5 trên hợp các frame. Track model chỉ xuất hiện một phần clip, hoặc lệch vài px trên đèn nhỏ ~15 px, bị tính `delete` và track thật tương ứng bị tính `missed`.

## 3 ví dụ missed

1. **`#0`, `#1` traffic_light (2 đèn xanh giữa ngã tư), f0–f49.** Đèn chỉ khoảng 15×18 px, ban đêm, quầng sáng xanh lan rộng. Model chỉ bắt được một đèn từ f24 (track model `#4`, conf 0,42–0,72) với box lệch tâm, độ giống chỉ 0,24, nên cả hai đèn bị tính missed. Nguyên nhân: vật nhỏ + quầng sáng ban đêm.
2. **`#5` traffic_sign (biển BRT xanh), f0–f49.** Model nhận đúng biển nhưng chỉ từ f24 (track model `#5`, độ giống 0,91 trên đoạn trùng). Ở f0–f23 model chỉ giữ box trên biển phụ "LÀN XE BUÝT NHANH" ngay bên dưới (track model `#0`), bỏ qua biển BRT. Vòng đời chỉ phủ 26/50 frame nên độ giống trung bình còn 0,47 < 0,5.
3. **`#4` traffic_sign (biển hạn chế chiều cao 3,7 m, tròn viền đỏ), f0–f49.** Model không có box nào trên biển này ở cả 50 frame dù biển rõ. Prompt "traffic sign" bắt tốt biển chữ nhật có chữ nhưng bỏ sót biển tròn nhỏ ~20 px cạnh đèn đường.

Kết luận: với clip đêm, pre-label YOLOE chỉ dùng được làm gợi ý vị trí biển chữ nhật lớn; đèn tín hiệu và biển tròn nhỏ vẫn phải gán tay.
