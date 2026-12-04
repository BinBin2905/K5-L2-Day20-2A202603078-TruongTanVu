# SUBMISSION.md · Checklist gói nộp Day 20

**Nhóm:** 033+066 · **Người lập hồ sơ:** Trương Tuấn Vũ (2A202603078) · **Cập nhật:** 05/12/2026
**Trạng thái tổng:** **HOLD** (đúng quy tắc, không phải "đã đạt")
**Kiểm tự động:**
- `python script/consistency_check.py` → **35 PASS · 5 WARN · 0 FAIL**
  ([`audit/consistency_check.json`](audit/consistency_check.json))
- `python script/audit_numbers.py` → **37 OK · 0 FAIL** (audit số độc lập: zip, evidence,
  ngưỡng đề HTML, giấy phép, mã hoá)

---

## 0. Hồ sơ này có **ba dòng dữ liệu** — đừng trộn số liệu

| Dòng | Dữ liệu | Frame/clip | File chính | Ghi chú |
|---|---|---:|---|---|
| **A. Pool của coach (nhóm 209)** | `clip_052, 084, 086, 174, 198, 224, 406` | **50** | [`iaa_report.md`](iaa_report.md) · [`gold_report.md`](gold_report.md) · [`prelabel_report.md`](prelabel_report.md) — từ `3_reports_da_doi_ten.zip` | IAA v0/v1 thật, team-gold `209_clip_086_team-gold.xml`, QC 66 nhãn → **Hold** |
| **B. Gói YouTube C01–C10** | [`sources.csv`](../sources.csv) (10 clip CC BY) | **20** | [`evidence_*.csv/json`](evidence_report.md) · [`clip_metadata.csv`](clip_metadata.csv) · [`cr_form.csv`](cr_form.csv) · [`edge_cases.csv`](edge_cases.csv) · [`exit_ticket_retro.md`](exit_ticket_retro.md) · [`guideline_v0.md`](guideline_v0.md)/[`v1`](guideline_v1.md) · [`changelog.md`](changelog.md) · [`decision.md`](decision.md) · [`README.md`](README.md) — từ `submission.zip` | Đo cấu trúc trên `clips/Cxx/annotations.xml`: 3.038 track, **100% đơn frame**, 538 đèn thiếu `color`, 507 biển thiếu `group` |
| **C. Audit đã commit trước đó** | `cvat_export/day20_cXX_ann1.xml` | 20 | [`audit/cvat_parser.json`](audit/cvat_parser.json) | 65 track / 1.067 hình; pre-label 404 track (1.633 thô → 1.627 hợp lệ) |

Ba dòng **không phải** ba bản của cùng một phép đo. F1 dòng A (0,87–1,00) không bảo chứng cho
dòng B và ngược lại. Mỗi file đã ghi rõ thuộc dòng nào.

## 1. Hai tệp zip đã được đưa vào gói

| Tệp | Bên trong | Vai trò |
|---|---|---|
| [`submission.zip`](submission.zip) (51.822 B) | **19 file** hồ sơ dòng B (README, guideline v0/v1, changelog, cr_form, edge_cases, clip_metadata, decision, exit_ticket_retro, 3 báo cáo, qc2_sheet, 5 tệp evidence) | **Bản gốc nguyên khối** của hồ sơ cá nhân — bằng chứng nguồn gốc |
| [`3_reports_da_doi_ten.zip`](3_reports_da_doi_ten.zip) (5.666 B) | `gold_report.md`, `iaa_report.md`, `prelabel_report.md` | **Ba báo cáo bản cuối** (dòng A) |

Toàn bộ nội dung hai zip đã **giải ngân vào `submission/`**; 9 bản bị thay nằm ở
[`archive_team_package/`](archive_team_package). Zip không phải để tải riêng.

**Đối chiếu zip ↔ tệp đã giải ngân** (kiểm SHA-256 từng tệp, chạy lại bằng
`python script/audit_numbers.py`):

| Kết quả | Số tệp | Ghi chú |
|---|---:|---|
| Tổng số tệp trong 2 zip | **22** | `submission.zip` 19 + `3_reports_da_doi_ten.zip` 3 |
| **Khớp từng byte** | **18** | gồm cả 3 tệp của `3_reports_da_doi_ten.zip` (đang là bản hiện hành) và 15 tệp khác |
| **Khác có chủ đích** | **4** | `gold_report.md` · `iaa_report.md` · `prelabel_report.md` ← lấy bản **dòng A** từ `3_reports_da_doi_ten.zip`, nên bản dòng B trong `submission.zip` bị thay; `evidence_report.md` ← đã thêm mục "Tái lập trên máy khác (bổ sung 05/12)" |
| Chưa giải ngân | **0** | — |

