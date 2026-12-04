# Report Day 20 · Gán nhãn phần tử đường

**Trạng thái HOLD · Cập nhật 05/12/2026 (lần 4).** Hồ sơ đã nạp **hai gói zip** mà nhóm đưa vào
`submission/` và tách thành **ba dòng dữ liệu riêng biệt** (mục 0.5). Kiểm tự động hiện tại:
**35 PASS · 5 WARN · 0 FAIL** (`consistency_check.py`) và **37 OK · 0 FAIL** (`audit_numbers.py`),
kèm danh sách **24 tệp được dẫn chứng nhưng chưa có trong repo**.

## 0.5 Cập nhật 05/12 (lần 3) — nạp `submission.zip` + `3_reports_da_doi_ten.zip`

Hai tệp zip giờ là một phần của gói nộp ([`submission/submission.zip`](submission/submission.zip),
[`submission/3_reports_da_doi_ten.zip`](submission/3_reports_da_doi_ten.zip)); nội dung đã được
giải ngân vào `submission/`, ba bản bị thay giữ ở [`submission/archive_team_package/`](submission/archive_team_package).

**Hệ quả quan trọng nhất: hồ sơ đang chứa ba corpus khác nhau, và số liệu không được trộn.**

| Dòng | Corpus | Frame/clip | Model pre-label | Số then chốt |
|---|---|---:|---|---|
| **A** | pool coach: `clip_052/084/086/174/198/224/406` (nhóm 209) | **50** | YOLOE-26s-seg (ByteTrack) | IAA v0 **0,98 / 0,89 / 0,87** → v1 **1,00**; QC 66 nhãn: 0 nặng, 3 nhẹ, 1 chờ → **Hold**; có team-gold `209_clip_086` |
| **B** | YouTube `C01–C10` (`sources.csv`) | **20** | Mask2Former Swin-L (Mapillary, `run.json`) | **3.038 track = 3.038 hình**, **100% track đơn frame**, 538/538 đèn thiếu `color`, 507/507 biển thiếu `group`, 0 `occluded`, QC thị giác **0/60** |
| **C** | audit đã commit (`cvat_export/*_ann1.xml`) | 20 | SAM2.1-B + Grounding DINO | 65 track / 1.067 hình; pre-label 404 track (1.633 thô → 1.627 hợp lệ) |

Bốn điểm phải chốt với coach vì **tuyên bố và bằng chứng chưa khớp** — chi tiết ở
[`submission/SUBMISSION.md`](submission/SUBMISSION.md) mục 5. Tóm tắt:

1. `TEAM.md` mục 5 nói đã "chốt team-gold", nhưng team-gold thật thuộc **dòng A** và **chưa được commit**.
2. "65 track/1.067 hình" (dòng C) và "3.038 track đơn frame" (dòng B) là **hai corpus**, không phải hai kết luận trái nhau.
3. Ba corpus dùng **ba model khác nhau** → không được nói "model của nhóm" số ít.
4. `iaa_report.md` dòng A tự khai 3 bản overlap sinh bởi **3 quy trình tự động** → đó là
   **độ ổn định quy trình, không phải đồng thuận 3 người**.

**Việc đã làm kỳ này**

* Thêm `script/report_evidence.py`: đo lại và **đối chiếu** bộ `evidence_*` (không ghi đè).
  Kết quả: `evidence_frames.csv` khớp **200/200** ở `clip/image/width/height/sha256`;
  **`decoded_rgb_sha256` khác 200/200** → con số phụ thuộc bộ giải mã của môi trường gốc,
  không dùng được làm vân ảnh chuẩn hoá giữa máy (kết luận "0 ảnh trùng" vẫn đúng vì dựa trên
  hash tệp). Phần track **không đo lại được** vì thiếu 10 `clips/Cxx/annotations.xml`.
* `consistency_check.py` thêm khối **đối chéo nội bộ evidence** (frames ↔ clips ↔ tracks ↔
  summary ↔ qc2): **16 hạng mục đều PASS** — mọi bảng trong dòng B tự nhất quán.
* `consistency_check.py` thêm khối **kiểm tuyên bố vs bằng chứng** và xuất danh sách
  **24 tệp được dẫn chứng nhưng chưa có trong repo** (`missing_referenced_files`).
* Viết lại [`submission/SUBMISSION.md`](submission/SUBMISSION.md) theo ba dòng dữ liệu;
  thêm mục "Tái lập trên máy khác" vào
  [`submission/evidence_report.md`](submission/evidence_report.md).

**Nút chặn còn lại (không tự động được):** nộp 24 tệp đầu vào qua Drive lớp; lấy mã form +
coach duyệt ≥ 1 CR; QC thị giác ≥ 60 nhãn do người không gán chấm; cập nhật `present.pdf`
theo số của dòng A.

## 0. Cập nhật 05/12 (lần 2) — ba đính chính số và một lỗi thước đo

Kiểm tự động: `python script/consistency_check.py` → **22 PASS · 4 WARN · 0 FAIL**
([`submission/audit/consistency_check.json`](submission/audit/consistency_check.json)).

1. **Đính chính số hình pre-label.** Mục 2 từng ghi "ZIP có 404 track, 1.633 hình". Con số
   **1.633 là số hình thô trong ZIP**; số hình **hợp lệ** sau khi loại 6 hình lỗi hình học là
   **1.627**, và đó là số đếm được trong 10 tệp `prelabel_cvat/*.xml`. Hai số không mâu thuẫn
   nhưng câu văn trước gộp chúng làm một → đã tách rõ.
