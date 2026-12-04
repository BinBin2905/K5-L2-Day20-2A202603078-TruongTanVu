# Thông tin phiên thực hành Day 20

- Ngày thực hiện: 04/12/2026
- Mã phiên do coach cấp: Không áp dụng — nhóm tự tìm và chọn clip, không sử dụng mã phiên do coach cấp.
- Mã nhóm: 033+066
- Nguồn phân công: Nhóm tự chọn 10 clip từ sources.csv và thống nhất phân công nội bộ.

## Dữ liệu thực hành

- Tổng số clip: 10.
- Thời lượng mỗi clip: 4 giây.
- Tốc độ trích frame: 5 fps.
- Số frame mỗi clip: 20.
- Tổng số frame: 200.
- Kích thước frame: 1280 × 720.
- Thông tin nguồn và mốc cắt: [sources.csv](../sources.csv).

## Phân loại clip

- Clip overlap: C02, C06.
- Clip riêng: C01, C03, C04, C05, C07, C08, C09, C10.
- Phân công thành viên: xem [TEAM.md](../TEAM.md).

## Phạm vi gán nhãn

Gồm 5 lớp: drivable, lane, road_curb, traffic_light,
traffic_sign.

Định dạng xuất: CVAT for video 1.1.

---

# Phần bổ sung 05/12 · dòng thời gian, kiểm số và retro

Người ghi: Trương Tuấn Vũ (2A202603078) — vai tổng hợp IAA và gold report.
Mọi số liệu dưới đây kiểm lại được bằng `python script/consistency_check.py`.

## 1. Dòng thời gian và lệch so với kế hoạch

| Mốc | Kế hoạch | Đã làm | Lệch |
|---|---|---|---|
| 09:30–09:40 | Kickoff, chia vai, mở CVAT | ✅ phân công ở [TEAM.md](../TEAM.md); CVAT 2.81.0, parser đã kiểm offline (`audit/cvat_parser.json`) | — |
| 09:40–10:00 | Task 1 guideline v0 + 3 frame pilot | ✅ `guideline_v0.pdf`; ca mơ hồ ghi vào `edge_cases.csv` | — |
| 10:00–10:20 | Task 2 pre-label + accept/edit/delete | ✅ SAM2.1-B + Grounding DINO, 404 track; rà 10 track đầu C01 | **mẫu lệch**: chỉ 10 track đầu → xem mục 3 |
| 10:20–10:55 | Task 3 Round 1 độc lập | ✅ 5 người gán clip riêng; C02 (Tùng, Phát) và C06 (Huy, Vũ) gán độc lập | audit mới ghi nhận 10 tệp **ann1**; bản của người thứ hai chưa vào `audit/cvat_parser.json` |
| 10:55–11:15 | Task 4 IAA v0 | ⚠️ mới có phép thử **pre-label ↔ bản rà** (F1 gộp 0,219) | IAA hai người cần XML ann2 + gold |
| 11:25–11:45 | Task 5 triage + form | ✅ 12 ca (`edge_cases.csv`), 9 form (`change_requests.csv`) | **chưa có mã form và chưa có `coach_note`** |
| 11:45–12:10 | Task 6 Round 2 + QA + quyết định | ✅ 123 nhãn tự kiểm, 5 lỗi đã sửa, 6 ca chờ người thứ hai → **HOLD** | team-gold chưa có trong audit |
| 12:10–12:20 | Task 7 present | ✅ `present.pdf` (5 slide) | các ô ⏳ chờ số IAA |
| 12:50–13:00 | Nộp + exit ticket + retro | ✅ mục 4–5 dưới đây | nộp Drive: chờ xác nhận |

## 2. Mâu thuẫn cần chốt với coach trước khi nộp

[TEAM.md](../TEAM.md) mục 5 ghi *"Đã hoàn thành toàn bộ nhiệm vụ theo phân công: … chốt team-gold"*,
nhưng bằng chứng trong repo **chưa cho thấy điều đó**:

| Tuyên bố | Bằng chứng trong repo | Trạng thái |
|---|---|---|
| 10 clip, 200 frame, 5 fps, 1280×720 | `audit/frame_alignment.json` — 200/200 mốc đúng, SHA-256 khớp ảnh trên đĩa | ✅ khớp |
| 10 nguồn CC BY | `audit/source_licence.csv` — 10/10 `verified_cc_by` | ✅ khớp |
| Pre-label 404 track | `audit/cvat_parser.json` — 404 track / **1.627** hình hợp lệ | ✅ khớp (1.633 là hình thô trước khi loại 6 hình lỗi) |
| Bản gán 65 track / 1.067 hình | `audit/cvat_parser.json` — 10 tệp `cvat_export/*_ann1.xml` | ✅ khớp, **nhưng chỉ có ann1** |
| "gán độc lập clip overlap" | cần `ann2` của C02 và C06 | ⚠️ **không có trong audit** |
| "chốt team-gold" | cần `day20_c02_gold.xml`, `day20_c06_gold.xml` | ⚠️ **không có trong audit** |

→ `report.md` mục 4 và [`SUBMISSION.md`](SUBMISSION.md) ghi **thiếu 6 XML** — đó là trạng thái
**theo bằng chứng đã commit**, không theo trí nhớ nhóm. Nếu XML ann2 + gold đã tồn tại ở máy
thành viên thì **chưa nộp vào repo/Drive**: 68/100 điểm đang bị chặn ở đó.