## 2. Theo đề HTML (mục 7 — "Gói nộp của nhóm")

| # | Mục đề yêu cầu | Tệp | Trạng thái |
|---|---|---|---|
| 1 | `guideline_v0.pdf` + `guideline_v1.pdf` + `changelog.md` | [`guideline_v0.pdf`](guideline_v0.pdf) · [`guideline_v1.md`](guideline_v1.md) ([PDF](guideline_v1.pdf)) · [`changelog.md`](changelog.md) | 🟡 v0 đủ; **v1 chưa ban hành** (0 CR được duyệt) — PDF chỉ là bản in của file "chưa ban hành" |
| 2 | `cvat_export/` mỗi clip một tệp CVAT video 1.1 | [`cvat_export/`](cvat_export) | 🔴 **24 tệp được dẫn chứng nhưng chưa có trong repo** (mục 6) |
| 3 | `iaa_report.md` đồng thuận v0 và v1 | [`iaa_report.md`](iaa_report.md) | 🟢 dòng A: v0 **0,98 / 0,89 / 0,87** → v1 **1,00**; Krippendorff α; flicker; ID switch; kèm SHA-256 đầu vào |
| 4 | `prelabel_report.md` + accept/edit/delete/missed + 3 chỗ bỏ sót | [`prelabel_report.md`](prelabel_report.md) · [`prelabel_acceptance.csv`](prelabel_acceptance.csv) · [`prelabel_acceptance_summary.md`](prelabel_acceptance_summary.md) | 🟢 dòng A: YOLOE-26s-seg, 6 track → 0 accept / 1 edit / 5 delete / 6 missed, có frame; dòng C: 404 track ([summary](prelabel_acceptance_summary.md)) |
| 5 | `edge_cases.csv` ≥ 5 ca + ID form đã gửi ≥ 3 | [`edge_cases.csv`](edge_cases.csv) (5 ca EC-01…05) · [`cr_form.csv`](cr_form.csv) (3 CR-VU-01…03) · [`change_requests.csv`](change_requests.csv) (9 CR nhóm) | 🟡 **đủ số lượng, thiếu trạng thái**: 0/12 form có mã, 0/12 được duyệt |
| 6 | `qc2_sheet.csv` + `decision.md` | [`qc2_sheet.csv`](qc2_sheet.csv) (60 STRUCT-ATTR) · [`qc2_codes.md`](qc2_codes.md) · [`decision.md`](decision.md) | 🟡 60 bản ghi dòng B là **kiểm trường dữ liệu**, không phải QC thị giác; dòng A có 66 nhãn QC. **Không suy rộng "100% thiếu thuộc tính" thành tỉ lệ lỗi** |
| 7 | `present.pdf` 5 slide | [`present.pdf`](present.pdf) ([md](present.md)) | 🟡 đủ 5 slide nhưng đang theo dòng C — **phải cập nhật số dòng A** trước khi trình bày |

## 3. Theo tên file của repo mẫu nhóm 57

| Tên mẫu | Trong gói | Ghi chú |
|---|---|---|
| `SUBMISSION.md` | ✅ tệp này | — |
| `TEAM.md` | ✅ [../TEAM.md](../TEAM.md) | 5 thành viên + MSSV + phân công + kiểm chéo |
| `session.md` | ✅ [`session.md`](session.md) | phần nhóm viết + phần bổ sung 05/12 |
| `clip_metadata.csv` | ✅ [`clip_metadata.csv`](clip_metadata.csv) | schema template 10 cột, `difficulty_notes` dẫn từ evidence |
| `gold_report.md` | ✅ [`gold_report.md`](gold_report.md) | có team-gold `209_clip_086` (dòng A) |
| `iaa_v0.md` / `iaa_v1.md` | ✅ gộp trong [`iaa_report.md`](iaa_report.md) | tách tệp nếu coach yêu cầu |
| `prelabel_report.md` | ✅ | — |
| `decision.md` | ✅ | 5 dòng, Hold |
| `exit_ticket_retro.md` | ✅ [`exit_ticket_retro.md`](exit_ticket_retro.md) | 3 câu tự chấm + 3 câu retro |
| `guideline_v0.pdf` / `guideline_v1.pdf` | ✅ | v1 = "chưa ban hành" |

## 4. Bằng chứng dòng B đã được **đối chéo nội bộ — tất cả khớp**

