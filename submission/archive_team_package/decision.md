# Memo quyết định

**Nhóm:** 033+066 · **Guideline:** v1 dự thảo (9 form chờ coach) · **Ngày:** 05/12/2026

1. **Bản rà** · Guideline v1 dự thảo · 04–05/12/2026 · 10 clip CC BY (xác minh `verified_cc_by`
   10/10, [`audit/source_licence.csv`](../audit/source_licence.csv)) và 200 frame
   ([`audit/frame_alignment.json`](../audit/frame_alignment.json): 200/200 mốc 0,2 s đúng, SHA-256 khớp ảnh trên đĩa).
2. **QC tự kiểm** · 123 nhãn từ 24 frame clip riêng · 5 lỗi đã sửa · 0 lỗi nặng xác nhận trong mẫu ·
   0 lỗi chính còn mở (0,00%) · 0 lỗi nhẹ · **6 nhãn cần người thứ hai rà** · 7 track đèn đã xem đủ
   chuỗi · 3 dòng kiểm dữ liệu. Chi tiết: [`qc2_sheet.csv`](qc2_sheet.csv) · mã lỗi: [`qc2_codes.md`](../qc2_codes.md).
3. **Đồng thuận** · IAA v0/v1 giữa hai annotator và F1 so team-gold **đang chờ** (thiếu 6 XML:
   ann2 của C02/C06 ở v0 và v1, cùng 2 team-gold — [`gold_report.md`](gold_report.md)).
   Phép so pre-label ↔ bản rà ghi trong [`iaa_report.md`](iaa_report.md):
   **F1 gộp 0,219 → 0,269 (+4,97 điểm phần trăm)**, IoU TB 0,769 → 0,773.
   Pre-label toàn gói: **0 accept / 44 edit / 360 delete trên 404 track (89,1% bị xoá)**,
   21/65 track bản rà bị bỏ sót ([`prelabel_acceptance_summary.md`](../prelabel_acceptance_summary.md)).
4. **Quyết định HOLD** · Mẫu đủ số lượng nhưng còn ca cần rà; hai overlap clip đang chờ bản gán
   độc lập thứ hai, team-gold và phản hồi form. Cụ thể: (a) mẫu QC do chính người gán tự kiểm,
   6 nhãn còn `cho_reviewer`; (b) chưa có team-gold nên chưa kiểm được 25 điểm "Kết quả nhãn";
   (c) 9/9 form đề xuất còn `Da_gui_Chua_co_ma` — theo quy tắc buổi, ca mơ hồ chưa được duyệt thì
   lô chưa Release. Áp quy tắc bằng máy cũng ra Hold.
5. **Rủi ro còn lại** · Biên đường bị che (C04, C05, C09), vạch mờ (C06) và quyền truy cập dữ liệu
   trong lịch sử GitHub cần xác nhận trước khi nộp qua Drive lớp. Thêm ba rủi ro đo được kỳ này:
   (i) **thước IoU cho polyline sai** — `lane`/`road_curb` luôn F1 = 0,000, CR-09 chưa duyệt nên
   chưa hiệu chỉnh được điểm; (ii) pre-label **gần như vô dụng với lớp nét** (4 track lane +
   3 track road_curb trên cả gói) nên Round 2 vẫn phải vẽ tay 351 hình — giữ nguyên pre-label sẽ
   tạo **đồng thuận cao giả**; (iii) `clips/` và `frames/` đã chuyển sang `.gitignore`, người nhận
   gói muốn chạy lại pipeline phải lấy dữ liệu qua Drive lớp.

## Điều kiện đổi Hold → Release

| # | Điều kiện | Nơi cập nhật / lệnh |
|---|---|---|
| 1 | Coach Approve ≥ 1 form, ghi mã form | `change_requests.csv` cột `status` + `coach_note`; `changelog.md` |
| 2 | ann2 gán độc lập C02 + C06 (v0 và v1) | export vào `cvat_export/` |
| 3 | 2 team-gold sau adjudicate | `python script/make_team_gold.py --clip C02 …` rồi chốt `audit/disputed_c02.csv` |
| 4 | QC per-shape, người kiểm ≠ người gán, ≥ 60 nhãn | `python script/make_qc_sample.py --source <thu_muc_xml>` |
| 5 | Chấm lại F1 theo gold (và theo CR-09 nếu được duyệt) | `python script/gold_compare.py gold.xml ann1.xml ann2.xml --qc qc2_sheet.csv` |