## 3. Ba phát hiện số liệu đáng kể nhất

1. **Pre-label không giữ nguyên được track nào** — trên **toàn bộ 404 track**:
   **0 accept · 44 edit (10,9%) · 360 delete (89,1%)**; bản rà có **21/65 track (32,3%)** bị model bỏ sót.
   Bảng "10 track đầu C01" (0/3/7) từng khiến nhóm đánh giá lạc quan: nhóm 313 track còn lại
   chỉ có 5% edit. Chi tiết: [`prelabel_acceptance_summary.md`](prelabel_acceptance_summary.md).
2. **`lane` và `road_curb` gần như không có gợi ý:** cả gói chỉ 4 và 3 track model, trong khi bản rà
   chứa 109 và 242 hình → toàn bộ phần việc nét mảnh là vẽ tay.
3. **77% track bị xoá sống ≤ 2 frame** (median span nhóm xoá = 1,0 frame; nhóm edit = 17,5 frame)
   → lỗi ghép ID theo IoU từng frame, sửa bằng lọc span < 3 frame (**CR-08**), giảm 360 lượt xoá
   tay còn ~84.

Ngoài ra **CR-09**: ngưỡng "IoU ≥ 0,5" áp cho polyline khiến `lane`/`road_curb` luôn F1 = 0,000
dù hai bên có thể vẽ cùng một đường — thước đo sai đang phá tín hiệu cần dùng để sửa quy tắc.

## 4. Exit ticket (3 câu, tự chấm)

**Câu 1 — F1 của B so với A.** precision = 12/16 = 0,75 · recall = 12/20 = 0,60 ·
F1 = 2·0,75·0,60/(0,75+0,60) = **0,67**.
Bẫy đã tránh: 0,75 (mới là precision), 0,68 (trung bình cộng, không phải trung bình điều hoà),
0,33 (12/36, nhầm mẫu số). Kiểm bằng máy: `script/pipeline_check.py` có assertion đúng case này → PASS.

**Câu 2 — flicker của chuỗi đỏ,đỏ,đỏ,xanh,đỏ,xanh,xanh,xanh.**
3 lần đổi thuộc tính, chỉ lần ở f4 khớp thay đổi thật → **2 flicker**.
Bẫy đã tránh: 3 (đếm cả lần đổi thật), 1 (đếm thay đổi thật), 0 (coi mọi đổi là đúng).

**Câu 3 — mục bắt buộc của form đề xuất.** **A, B, C, E.**
Loại D (tên người làm sai nhiều nhất): form sửa **quy tắc**, không phân định lỗi người.

## 5. Retro (3 câu)

1. **Chỉ số bất ngờ nhất:** `mean_iou` của các cặp `traffic_sign` đã ghép là **0,851** — cao nhất
   trong 5 lớp — nhưng F1 của lớp này chỉ **0,030**. Chất lượng *cặp* và chất lượng *danh sách* là
   hai chuyện khác nhau: model vẽ rất sát khi vẽ đúng chỗ, nhưng vẽ ở nhiều chỗ không phải biển.
   Điều này đổi luôn cách trình bày slide 1 của [`present.pdf`](present.pdf).
2. **Quy tắc đổi nhiều nhất giữa v0 và v1:** nhóm quy tắc về **`traffic_light`** — bị sửa hai lần
   (CR-03 box theo vỏ + bộ đếm giây, CR-06 loại đèn phương tiện) và kéo theo CR-08. Lý do: đây là
   lớp model sinh nhiều track nhất (213/404) nên mọi sai sót đều lộ ra bằng số.
3. **Nếu có thêm 1 giờ:** (a) đưa 6 XML (ann2 C02/C06 ở v0+v1 và 2 team-gold) vào `submission/cvat_export/`
   rồi chạy `iaa_video.py` + `gold_compare.py` để mở 13 + 25 điểm đang bị chặn;
   (b) tính lại `lane`/`road_curb` bằng thước độ lệch px theo CR-09, vì hai lớp này đang bị điểm 0 oan;
   (c) gửi 9 form và lấy mã, vì chưa dòng nào có `coach_note`.

## 6. Việc treo lại sau buổi

| # | Việc | Ai | Chặn điểm nào |
|---|---|---|---|
| 1 | Nộp 9 form qua Google Form lớp, ghi mã vào `change_requests.csv` | Đặng Minh Huy | 15 điểm "Edge case và form" |
| 2 | Đưa XML ann2 của C02/C06 (v0 + v1) vào `submission/cvat_export/` | Hà Thanh Tùng, Võ Nguyễn Thành Phát, Đặng Minh Huy, Trương Tuấn Vũ | 13 điểm "Đo đồng thuận" |
| 3 | Đưa 2 team-gold vào repo, chạy `gold_compare.py` | Phạm Trọng Hiện | 25 điểm "Kết quả nhãn" |
| 4 | Chấm QC per-shape bởi người không gán nhãn đó | Phạm Trọng Hiện + Võ Nguyễn Thành Phát | 15 điểm "QA và quyết định" |
| 5 | Xác nhận đã nộp đúng Drive nhóm | Hà Thanh Tùng | 10 điểm nộp bài |
