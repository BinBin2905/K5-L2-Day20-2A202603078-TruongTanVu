# Exit ticket và retro · Day 20

Người lập: Trương Tấn Vũ · 2A202603078 · 04/12/2026. Tài khoản GitHub và mã nhóm: chưa cung cấp. Nội dung theo template trong repo, chưa điền form lớp.

## Tự chấm (7 điểm)

1. **Chỉ số thay đổi rõ nhất:** chưa xác định. F1/kappa v0 và v1 đều chưa đo vì chưa có hai bộ nhãn độc lập trên C02/C06. Không thể coi chất lượng của pre-label là mức đồng thuận của con người.
2. **Ca cần ưu tiên xử lý:** R-AMB-01, EC-02 tại C01 f00, L1 bị xe che; cần xác nhận khi nào đủ bằng chứng nối vạch. CR-VU-02 là bản đề xuất làm rõ, chưa gửi hoặc được duyệt. Chưa có thống kê để xếp đây là ca khó nhất của nhóm.
3. **Quyết định:** Hold ở cấp hồ sơ. Có 10 clip/200 frame trong thư mục, nhưng mẫu QC chính thức mới 0/60 nhãn, 0 team-gold có bằng chứng được duyệt và chưa đo IAA; chưa đủ căn cứ Release.

## Retro nhóm (3 điểm)

Chưa có biên bản làm việc nhóm; các câu dưới là nhận xét và đề xuất từ hồ sơ, cần nhóm xác nhận nếu dùng làm retro chung.

1. **Bước nên giữ:** ghi nguồn và mốc cắt cho từng clip. sources.csv có 10 dòng giúp truy vết C02/C06 và tách 40 frame overlap khỏi 160 frame riêng.
2. **Điểm có thể gây mất thời gian:** phân biệt nhãn nháp với nhãn đã kiểm. review.csv có 1.135 dòng yêu cầu rà nhưng không có kết quả giữ/sửa/xóa, nên chưa thể dùng để tính tỷ lệ lỗi; đây là khoảng trống hồ sơ, không phải thống kê thời gian hay bất đồng đã đo.
3. **Lần sau thay đổi:** lưu bản nhãn độc lập trước khi thống nhất, lưu kết quả rà từng track và xác định người duyệt CR. Đề xuất Trương Tấn Vũ tổng hợp report; các vai annotator/reviewer/guideline owner và việc đổi vai cần nhóm phân công, chưa xác nhận đã thực hiện.

## Bằng chứng đo bổ sung

Có 3.038 hình trong XML; 3.038/3.038 track đơn frame, 538/538 đèn thiếu color và 507/507 biển thiếu group. Những số này cho thấy công việc cần hoàn thiện trước khi đo đồng thuận; không thể nói chỉ số nào cải thiện vì số cặp kết quả IAA v0/v1 đủ điều kiện hiện là 0. Kiểm dữ liệu đã đạt 200/200 ảnh 1280×720 và 0 ảnh trùng hoàn toàn, nhưng kiểm thị giác vẫn chưa triển khai. Nguồn: evidence_report.md.

## Cách đọc số liệu track

3.038 là số ID xuất ra theo từng clip, không phải số đối tượng vật lý. Hiện 0/3.038 track kéo dài từ 2 frame trở lên; độ dài trung bình 1 frame, tổng 3.038 track-frame. Báo cáo theo track phải kiểm nối ID, che khuất, vòng đời và flicker; chưa có căn cứ tính ID switch hoặc kết luận chất lượng tracking. Xem evidence_report.md, mục “Đơn vị track và tính liên tục”.
