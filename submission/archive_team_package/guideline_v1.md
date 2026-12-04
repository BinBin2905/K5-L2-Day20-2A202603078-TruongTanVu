# Guideline Road v2.0 — bản v1 (dự thảo)

**Kế thừa** [`guideline_v0.pdf`](../guideline_v0.pdf) · **Nhóm:** 033+066 · **Ngày:** 05/12/2026
**Cấu hình nhãn thật:** [`cvat_labels.json`](../cvat_labels.json) — mọi tên thuộc tính/dải giá trị
trong bản v1 lấy từ tệp này, **không có trường nào ngoài project**.

> ⚠️ **Trạng thái: dự thảo.** 8 form trong [`change_requests.csv`](../change_requests.csv) đều ở
> `Da_gui_Chua_co_ma` (đã soạn, chưa có mã form lớp và chưa có lượt duyệt của coach).
> Dòng nào bị Reject/Need info thì quay về cách đọc của v0. Xem [`changelog.md`](changelog.md).

---

## 0. Những gì v1 **đổi** so với v0

| Form | Thay đổi | Loại |
|---|---|---|
| CR-01 | Ngưỡng định lượng cho khoảng che: **≤ 4 frame** | NEW |
| CR-02 | Sọc ngang giảm tốc **không gán**; đảo zebra **ngoài** `drivable` | NEW |
| CR-03 | `traffic_light`: box theo **VỎ**; bộ đếm giây là vỏ riêng | NEW |
| CR-04 | `traffic_sign`: ba dấu hiệu đồng thời để loại biển quảng cáo | CLARIFY |
| CR-05 | `lane`/`road_curb`: khi model không gợi ý thì **vẽ mới, không chờ** | NEW |
| CR-06 | Đèn phương tiện **không phải** `traffic_light` + ba dấu hiệu | CLARIFY |
| CR-07 | `crosswalk` không gán và **không tính thiếu nhãn**; bỏ tham chiếu thuộc tính "cắt mép" | CLARIFY |
| CR-08 | Lọc track có span < 3 frame **trước khi** giao pre-label | NEW |

## 1. Lớp và thuộc tính — theo đúng CVAT project

| Lớp | Kiểu | Thuộc tính trong project | Dải giá trị | Bắt buộc điền |
|---|---|---|---|---|
| `drivable` | polygon | `area_type` | `direct`, `alternative` | có |
| `lane` | polyline | `position` | `L1`, `R1`, `L2`, `R2`, `other` | có |
| | | `style` | `solid`, `dashed` | có |
| | | `color` | `white`, `yellow`, `other` | có |
| | | `kind` | `single`, `double` | có |
| `road_curb` | polyline | *(không có thuộc tính)* | — | chỉ hình |
| `traffic_light` | rectangle | `color` *(mutable)* | `unknown`, `red`, `yellow`, `green`, `off` | theo frame |
| `traffic_sign` | rectangle | `group` | `other`, `prohibitory`, `mandatory`, `warning`, `information`, `supplementary` | có |

**Ba điểm phải nhớ vì project không có trường tương ứng:**

1. `road_curb` **không có** `side` — phân biệt trái/phải bằng vị trí hình, không bằng thuộc tính.
2. `traffic_sign` **không có** "cắt mép ảnh" (`truncated`) — biển sát biên ghi vào
   danh sách chờ reviewer, không tự thêm thuộc tính (CR-07).
3. `lane` **không có** "trái/phải so với làn đang đi" — dùng `position` L1/R1/L2/R2,
   đếm từ trục làn đang đi ra ngoài; không rõ thứ tự thì `other`.

## 2. Năm quy tắc video (v1, đã siết bằng số)

1. **Một phần tử — một ID xuyên clip.** Chỉ đổi ID khi không chắc là cùng phần tử;
   mỗi lần đổi phải có dòng trong [`edge_cases.csv`](edge_cases.csv).
2. **Vòng đời track.** Kết thúc ở frame đầu tiên phần tử ra **hẳn** khỏi khung (`outside`).
   Còn thấy ở mép ảnh thì giữ track và cắt hình vào trong ảnh.
3. **`occluded` chứ không khoét hình** *(CR-01 siết lại)*: nối qua khoảng che chỉ khi
   **≤ 4 frame** ∧ hai đầu cùng phần tử ∧ không có vật chắn toàn dải. Vượt một trong ba
   → dừng ở điểm cuối có căn cứ, mở track mới.
4. **Thuộc tính không nhấp nháy** *(CR-06)*: `traffic_light.color` chỉ đổi ở frame màu đổi
   **thật**; `off` khi cả cụm tắt thật, `unknown` khi chói/mờ > 2 frame. Cấm dùng `off` thay `unknown`.