| Chỉ tiêu | Giá trị | Cách kiểm lại |
|---|---:|---|
| Ảnh / clip / kích thước | 200 · 10 · 1280×720 (200/200) | `consistency_check.py` đo trực tiếp từ `frames/` |
| Ảnh trùng theo SHA-256 tệp | 0 excess | 200 hash duy nhất |
| Track = hình hiện diện | **3.038 = 3.038** | tổng `evidence_clips.csv` khớp `evidence_summary.json` |
| Track đơn frame | **3.038/3.038 (100%)** | mọi dòng có `first_frame == last_frame` |
| Đèn thiếu `color` / biển thiếu `group` | 538 / 507 | đếm lại từ `evidence_tracks.csv` |
| Hình `occluded=1` | 0 | tổng cột `occluded_shapes` |
| Phân bố 5 lớp | 563 · 863 · 567 · 538 · 507 | khớp `evidence_summary.json` |
| QC thị giác chính thức | **0 nhãn (< 60)** | → Hold đúng quy tắc |

**Giới hạn phải nói khi present:** "0 occluded" và "100% thiếu `color`/`group`" là **trạng thái
file xuất**, không phải bằng chứng cảnh không có vật che hay model không nhận ra đèn.
3.038 là **số ID xuất ra**, không phải số đối tượng vật lý.

## 5. Bốn mâu thuẫn cần chốt với coach / nhóm

| # | Tuyên bố | Bằng chứng | Hệ quả |
|---|---|---|---|
| 1 | [`TEAM.md`](../TEAM.md) mục 5: "đã hoàn thành… **chốt team-gold**" | `audit/cvat_parser.json` không có gold/ann2 nào; `209_clip_086_team-gold.xml` **chưa commit** | 25 điểm "Kết quả nhãn" chưa kiểm được từ repo |
| 2 | [`report.md`](../report.md) mục 1: bản gán **65 track / 1.067 hình** | `evidence_tracks.csv`: **3.038 track, 100% đơn frame** | Hai con số thuộc **hai corpus khác nhau** (C vs B) — phải ghi rõ khi trình bày |
| 3 | `prelabel_report.md` dòng A: **YOLOE-26s-seg** | dòng B: **Mask2Former** (`run.json`); dòng C: **SAM2.1-B + Grounding DINO** | **Ba model cho ba corpus** — không được gộp thành "model của nhóm" |
| 4 | `iaa_report.md` dòng A tự ghi rõ: 3 bản overlap tạo bởi **3 quy trình tự động** | IAA 0,87–1,00 | Đó là **độ ổn định quy trình**, **không phải** đồng thuận 3 người. Present phải nói đúng điều này |

## 6. **24 tệp được dẫn chứng nhưng chưa có trong repo** — nút chặn lớn nhất

Sinh bởi `consistency_check.py` → `missing_referenced_files`:

```
run.json · sample_labels/C01_001/annotations.json
clips/C01…C10/annotations.xml                    (11 tệp — dòng B)
clip052_huy.xml · clip084_tung.xml · clip086_tung.xml · clip086_hien.xml · clip086_huy.xml
clip174_hien.xml · clip198_phat.xml · clip224_phat.xml · clip406_vu.xml
209_clip_084_model.xml · 209_clip_084_review.xml · v1/clip084_tung.xml
209_clip_086_team-gold.xml                        (dòng A)
```

→ **Hành động:** nộp các tệp này kèm [`evidence_inputs.csv`](evidence_inputs.csv) (đã có SHA-256)
qua Drive lớp. Không có chúng thì mọi con số vẫn chỉ là **tuyên bố**, kể khi các bảng đã tự nhất quán.
Kiểm tra nhanh sau khi nạp: `python script/report_evidence.py` (so lại, không ghi đè) và
`python script/consistency_check.py`.

## 7. Kết luận

* **Không có số liệu bịa**: mỗi con số đều truy vết được về một tệp dẫn chứng; các bảng đã đối chéo
  nội bộ (mục 4). Số nào chưa đo thì ghi "chưa đo", không thay bằng 0.
* **Chưa nộp dạng Release**: thiếu 24 tệp đầu vào, thiếu mã form + phê duyệt, QC thị giác dòng B vẫn 0/60.
* Trạng thái đúng: **HOLD chờ hoàn thiện**.

## 8. Lưu ý cho thành viên nhóm (lịch sử git đã viết lại)

Ngày 05/12, bốn commit `d01dd04 / 3890a55 / b8f32ff / 1911af2` được **viết lại message** để bỏ dòng
`Co-authored-by: Copilot` (theo yêu cầu nộp bài). **Nội dung file không đổi** — tree trước/sau đều là
`d03aed8`, `git diff` giữa hai bản là rỗng.

Nếu máy bạn đã pull các commit cũ, đồng bộ lại bằng:

```powershell
git fetch origin
git reset --hard origin/main      # chỉ làm khi không có sửa đổi cục bộ chưa commit
```

Commit của các thành viên khác (`2e1673a` trở về trước) **không bị đụng tới**.
