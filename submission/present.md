# Present 5 slide · Day 20

**Nhóm:** 033+066 · Trương Tuấn Vũ (2A202603078) · 4′ trình bày + 1′ hỏi đáp
Nguồn số: [`iaa_report.md`](iaa_report.md) (pool coach, clip_086, 50 frame),
[`evidence_report.md`](evidence_report.md) (gói C01–C10, 200 frame),
[`gold_report.md`](gold_report.md). Kiểm lại bằng `python script/consistency_check.py`.

> **Nguyên tắc nói trước lớp:** hồ sơ có **hai corpus** (pool coach 50 frame và gói YouTube
> C01–C10 20 frame) với **hai model pre-label khác nhau**. Không đọc lẫn số của hai corpus
> trong một câu.

---

## Slide 1 — Dữ liệu và pre-label

**Pool coach (dòng A):** clip_052/084/174/198/224/406 cho clip riêng, **clip_086** là overlap, 50 frame/clip.
**Gói tự chọn (dòng B):** C01–C10, 200 frame, 10/10 CC BY đã xác minh.

| Pre-label | Corpus | Kết quả |
|---|---|---|
| YOLOE-26s-seg (prompt + ByteTrack) | clip_084, 50 frame | 6 track → **0 accept · 1 edit (17%) · 5 delete (83%) · 6 missed** |
| Mask2Former Swin-L (Mapillary) | C01–C10 | **3.038 track = 3.038 hình**, **100% track đơn frame**, **538/538 đèn thiếu `color`**, **507/507 biển thiếu `group`**, 0 hình `occluded` |

**Nói:** "Model cho vị trí nhưng chưa cho thuộc tính, và **chưa liên kết ID xuyên frame** —
100% track của bản xuất chỉ sống 1 frame."

---

## Slide 2 — Quy trình và phân vai

```
guideline v0 → pre-label → Round 1 độc lập → IAA v0 → triage A/B/C
   → CR (form) → coach duyệt → v1 + changelog → Round 2 → QA mẫu → Release/Hold/Rework
```

| Thành viên | Vai round 1 | Vai round 2 |
|---|---|---|
| Hà Thanh Tùng (…036) | Annotator C01, C03 · điều phối hồ sơ | Guideline owner |
| Đặng Minh Huy (…162) | Annotator C07, C08 · guideline + form | Annotator C06 ann2 |
| Phạm Trọng Hiện (…218) | Reviewer/QA · chủ trì team-gold | Annotator C04, C05 |
| Võ Nguyễn Thành Phát (…195) | Annotator C09 · pre-label + QC | Annotator C02 ann2 |
| Trương Tuấn Vũ (…078) | Annotator C10 · IAA + gold report | Reviewer |

**Nói:** "Mọi thay đổi quy tắc đều đi qua form; không sửa guideline miệng lần nào."

---

## Slide 3 — Đồng thuận v0 → v1 (clip_086, 50 frame, 3 bản overlap)

| Cặp | F1 gộp v0 | F1 gộp v1 | ID switch | Flicker |
|---|---:|---:|---:|---:|
| tung ↔ hien | 0,98 | **1,00** | 0 / 136 track-frame | 0 |
| tung ↔ huy | 0,89 | **1,00** | 0 / 108 → 136 | 0 |
| hien ↔ huy | 0,87 | **1,00** | 0 / 108 → 136 | 0 |

| Thuộc tính | Kappa v0 | Krippendorff α |
|---|---:|---:|
| `lane.style` | 1,00 | 1,000 (CI [1,000; 1,000], 86 đơn vị) |
| `lane.color` | 1,00 | 1,000 (CI [1,000; 1,000], 86 đơn vị) |
| `traffic_sign.group` | — (mọi cặp cùng một giá trị) | — |
| `traffic_light.color` | — (0 cặp) | — |

**Ba bất đồng đã triage và sửa ở v1**

1. `traffic_sign` f0–f18, biển ~11×12 px: một người chờ "đủ rõ" → F1 0,70 → **1,00**; ngưỡng gửi thành **CR-209-01**.
2. `road_curb` phải f0–f8 bị xe đẩy/xe máy che: không gán → F1 0,00 → **1,00**; ghi **EC-209-02**.
3. `lane` R1 kéo dài thêm 5 frame không còn sơn: FP 5 → cắt tại f35, F1 0,97 → **1,00**.

> ⚠️ **Phải nói rõ:** ba bản overlap được sinh bởi **ba quy trình tự động** (Hough + làm mượt;
> keyframe thưa + nội suy; Hough từng frame), **không phải ba người gán mù**. Số này đo
> **độ ổn định quy trình**. Đồng thuận người ↔ người cần XML gán độc lập — đang thiếu.

---

## Slide 4 — Hai ca tiêu biểu và trạng thái duyệt

**EC-02 / CR-VU-02 — `lane` L1 bị xe che ở C01 f00.**
Vạch trắng mờ dừng đúng vùng xe che; quy tắc cũ "nối nếu cùng phần tử và hướng rõ" cho hai cách đọc.
Đề xuất: ghi hai đầu + frame kề trước khi nối; chưa chắc thì giữ đoạn có căn cứ và đưa review.
**Trạng thái: bản soạn nội bộ, chưa gửi, chưa có mã form.**

**EC-05 / CR-VU-03 — `traffic_sign` S1/S2 quá nhỏ, nhóm biển chỉ là dự kiến.**
Hai box `[955,355,979,371]` và `[955,372,972,387]`; không suy nhóm theo màu nền.
Đề xuất: xác nhận chức năng bằng ảnh/frame kề, không đủ căn cứ → giá trị "chưa xác định" theo schema + ghi review.
**Trạng thái: bản soạn nội bộ, chưa gửi.**

Số form đã gửi: **0** · Số CR được coach duyệt: **0** · Số CR ban hành vào v1: **0**.

---

## Slide 5 — Quyết định và một bài học

**HOLD.** Theo quy tắc: còn ca mơ hồ chưa duyệt; QC thị giác dòng B **0/60 nhãn**;
0 CR được duyệt; và **24 tệp được dẫn chứng chưa có trong repo** nên chưa kiểm chứng độc lập được.

**Rủi ro còn lại:** biên bị che và vạch mờ phụ thuộc phán đoán reviewer; pre-label chưa nối ID
(100% track đơn frame) nên chưa đo được ID switch/flicker thật; `decoded_rgb_sha256` không tái lập
được trên máy khác (kết luận "0 ảnh trùng" vẫn đúng vì dựa trên hash tệp).

**Một bài học:** con số làm đổi quyết định không phải F1 mà là
**"3.038/3.038 track chỉ sống 1 frame"**. F1 vẫn 0,87–1,00 và trông "rất tốt", nhưng nếu không hỏi
*đơn vị track là gì* thì nhóm đã báo cáo một bản **không có tracking nào** như thể tracking hoàn chỉnh.

---

## Checklist trước khi present

- [ ] Nói rõ corpus nào (50 frame pool coach / 20 frame C01–C10) ở mỗi con số.
- [ ] Nói rõ slide 3 là **độ ổn định quy trình**, chưa phải đồng thuận người ↔ người.
- [ ] Không dùng chữ "khoảng" cho bất kỳ số liệu nào (−5 điểm nếu có).
- [ ] Cập nhật slide 4 ngay khi có mã form + phản hồi coach.
- [ ] Nếu xung phong present: đăng ký suất trước 12:20 (+4 điểm).
