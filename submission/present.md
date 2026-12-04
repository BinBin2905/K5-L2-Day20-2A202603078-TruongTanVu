# Present 5 slide · Day 20 (khuôn)

**Nhóm:** 033+066 · 4′ trình bày + 1′ hỏi đáp · Mọi con số dưới đây **đã kiểm bằng**
`script/consistency_check.py`; dấu ⏳ là ô phải thay bằng số thật trước khi lên slide.

---

## Slide 1 — Clip và pre-label

**Nói:** "Chúng tôi dùng SAM2.1-B (vùng/vạch/mép) + Grounding DINO (đèn/biển) trên 10 clip,
200 frame. Kết quả: **không một track nào được giữ nguyên**."

| | Số |
|---|---:|
| Track model sinh ra | 404 |
| **accept** (giữ nguyên) | **0 (0%)** |
| edit (sửa hình/thuộc tính) | 44 (10,9%) |
| delete (xoá) | **360 (89,1%)** |
| Track bản rà model **bỏ sót** | 21/65 (32,3%) |
| mean IoU cặp đã ghép | 0,718 |

| Lớp | Track model | delete % | mean IoU |
|---|---:|---:|---:|
| `drivable` | 10 | 0% | 0,639 |
| `lane` | **4** | 50% | 0,450 |
| `road_curb` | **3** | 67% | 0,279 |
| `traffic_light` | 213 | **95,3%** | 0,614 |
| `traffic_sign` | 174 | 87,9% | **0,851** |

**Điểm phải nói:** bảng công bố ban đầu chỉ lấy 10 track đầu C01 (0/3/7) → **đánh giá lạc quan sai**.

---

## Slide 2 — Quy trình và phân vai

```
guideline v0 → pre-label → Round 1 độc lập → IAA v0 → triage A/B/C
   → 9 form → coach duyệt → v1 + changelog → Round 2 + QA 123 nhãn → HOLD
```

| Thành viên | Vai round 1 | Vai round 2 |
|---|---|---|
| Hà Thanh Tùng (2A202603036) | Annotator C01, C03 · điều phối, tổng hợp hồ sơ | Guideline owner |
| Võ Nguyễn Thành Phát (2A202603195) | Annotator C09 · rà QC, tổng hợp pre-label | Annotator C02 ann2 |
| Phạm Trọng Hiện (2A202603218) | Reviewer/QA · chủ trì team-gold C02+C06 · kiểm metadata | Annotator C04, C05 |
| Đặng Minh Huy (2A202603162) | Guideline owner · edge case · form | Annotator C07, C06 ann2 |

**Điểm phải nói:** 9 thay đổi guideline đều có form; **không sửa guideline miệng lần nào**.

---

## Slide 3 — Đồng thuận v0 → v1

*Hiện mới có pre-label ↔ bản rà. IAA hai người = ⏳ (thiếu 6 XML).*

| Chỉ số | v0 | v1 | Δ |
|---|---:|---:|---:|
| F1 gộp (micro) | 0,219 | **0,269** | **+4,97 pp** |
| Cặp khớp TP | 85 | 104 | +19 |
| IoU TB trên cặp khớp | 0,769 | 0,773 | +0,004 |
| `traffic_light` F1 | 0,189 | 0,273 | +8,4 pp |
| `drivable` F1 | 1,000 | 1,000 | — |
| `lane` / `road_curb` F1 | 0,000 | 0,000 | **thước sai, chưa đổi** (CR-09) |
| ID switch | 0/76 bước | 0/95 bước | — |
| Kappa thuộc tính | chưa đủ cặp | chưa đủ cặp | ⏳ |

**Điểm phải nói:** hai lớp polyline đang bị **điểm 0 oan** vì IoU mặt nạ với polyline;
đó là lý do có CR-09 — "chỉ số sai còn hại hơn không có chỉ số".

---

## Slide 4 — Hai ca tiêu biểu và kết quả duyệt

**EC07 / CR-06 — đèn hậu xe máy bị nhận là đèn tín hiệu (C09).**
213 track `traffic_light`, **203 bị xoá (95,3%)**; median span nhóm xoá = **1 frame**.
Đề xuất: ba dấu hiệu (trong khối phương tiện / di cùng khối / cao < 1/8 ảnh)
+ **CR-08** lọc span < 3 frame trước khi giao pre-label → 360 lượt xoá tay còn ~84.
*Duyệt:* ⏳ chưa có mã form.

**EC02 / CR-01 — vạch mờ C06 f05–f06 bị taxi + xe máy che 6 frame.**
Quy tắc cũ "nối nếu cùng phần tử và hướng rõ" cho phép hai cách đọc; bản rà cắt track,
model thì không có polyline nào đạt. Đề xuất ngưỡng **≤ 4 frame** + hai điều kiện còn lại.
*Duyệt:* ⏳ chưa có mã form.

---

## Slide 5 — Quyết định và một bài học

**HOLD.** Mẫu 123 nhãn, 0 lỗi nặng, 0 lỗi chính còn mở, **6 nhãn chờ người thứ hai**;
overlap clip chưa có bản gán độc lập thứ hai và chưa có team-gold; 9 form chưa được duyệt.

**Rủi ro còn lại:** biên đường bị xe che (C04, C05, C09), vạch mờ (C06), và quyền truy cập
dữ liệu trong lịch sử GitHub (`clips/`, `frames/` đã chuyển sang `.gitignore`).

**Một bài học:** con số đổi quyết định của nhóm **không phải F1** mà là
**"77% track bị xoá có span ≤ 2 frame"**. Nó biến một kết luận chủ quan ("model kém")
thành một sửa đổi kỹ thuật cụ thể, rẻ và kiểm tra được (CR-08) — và chính là loại
bằng chứng mà form đề xuất yêu cầu.

---

## Checklist trước khi present

- [ ] Thay mọi ⏳ bằng số từ `submission/audit/*.json` (không có ô trống).
- [ ] Không dùng chữ "khoảng" ở bất kỳ số liệu nào (−5 điểm nếu có).
- [ ] Nói rõ slide 3 là pre-label ↔ bản rà, **không phải** IAA hai người.
- [ ] Ghi tên người trình bày theo vai round 2 (đổi vai đã chạy thật).
- [ ] Nếu xung phong present: đăng ký suất trước 12:20 (+4 điểm).
