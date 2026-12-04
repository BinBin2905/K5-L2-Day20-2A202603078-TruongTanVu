# Report Day 20 · Gán nhãn phần tử đường

**Trạng thái HOLD · Cập nhật 05/12/2026.** Hồ sơ trên máy có đủ **11/11 file tổng hợp được nêu đích danh trong đề HTML**, 10 clip và 200 frame. Còn thiếu **6 XML** theo phương án 2 người gán, cùng mã form đã gửi và duyệt của coach. Một số file hiện có đang ở bản dự thảo hoặc chứa số đối chiếu thử.

## 1. Dữ liệu và bản gán

- **10 nguồn CC BY đã xác minh**, 10 đoạn × 4 giây × 5 fps. Cả **200 frame** khớp mốc giải mã và có kích thước **1280 × 720**.
- **C02** là overlap giao lộ có đèn ban đêm. **C06** là overlap đường có vạch mờ. Tám clip còn lại là clip riêng.
- Có **65 track và 1.067 hình nhãn**. Một hình là một lượt nhãn ở một frame.

| Clip | Track | Vùng xe chạy | Vạch làn | Mép đường | Đèn | Biển | Tổng hình |
|---|---:|---:|---:|---:|---:|---:|---:|
| C01 | 10 | 20 | 26 | 26 | 21 | 30 | 123 |
| C02 | 11 | 20 | 0 | 40 | 100 | 60 | 220 |
| C03 | 6 | 40 | 40 | 36 | 0 | 0 | 116 |
| C04 | 5 | 20 | 20 | 20 | 40 | 0 | 100 |
| C05 | 2 | 20 | 0 | 20 | 0 | 0 | 40 |
| C06 | 4 | 20 | 4 | 40 | 0 | 0 | 64 |
| C07 | 15 | 20 | 19 | 20 | 0 | 112 | 171 |
| C08 | 6 | 20 | 0 | 0 | 20 | 80 | 120 |
| C09 | 3 | 20 | 0 | 20 | 0 | 13 | 53 |
| C10 | 3 | 20 | 0 | 20 | 0 | 20 | 60 |
| **Tổng** | **65** | 220 | 109 | 242 | 181 | 315 | **1.067** |

[Danh sách nguồn trên GitHub](sources.csv) · [Kết quả kiểm giấy phép](submission/audit/source_licence.csv) · [Bằng chứng 5 fps](submission/audit/frame_alignment.json)

## 2. Báo cáo pre-label · C01

- **Model trong ZIP đầu vào** gồm SAM2.1-B cho vùng, vạch và mép đường, cùng Grounding DINO cho đèn và biển.
- ZIP có **404 track, 1.633 hình**. Đã xác minh 40 hash và loại 6 hình không hợp lệ khỏi phép ghép.
- Bảng tỷ lệ dùng **10 track đầu của C01**. Số bỏ sót tính trên các track bản rà C01 thiếu đối ứng khi so với toàn bộ đề xuất của clip.

| Giữ | Sửa | Xóa khỏi bản rà | Bỏ sót |
|---:|---:|---:|---:|
| 0 (0%) | 3 (30%) | 7 (70%) | 5 track |

| Trạng thái | ID model | ID bản rà | Lớp | IoU cao nhất |
|---|---:|---:|---|---:|
| Sửa | 0 | 0 | drivable | 0,772 |
| Xóa | 1 | — | lane | — |
| Sửa | 2 | 5 | traffic_light | 0,916 |
| Xóa | 3 | — | traffic_light | — |
| Xóa | 4 | — | traffic_light | — |
| Xóa | 5 | — | traffic_light | — |
| Xóa | 6 | — | traffic_sign | — |
| Xóa | 7 | — | traffic_light | — |
| Xóa | 8 | — | traffic_light | — |
| Sửa | 9 | 8 | traffic_sign | 0,914 |

Ba ví dụ bổ sung là **vạch trắng trái**, **vạch trắng phải qua đoạn xe che** và **chân bó vỉa đảo thấp bên trái**. Phép ghép ghi nhận **12 lần đổi ID** trước sửa. [Báo cáo pre-label](submission/prelabel_report.md)

