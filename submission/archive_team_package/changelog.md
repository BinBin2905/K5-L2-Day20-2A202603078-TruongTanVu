# Changelog guideline v0 → v1

Mỗi dòng trỏ đúng một form trong [`change_requests.csv`](../change_requests.csv).
Không có thay đổi nào đi đường miệng (quy tắc buổi, mục Kickoff).

| # | Vị trí v0 | v0 nói gì | v1 nói gì | Form | Loại | Bằng chứng | Ảnh hưởng tới nhãn đã gán | Trạng thái coach |
|---|---|---|---|---|---|---|---|---|
| 1 | §3 quy tắc 3 | "chỉ nối qua khoảng che nếu hai phần cùng thuộc một phần tử và hướng nối rõ" — không có ngưỡng | Nối được khi **≤ 4 frame** ∧ hai đầu cùng phần tử ∧ không vật chắn toàn dải; vượt → cắt track + mở track mới | CR-01 | NEW | EC02 (C06 f05–f06), EC10 (C01 f01–f13) | `lane` 109 hình + `road_curb` 242 hình trong bản rà | `Da_gui_Chua_co_ma` |
| 2 | §4 `lane`, `drivable` | Danh sách loại trừ chỉ có "vạch qua đường, vạch dừng, mũi tên, chữ sơn" | Thêm: sọc **vuông góc** hướng đi (gờ giảm tốc) **không gán**; đảo zebra **ngoài** `drivable` | CR-02 | NEW | EC03, EC04 (C07 f06–f12), EC11 (C01 f01–f06) | C07 19 hình `lane`; 10 track `drivable` phải sửa biên | `Da_gui_Chua_co_ma` |
| 3 | §4 `traffic_light` | "nhiều bóng trong cùng một vỏ → một box" | Box theo **VỎ**; quả đèn treo rời = box riêng + ID riêng; **bộ đếm giây = vỏ riêng** | CR-03 | NEW | EC01 (C02 f01–f20), EC05 (C08 f08–f14) | `traffic_light` 181 hình bản rà; 213 track model | `Da_gui_Chua_co_ma` |
| 4 | §4 `traffic_sign` | "bỏ bảng quảng cáo, màn hình, phản chiếu" | Ba dấu hiệu **đồng thời**; không chắc → `group = other` + ghi ca chờ reviewer | CR-04 | CLARIFY | EC06 (C08 f10) | `traffic_sign` 315 hình bản rà; 153/174 track model bị xoá | `Da_gui_Chua_co_ma` |
| 5 | §3 `lane` | "với vạch mờ, dựa vệt sơn còn thấy và frame kề" | Thêm: không có gợi ý đạt ngưỡng (mean IoU ≥ 0,40) thì **vẽ mới, không chờ** | CR-05 | NEW | EC09, EC10; `prelabel_acceptance.csv` (lane 4 track, road_curb 3 track) | 351 hình `lane`+`road_curb` không có khởi đầu | `Da_gui_Chua_co_ma` |
| 6 | §1 phạm vi, §4 `traffic_light` | "xe và người ngoài phạm vi" | Ba dấu hiệu phân biệt đèn phương tiện: trong khối xe + di cùng khối + cao < 1/8 ảnh | CR-06 | CLARIFY | EC07 (C09 f01–f20) | 203/213 track `traffic_light` bị xoá (95,3%) | `Da_gui_Chua_co_ma` |
| 7 | §1 phạm vi, §4 `traffic_sign` | "bỏ qua vạch qua đường…"; "dùng thuộc tính cắt mép **nếu task có cấu hình**" | `crosswalk` không gán và **không tính thiếu nhãn**; project **không có** trường cắt mép → ghi chờ reviewer, không tự thêm thuộc tính | CR-07 | CLARIFY | EC12 (C01 f01–f20); [`cvat_labels.json`](../cvat_labels.json) chỉ có `group` | Toàn bộ biển sát mép ở C01, C06, C08 | `Da_gui_Chua_co_ma` |
| 8 | §3 quy tắc 5 (pre-label) | Không có quy tắc tiền xử lý | Lọc mọi track có **span < 3 frame** trước khi giao pre-label; báo cáo tỉ lệ trên tập đã lọc | CR-08 | NEW | `prelabel_acceptance.csv`: 276/360 track bị xoá có span ≤ 2 frame | 360 lượt xoá tay → ~84 | `Da_gui_Chua_co_ma` |
| 9 | §Task 4 (thước đo) | "Khớp hai nhãn khi IoU ≥ 0,5" áp cho mọi kiểu hình | `lane`/`road_curb` ghớp bằng **độ lệch trung bình theo hàng ảnh ≤ 10 px**; box/polygon giữ IoU ≥ 0,5 | CR-09 | CLARIFY | `iaa_report.md` §2: `road_curb` TP 0 / FP 20 / FN 80, `lane` TP 0 | Toàn bộ bảng IAA và điểm F1 của hai lớp polyline | `Da_gui_Chua_co_ma` |

## Không đổi có chủ đích

| Mục | Lý do không đổi |
|---|---|
| Danh sách **5 lớp cốt lõi** | C01/C02 có `crosswalk` rõ nhưng phạm vi do Road v2.0 mục 1 quy định, không do gói clip. Đổi thành quy tắc sẽ xung đột guideline chung của lớp. |
| Cách xác định `position` L1/R1 | Vẫn đếm từ trục làn đang đi ra ngoài. Đổi sang "trái/phải tuyệt đối" sẽ phải gán lại toàn bộ `lane` của C03–C06. |
| Ngưỡng IoU khớp 0,50 trong báo cáo F1 | Đang so với bản rà một người; nâng ngưỡng khi chưa có team-gold sẽ làm mất khả năng so sánh giữa v0 và v1. |

## Việc còn treo

1. Coach Approve/Reject từng CR → cập nhật cột `status` + `coach_note` ở đây và trong `change_requests.csv`.
2. Ca được duyệt chuyển sang **Edge Case Registry chung** của lớp (chỉ coach thêm dòng).
3. Sau khi có team-gold: tính lại F1 theo công thức mục 8 của đề HTML (xem [`gold_report.md`](gold_report.md)).
