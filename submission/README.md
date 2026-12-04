# Bộ report Day 20 · Trương Tấn Vũ · 2A202603078

Ngày lập: 04/12/2026. Phạm vi: báo cáo văn bản và bảng CSV theo template; không kèm clip, frame, ảnh hoặc file nhãn.

## Căn cứ

Đối chiếu `templates/`, `Lab_Day_20.html`, `sources.csv`, `guideline-day 20.md`, `run.json`, `review.csv`, `sample_labels/C01_001/annotations.json` và README mẫu gán. Kiểm đếm thư mục cục bộ: 10 clip × 20 JPG = 200 frame. Hai overlap clip theo sources.csv là C02 và C06 (40 frame). Thông tin cảnh và giấy phép được dẫn lại từ sources.csv, chưa xác minh lại trang nguồn.

## Trạng thái báo cáo

- `guideline_v0.md`: nội dung theo bố cục template, rút gọn guideline hiện có; chưa xuất PDF và chưa đối chiếu schema Road v2.0 đầy đủ.
- `guideline_v1.md`, `changelog.md`, `cr_form.csv`: chưa có CR được duyệt; v1 chưa có hiệu lực. Các CR là bản soạn đề xuất nội bộ, chưa gửi Coach.
- `edge_cases.csv`: 5 ca lấy từ ghi chú của bản gán thử, chưa phải bất đồng quan sát giữa hai annotator.
- `prelabel_report.md`, `iaa_report.md`, `qc2_sheet.csv`, `gold_report.md`, `decision.md`: trình bày phần đã biết và phần chưa đo; không dùng số liệu giả.
- `clip_metadata.csv`: chuyển thông tin nguồn sang đúng cột template; quyền riêng tư chưa kiểm.
- `exit_ticket_retro.md`: trả lời theo tình trạng hồ sơ; đề xuất cho vòng tiếp theo chưa phải sự kiện đã diễn ra.

“Chưa đo” hoặc “chưa kiểm” không đồng nghĩa bằng 0. HOLD trong memo là trạng thái hồ sơ, chưa phải kết luận nghiệm thu QC: cỡ mẫu QC chưa đủ 60 nhãn. Không thể tuyên bố Release từ các dữ liệu hiện có. Việc miễn nộp clip/frame theo yêu cầu hiện tại không thay thế các phép đo mà rubric có thể vẫn yêu cầu.

Quy ước: frame f00 tương ứng ảnh *_001.jpg. Không khẳng định kiểm video theo thời gian chỉ từ một ảnh mẫu. Không đính kèm ảnh nên không phát sinh ảnh chia sẻ cần làm mờ trong bộ report này.

## Bằng chứng đo bổ sung

Đã đo thêm trên toàn bộ 200 ảnh và 10 XML, lưu trong evidence_report.md cùng evidence_*.csv/json. 200/200 ảnh 1280×720, 0 ảnh trùng hoàn toàn, 3.038 hình/track đơn frame; 538 box đèn thiếu color, 507 box biển thiếu group. qc2_sheet.csv có 60 bản ghi kiểm cấu trúc tự động có chủ đích, không phải 60 nhãn QC thị giác; trạng thái hồ sơ vẫn Hold. Không kèm ảnh/clip. Các script và hash giúp truy vết số liệu, không thay phê duyệt hoặc đo IAA.

## Cách đọc số liệu track

3.038 là số ID xuất ra theo từng clip, không phải số đối tượng vật lý. Hiện 0/3.038 track kéo dài từ 2 frame trở lên; độ dài trung bình 1 frame, tổng 3.038 track-frame. Báo cáo theo track phải kiểm nối ID, che khuất, vòng đời và flicker; chưa có căn cứ tính ID switch hoặc kết luận chất lượng tracking. Xem evidence_report.md, mục “Đơn vị track và tính liên tục”.
