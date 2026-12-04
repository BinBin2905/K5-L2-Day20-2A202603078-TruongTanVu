# Guideline v1 · Chưa ban hành

Ngày soạn hồ sơ: 04/12/2026. Quy tắc hiện hành vẫn là v0. Chưa có bằng chứng CR được Coach duyệt nên chưa có thay đổi có hiệu lực.

Ba đề xuất CR-VU-01…03 nằm trong cr_form.csv, tập trung vào biên đường bị che, nối vạch và phân nhóm biển nhỏ. Chỉ sau khi được duyệt mới đưa nội dung vào guideline v1, ghi mã CR trong changelog, sửa các nhãn bị ảnh hưởng trên C02/C06 và đo lại trên cùng mẫu.

Không ghi nhận tăng F1, kappa hoặc giảm ID switch khi chưa có hai vòng gán độc lập.

## Bằng chứng đo bổ sung

Có 3.038 track đơn frame và 1.045 box đèn/biển thiếu thuộc tính đích trong XML hiện có. Các số này bổ sung căn cứ ưu tiên kiểm track và thuộc tính; không phải bằng chứng CR được duyệt hoặc v1 đã cải thiện chất lượng. Số CR có bằng chứng được duyệt vẫn là 0. Nguồn: evidence_summary.json; cr_form.csv.

## Cách đọc số liệu track

3.038 là số ID xuất ra theo từng clip, không phải số đối tượng vật lý. Hiện 0/3.038 track kéo dài từ 2 frame trở lên; độ dài trung bình 1 frame, tổng 3.038 track-frame. Báo cáo theo track phải kiểm nối ID, che khuất, vòng đời và flicker; chưa có căn cứ tính ID switch hoặc kết luận chất lượng tracking. Xem evidence_report.md, mục “Đơn vị track và tính liên tục”.