## 3. Báo cáo đối chiếu v0 và v1

**Đầu vào hiện tại** gồm ZIP pre-label và bản rà của một người trên **40 frame** C02/C06. Ghép một-một theo lớp với **IoU ≥ 0,50**. Script đệm polyline 5 px mỗi bên trước khi tính IoU. TP là số cặp khớp, FP là hình chỉ có trong pre-label, FN là hình chỉ có trong bản rà. IoU trung bình tính trên TP.

### Pre-label ↔ bản rà v0

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | IoU TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `drivable` | polygon | 40 | 0 | 0 | 1,000 | 1,000 | 1,000 | 0,845 |
| `lane` | polyline | 0 | 0 | 6 | — | 0,000 | 0,000 | — |
| `road_curb` | polyline | 0 | 20 | 80 | 0,000 | 0,000 | 0,000 | — |
| `traffic_light` | rectangle | 43 | 311 | 57 | 0,121 | 0,430 | 0,189 | 0,700 |
| `traffic_sign` | rectangle | 2 | 73 | 58 | 0,027 | 0,033 | 0,030 | 0,727 |
| **Gộp (micro)** | — | 85 | 404 | 201 | 0,174 | 0,297 | 0,219 | 0,769 |

### Pre-label ↔ bản rà v1

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | IoU TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `drivable` | polygon | 40 | 0 | 0 | 1,000 | 1,000 | 1,000 | 0,845 |
| `lane` | polyline | 0 | 0 | 4 | — | 0,000 | 0,000 | — |
| `road_curb` | polyline | 0 | 20 | 80 | 0,000 | 0,000 | 0,000 | — |
| `traffic_light` | rectangle | 62 | 292 | 38 | 0,175 | 0,620 | 0,273 | 0,729 |
| `traffic_sign` | rectangle | 2 | 73 | 58 | 0,027 | 0,033 | 0,030 | 0,727 |
| **Gộp (micro)** | — | 104 | 385 | 180 | 0,213 | 0,366 | 0,269 | 0,773 |

**F1 gộp tăng 4,97 điểm phần trăm.** Số cặp khớp tăng từ 85 lên 104. IoU trung bình tăng từ **0,769** lên **0,773**.

| Chỉ số bổ sung | v0 | v1 |
|---|---|---|
| ID switch trên cặp frame liền kề đã ghép | 0 / 76 bước | 0 / 95 bước |
| Độ lệch polyline trung bình | Chưa có cặp khớp | Chưa có cặp khớp |
| Cohen’s kappa | Chưa đủ cặp thuộc tính | Chưa đủ cặp thuộc tính |
| Flicker | Chưa đủ bước có thuộc tính | Chưa đủ bước có thuộc tính |

IAA chính thức cần bản gán độc lập của thành viên. Phần **13 điểm F1 theo đề HTML** cần đối chiếu với team-gold nên chưa tính điểm. Hai ca cần reviewer thống nhất là biên box sát bộ đếm giây ở **C02 f01–f20** và điểm dừng vạch mờ ở **C06 f05–f06**.

## 4. Kiểm file theo đề HTML đã gửi