5. **Keyframe đặt ở chỗ hình đổi thật**; sau nội suy, hình lệch khỏi mép/tâm > 10 px phải
   thêm keyframe.

## 3. Quy tắc vẽ theo lớp (v1)

### `drivable`
Bám chân bó vỉa hoặc điểm chuyển nền. Vỉa hè, bồn cây, dải phân cách, lề đất nằm ngoài.
Vạch sơn trên mặt đường nằm **trong** polygon.
*(CR-02)* Vùng đảo thu hẹp sơn zebra/triangle nằm **ngoài** `drivable`; polygon đi vòng theo mép thực.
Giao lộ không vạch: bám mép đường, đảo và phần đường dẫn vào nút.
`area_type`: `direct` cho phần xe đang đi tiếp, `alternative` cho làn cùng chiều chuyển được;
làn ngược chiều không phải `alternative`.

### `lane`
Đi theo **tâm** nét sơn, từ gần camera ra xa. Một polyline cho nhiều nét đứt cùng một vạch.
*(CR-05)* Không có đề xuất đủ tốt (mean IoU < 0,40 với vạch nhìn thấy) → **vẽ mới**, không chờ gợi ý.
*(CR-02)* Sọc vuông góc hướng đi (gờ giảm tốc) **không** gán `lane`.
Bỏ vết nứt, đường vá nhựa, bóng cây. Vạch mờ: dựa vệt sơn còn thấy + frame kề, dừng ở
điểm cuối có căn cứ.
`position`: vạch sát trục làn đang đi bên trái = `L1`, bên phải = `R1`, kế tiếp = `L2`/`R2`,
không xác định được thứ tự = `other`. Vạch đôi: **một** polyline ở trục giữa hai nét, `kind = double`.

### `road_curb`
Vẽ theo chân bó vỉa tiếp giáp mặt đường. Đường không bó vỉa: chỉ vẽ khi ranh giới đủ rõ.
Vạch sơn và mép đường cùng xuất hiện → giữ hai đường riêng. Không điền thuộc tính nào.

### `traffic_light`
*(CR-03)* Box theo **VỎ**: mỗi quả đèn có vỏ riêng, treo rời → một box, một ID.
Ba bóng chung một vỏ → một box ôm sát bốn cạnh vỏ. **Bộ đếm giây là một vỏ riêng** → box riêng.
Bỏ cột, tay treo, dây cáp, vùng sáng loang.
*(CR-06)* Không phải đèn tín hiệu nếu đồng thời: nằm trong khối phương tiện, di cùng khối đó
giữa hai frame, cao < 1/8 chiều cao ảnh.

### `traffic_sign`
Một box cho **mỗi tấm** nhìn đủ rõ, ôm mép tấm biển, bỏ cột và giá đỡ.
*(CR-04)* Chỉ giữ là `traffic_sign` khi đồng thời: (1) đường bao thẳng và kín
(chữ nhật/tròn/tam giác đều); (2) không dính mặt tiền công trình và cao ≤ 1/3 chiều cao ảnh;
(3) nội dung là ký hiệu/mũi tên/con số giao thông.
`group`: `prohibitory` (cấm) · `mandatory` (hiệu lệnh) · `warning` (cảnh báo) ·
`information` (chỉ dẫn) · `supplementary` (biển phụ) · `other` (không chắc → ghi ca chờ reviewer).

## 4. Pre-label — cách dùng ở Round 1 *(CR-05, CR-08)*

| Lớp | Có dùng pre-label? | Lý do từ số liệu |
|---|---|---|
| `drivable` | **Có**, sửa biên | 10/10 track có đối ứng, mean IoU 0,639 |
| `lane` | **Không** | cả gói chỉ 4 track model; 109 hình bản rà phải vẽ tay |
| `road_curb` | **Không** | 3 track model; 242 hình bản rà |
| `traffic_light` | **Sau khi lọc span < 3 frame** | 203/213 (95,3%) bị xoá; 276/360 track xoá có span ≤ 2 frame |
| `traffic_sign` | **Có**, làm gợi ý vị trí | mean IoU 0,851 ở 21 cặp đã ghép, nhưng 153/174 vẫn bị xoá |

## 5. Ca còn mở sau v1

| EC | Clip/frame | Vì sao chưa chốt |
|---|---|---|
| EC01 | C02 f01–f20 | Bộ đếm giây sát vỏ đèn — CR-03 chờ coach |
| EC02 | C06 f05–f06 | Vạch mờ bị che 6 frame > ngưỡng 4 — CR-01 chờ coach |
| EC08 | C09 f01–f20 | Đường ướt không còn vạch: "suy làn từ phản chiếu" có được coi là căn cứ không |
| EC12 | C01 f01–f20 | Biển sát mép ảnh mà project không có trường cắt mép — CR-07 |
