# Guideline v0 · Trương Tấn Vũ · Road v2.0 · 04/12/2026

## 1. Lớp cốt lõi và lý do

| Lớp | Kiểu | Thuộc tính cần đối chiếu task | Vì sao chọn |
|---|---|---|---|
| drivable | Polygon | occluded; loại vùng nếu task có | C05 hẻm không vạch cần phân biệt đường với vùng bên cạnh. |
| lane | Polyline | occluded; màu, kiểu vạch theo task | C03–C04 vạch rõ, C06 vạch mờ phù hợp kiểm tính nhất quán. |
| road_curb | Polyline | occluded | Bổ sung ranh giới mặt đường khi vạch không rõ. |
| traffic_light | Rectangle | color, occluded | C01–C02 có giao lộ điều khiển bằng đèn. |
| traffic_sign | Rectangle | nhóm biển, occluded | C07–C08 có nhiều biển, cần tách từng tấm. |

Chỉ gán phần tử đường. Bỏ xe/người, giờ/tốc độ/GPS/logo in đè, nắp capo, vết bẩn, bóng và phản chiếu. Không gán crosswalk, stop_line, road_arrow, road_text thành lane. Polygon không tự cắt; polyline theo tâm vạch hoặc chân bó vỉa; box ôm vỏ đèn/tấm biển, bỏ cột.

## 2. Năm quy tắc quan trọng nhất cho video

1. **R-TRK-01 · Giữ ID:** khi cùng phần tử còn nhận diện được qua các frame, giữ 1 ID; tiêu chí: 0 lần đổi ID không có căn cứ.
2. **R-AMB-01 · Bị che:** giữ ID khi hai đầu và bối cảnh đủ xác nhận cùng phần tử; bật occluded trong khoảng che. Khi mất căn cứ, ghi ca cần duyệt; không nối hình tùy ý.
3. **R-TRK-02 · Kết thúc:** khi phần tử ra hẳn khung, đặt outside ở frame đầu không còn thấy; khi vẫn thấy một phần, giữ hình trong biên ảnh.
4. **R-TRK-03 · Track mới:** bắt đầu ở frame đầu đủ căn cứ; nếu phần tử hiện lại nhưng không chắc cùng vật, mở ID mới và ghi lý do vào log.
5. **R-LIGHT-01 · Thuộc tính:** đổi color tại frame nhìn thấy trạng thái thực sự đổi; khi chói/mờ/che làm không đọc được, dùng giá trị chưa xác định đúng schema; tiêu chí: 0 flicker không có thay đổi thực.

Ví dụ tham chiếu từ mẫu: C01 f00, D1/L1/L2/C1/C2 được ghi occluded; T1 được ghi green. Ví dụ âm để kiểm: nối tiếp L1 qua vùng xe che khi thiếu căn cứ; box T1 lấy cả cột. Đây là tình huống cần tránh, không phải lỗi đã đo. Ví dụ dương/âm theo chuỗi cho từng quy tắc chưa được kiểm vì mới có mẫu 1 frame. Nguồn nội bộ: `guideline-day 20.md` §§2–6, phiên bản v0; số mục tương ứng trong Road v2.0 chưa có để trích chính xác.

## 3. Ca chưa rõ

C01 f00: biên xa D1, đoạn L1/L2 bị che, mép phải C2 và nhóm biển S1/S2; xem EC-01…05. Schema color/group trong mẫu là minh họa; phải đối chiếu cấu hình Road v2.0 trước khi dùng chính thức.

## Bằng chứng đo bổ sung

Kiểm toàn bộ 10 XML: drivable 563, lane 863, road_curb 567, traffic_light 538, traffic_sign 507 hình. Cả 5 lớp đã có đầu ra model; số hình không chứng minh nhãn đúng. 538/538 đèn thiếu color, 507/507 biển thiếu group và 3.038/3.038 track đơn frame là ba điểm cần rà theo quy tắc thuộc tính và ID. Nguồn: evidence_summary.json. Phần này là phụ lục bằng chứng, tách khỏi bản guideline một trang khi xuất PDF.

## Cách đọc số liệu track

3.038 là số ID xuất ra theo từng clip, không phải số đối tượng vật lý. Hiện 0/3.038 track kéo dài từ 2 frame trở lên; độ dài trung bình 1 frame, tổng 3.038 track-frame. Báo cáo theo track phải kiểm nối ID, che khuất, vòng đời và flicker; chưa có căn cứ tính ID switch hoặc kết luận chất lượng tracking. Xem evidence_report.md, mục “Đơn vị track và tính liên tục”.