| Hạng mục | Tình trạng | Chi tiết |
|---|---|---|
| `sources.csv` | Có, cần kiểm thêm | Đủ 10 nguồn, đúng cấu trúc cột đã kiểm. C05 chưa rõ tỉnh/quận. Cột `video_file` đang trỏ đến đoạn cắt trong `clips/`, trong khi mẫu cột của đề ghi tên video trong `raw/`. |
| `contact_sheet.jpg`, `frames/` | Đủ trên máy | Có contact sheet đã làm mờ và 200 ảnh theo 10 clip. |
| `guideline_v0.pdf` | Đủ file | Một trang cho 5 lớp đã chọn. |
| `guideline_v1.pdf`, `changelog.md` | Có bản dự thảo | Chờ mã form và kết luận duyệt cho các thay đổi. |
| XML CVAT | Thiếu **6 file** | Thiếu 4 bản gán độc lập, gồm ann2 của C02/C06 ở cả v0 và v1. Thiếu 2 team-gold, mỗi clip overlap một bản. |
| `iaa_report.md` | Có phép thử | Chờ XML gán độc lập để tính IAA chính thức. |
| `prelabel_report.md`, `edge_cases.csv` | Đủ file và số lượng | Có bảng rà 10 track đầu, 3 ví dụ bỏ sót và 12 ca khó kèm bằng chứng. |
| Mã form của lớp | Thiếu bằng chứng | Có 3 bản nháp. Chưa có 3 mã gửi thật và ít nhất 1 lượt coach duyệt. |
| `qc2_sheet.csv`, `decision.md` | Có, đang HOLD | 123 hình tự kiểm, 5 lỗi đã sửa, 6 ca chờ người thứ hai. Memo đủ 5 dòng. |
| `present.pdf` | Đủ 5 slide, còn cập nhật | Chờ số IAA, team-gold và kết quả form để chốt slide. |
| CVAT, Drive và exit ticket | Chưa xác nhận hoàn thành | Trình đọc CVAT 2.81.0 đã kiểm 27 XML cục bộ. Còn chờ phép nhập trên CVAT lớp, nộp đúng Drive nhóm và xác nhận exit ticket cá nhân. |

**Tổng thiếu 6 XML với 2 người gán.** Nếu nhóm có 3 người gán, mỗi người bổ sung phải có bản độc lập cho cả 2 overlap clip ở cả 2 vòng. Khi đó tổng thiếu hiện tại là **10 XML**. Mã form và xác nhận nộp được theo dõi ở các dòng riêng.

## 5. Đối chiếu repo mẫu nhóm 57

Repo mẫu có **10 file nội dung trong `submission/`**, thêm 2 file giữ thư mục. Đã có guideline v0, metadata, báo cáo và XML pre-label, file phân clip, ba XML gán độc lập v0 và báo cáo IAA v0 của một overlap clip. Thư mục v1 đang chỉ có file giữ chỗ. XML gold nằm trong phần pre-label của clip khác.

`SUBMISSION.md` của họ dùng pool do coach phân, clip **50 frame** và một overlap clip. Đề HTML bạn gửi dùng **10 × 20 frame**, hai overlap clip và nộp bộ dữ liệu qua Drive. Bố cục report ở trên theo cách họ trình bày bảng pre-label và chỉ số từng lớp. Danh sách thiếu ở mục 4 theo đề HTML của bạn. [Mẫu pre-label](https://github.com/kminhphu/K5-L2-DAY20-Nhom57-SVM/blob/833689417126ef6c2fd8d04acf3f9029300a3e48/submission/prelabel_report.md) · [Mẫu IAA v0](https://github.com/kminhphu/K5-L2-DAY20-Nhom57-SVM/blob/833689417126ef6c2fd8d04acf3f9029300a3e48/submission/iaa_v0.md) · [Checklist repo mẫu](https://github.com/kminhphu/K5-L2-DAY20-Nhom57-SVM/blob/833689417126ef6c2fd8d04acf3f9029300a3e48/SUBMISSION.md)

Nếu coach yêu cầu thêm đúng bộ tên file của repo mẫu, trên máy chưa có bốn tên **`session.md`**, **`TEAM.md`**, **`clip_metadata.csv`** và **`gold_report.md`**. Hiện `sources.csv` đã giữ phần lớn thông tin nguồn thay cho `clip_metadata.csv`. Bộ XML pre-label và bản rà nằm trong các thư mục tương ứng của gói. Mã CR chính thức và exit ticket vẫn cần theo kênh lớp.

Kết quả trên lấy từ bộ dữ liệu nội bộ của lớp. GitHub lưu các báo cáo, thống kê và bằng chứng kiểm đã chốt. [Memo quyết định](submission/decision.md) · [Kiểm XML CVAT](submission/audit/cvat_parser.json)