2. **Số accept/edit/delete toàn bộ 404 track, thay vì 10 track đầu C01.** Đếm lại từ
   `prelabel_acceptance.csv`: **0 accept (0%) · 44 edit (10,9%) · 360 delete (89,1%)**;
   bản rà có **21/65 track (32,3%)** không có đối ứng trong pre-label.
   Mẫu "10 track đầu" (0/3/7) **đánh giá lạc quan** vì 10 track đầu của mọi clip luôn là
   `drivable` và các track dài; nhóm 313 track còn lại chỉ có 5% edit.
   Kết luận đầy đủ ở [`submission/prelabel_acceptance_summary.md`](submission/prelabel_acceptance_summary.md).
3. **`lane` và `road_curb` bị F1 = 0,000 do thước đo, không phải do bất đồng.** Ngưỡng
   "IoU ≥ 0,5" áp cho polyline cho kết quả gần 0 ngay khi hai bên vẽ cùng một đường mà khác số
   điểm/khoảng phủ. Đề HTML đã quy định thước đúng cho polyline là **độ lệch theo hàng ảnh ≤ 5 px**.
   Đã đề xuất **CR-09** để đổi thước; `script/iaa_video.py` đã cài sẵn.
4. **Ba sản phẩm mới** trong gói: [`SUBMISSION.md`](submission/SUBMISSION.md) (checklist theo đề
   HTML + theo repo mẫu), [`clip_metadata.csv`](submission/clip_metadata.csv) (ghép
   `sources.csv` × audit, có SHA-256 video), [`prelabel_acceptance_summary.md`](submission/prelabel_acceptance_summary.md).
   Bổ sung [`edge_cases.csv`](submission/edge_cases.csv) 12 ca, [`change_requests.csv`](submission/change_requests.csv)
   9 form, [`guideline_v1.md`](submission/guideline_v1.md) + [`changelog.md`](submission/changelog.md),
   [`iaa_report.md`](submission/iaa_report.md), [`gold_report.md`](submission/gold_report.md),
   [`qc2_sheet.csv`](submission/qc2_sheet.csv) + [`qc2_codes.md`](submission/qc2_codes.md),
   [`TEAM.md`](TEAM.md) (ở gốc repo), [`session.md`](submission/session.md), [`present.md`](submission/present.md)
   + [`present.pdf`](submission/present.pdf), [`guideline_v1.pdf`](submission/guideline_v1.pdf).
5. **Bộ công cụ `script/` nay bám đúng cấu hình project.** `cvat_xml.default_labels()` nạp trực tiếp
   [`submission/cvat_labels.json`](submission/cvat_labels.json) (`area_type`, `position` L1/R1/L2/R2,
   `group` prohibitory/information/supplementary, `road_curb` không thuộc tính);
   `validate_cvat.py` chặn mọi tệp khai báo thuộc tính/dải giá trị lạ.
   [`deliverables/`](deliverables) được giáng cấp thành **phụ lục tooling** (pipeline dự phòng
   heuristic + kiểm luồng), **không phải** một phần của gói nộp.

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
- ZIP có **404 track, 1.633 hình thô**; **1.627 hình hợp lệ** sau khi loại 6 hình lỗi hình học.
  Đã xác minh 40 hash và loại 6 hình không hợp lệ khỏi phép ghép.
- Bảng tỷ lệ dưới đây dùng **10 track đầu của C01** — xem mục 0.2 để biết vì sao con số toàn bộ
  (0 accept / 44 edit / 360 delete trên 404 track) khác hẳn và chi tiết ở
  [Tóm tắt toàn bộ 404 track](submission/prelabel_acceptance_summary.md).
- Số bỏ sót tính trên các track bản rà C01 thiếu đối ứng khi so với toàn bộ đề xuất của clip.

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

Bộ tên file của repo mẫu **nay đã đủ** trong gói này: [`session.md`](submission/session.md)
(cập nhật 05/12), [`TEAM.md`](TEAM.md) (5 thành viên + MSSV + phân công),
[`clip_metadata.csv`](submission/clip_metadata.csv) (ghép `sources.csv` × audit, có SHA-256 video),
[`gold_report.md`](submission/gold_report.md), [`SUBMISSION.md`](submission/SUBMISSION.md),
[`iaa_report.md`](submission/iaa_report.md) (vai trò của `iaa_v0.md`/`iaa_v1.md` của nhóm bạn),
[`guideline_v1.pdf`](submission/guideline_v1.pdf) và [`present.pdf`](submission/present.pdf).
Riêng `clip_metadata.csv` **không thay** `sources.csv`: nó là bản nhìn từ phía audit
(mốc cắt, giấy phép đã xác minh, số track model, số track bản rà), còn `sources.csv` là nhật ký nguồn gốc.
**Vẫn còn thiếu theo kênh lớp:** mã CR chính thức và xác nhận exit ticket cá nhân.

Kết quả trên lấy từ bộ dữ liệu nội bộ của lớp. GitHub lưu các báo cáo, thống kê và bằng chứng kiểm đã chốt. [Memo quyết định](submission/decision.md) · [Kiểm XML CVAT](submission/audit/cvat_parser.json)
