# Bằng chứng và số liệu đo từ file cục bộ

Ngày lập: 04/12/2026. Đo tự động, không chạy lại model, không kiểm thị giác từng đối tượng và không tạo nhãn của annotator thứ hai.

## Phương pháp và truy vết

Chạy `.venv/Scripts/python.exe script/report_evidence.py` từ repo. Kết quả chi tiết: evidence_frames.csv (200 ảnh, kích thước và SHA-256), evidence_clips.csv (10 clip), evidence_tracks.csv (3.038 track), evidence_summary.json. evidence_inputs.csv ghi SHA-256 của 13 file đầu vào nguồn/cấu hình/nhãn; đây là bằng chứng đo cục bộ, không phải chứng nhận giấy phép hay phê duyệt.

Chỉ đếm polygon/polyline/box có outside=0. Điểm outside=1 là mốc kết thúc, không tính thành nhãn nhìn thấy. Track đơn frame nghĩa là first_frame=last_frame trên các hình hiện diện; không tự suy ra số ID switch. Hash RGB so trên ảnh đã giải mã cùng kích thước; 0 ảnh trùng hoàn toàn không đồng nghĩa 0 frame gần trùng.

## Quy cách dữ liệu

10/10 clip có đúng 20 JPG; 200/200 ảnh giải mã được và có kích thước 1280×720; tên file của 10/10 clip khớp Cxx_001.jpg…Cxx_020.jpg. Số ảnh dư do trùng hash file: 0; trùng pixel RGB: 0. Chưa xác nhận đủ 4 giây liên tục và 5 fps từ video gốc trong phép kiểm này.

| Clip | Frame | Hình hiện diện | Track đơn frame |
|---|---:|---:|---:|
| C01 | 20 | 459 | 459 |
| C02 | 20 | 475 | 475 |
| C03 | 20 | 214 | 214 |
| C04 | 20 | 406 | 406 |
| C05 | 20 | 55 | 55 |
| C06 | 20 | 206 | 206 |
| C07 | 20 | 494 | 494 |
| C08 | 20 | 321 | 321 |
| C09 | 20 | 256 | 256 |
| C10 | 20 | 152 | 152 |

## Phân bố nhãn pre-label

| Lớp | Số hình | Tỷ trọng |
|---|---:|---:|
| drivable | 563 | 18.53% |
| lane | 863 | 28.41% |
| road_curb | 567 | 18.66% |
| traffic_light | 538 | 17.71% |
| traffic_sign | 507 | 16.69% |

Tổng 3.038 hình hiện diện = 3.038 track. Toàn bộ 3.038/3.038 track (100%) chỉ có hình hiện diện ở một frame. Đây là số track xuất từ model, không phải số đối tượng vật lý khác nhau.

## Thuộc tính và che khuất

538/538 box traffic_light (100%) không có giá trị color. 507/507 box traffic_sign (100%) không có giá trị group. Đây là kiểm tra trường dữ liệu theo tên trường trong script và guideline nội bộ; chưa đối chiếu schema Road v2.0 đầy đủ. Tổng 1.045/1.045 hình của hai lớp thiếu thuộc tính tương ứng, bằng 34,40% toàn bộ 3.038 hình.

0/3.038 hình hiện diện có occluded=1. Đó là trạng thái xuất file, không phải kết luận cảnh không có vật che. Mẫu thủ công C01 f00 có 5/8 hình occluded=1, nhưng không dùng tỷ lệ này làm tỷ lệ lỗi của model vì chưa ghép đối tượng và chưa duyệt mẫu.

## Kiểm tự động 60 nhãn trong qc2_sheet.csv

Lấy có chủ đích tối đa 30 box đèn và 30 box biển từ clip riêng (loại C02/C06), phân phối lần lượt theo clip, track ID tăng dần. Toàn bộ 60/60 bản ghi thiếu thuộc tính đích. Mẫu tập trung hai lớp có vấn đề, không ngẫu nhiên; kết quả 100% chỉ mô tả mẫu kiểm trường dữ liệu. Mã STRUCT-ATTR là mã kiểm nội bộ, không thuộc mã QC của lớp; chưa xếp mức lỗi. Không dùng mẫu này thay 60 nhãn QC thị giác hoặc suy rộng tỷ lệ lỗi chính.

## Các chỉ số vẫn chưa thể tính

Chưa có bản sửa đầy đủ để đếm giữ/sửa/xóa/bỏ sót; chưa có bản gán độc lập v0/v1 để tính IAA; chưa có team-gold để tính chất lượng nhãn. Thiếu dữ liệu đầu vào không có nghĩa chỉ số bằng 0. Không có bằng chứng Coach đã duyệt CR. Kết luận hồ sơ: Hold chờ hoàn thiện.

## Đơn vị track và tính liên tục

| Chỉ tiêu | Giá trị kiểm từ XML |
|---|---:|
| ID track xuất ra (khóa = clip + track_id) | 3.038 |
| Track có hiện diện từ 2 frame trở lên | 0/3.038 (0%) |
| Độ dài hiện diện trung bình / trung vị / tối đa | 1 / 1 / 1 frame |
| Track-frame hiện diện trong bản xuất hiện tại | 3.038 |
| Track hiện diện trung bình mỗi frame | 15,19 |
| Track có occluded=1 | 0/3.038; chưa kiểm đúng/sai theo ảnh |
| ID switch / 100 track-frame | Chưa đo |
| Flicker thuộc tính | Chưa đo |

Trong bản xuất này mỗi track chỉ có một frame hiện diện, nên số hình = số ID track = số track-frame. Khi liên kết đúng xuyên frame, ba đại lượng này sẽ khác nhau. Ví dụ phương pháp (không phải kết quả thực nghiệm): 1 phần tử giữ cùng ID và hiện diện đủ 20 frame được tính là 1 track và 20 track-frame.

Các ID hiện tại là các đoạn nhãn đơn frame do model xuất, chưa phải số đối tượng vật lý. Không thể chia 3.038 cho 20 để suy ra số track thật, hoặc ghi 0 ID switch vì không có chuỗi ID để kiểm. Với export có nội suy phải giải mã hiện diện từng frame trước khi đếm track-frame; không đếm số keyframe thành độ dài track.

C02/C06 có 681 ID đơn frame trên 40 frame (17,03 track hiện diện/frame), gồm 475 ở C02 và 206 ở C06; số track kéo dài từ 2 frame trở lên vẫn là 0. Sau khi có đối chiếu đối tượng, tính tỷ lệ ID switch = 100 × số lần đổi ID không hợp lệ / số track-frame trong cùng mẫu đã kiểm. Flicker chỉ chấm trên chuỗi thuộc tính có đối chiếu diễn biến thực.

Nguồn: evidence_summary.json (tracking), evidence_tracks.csv và evidence_clips.csv. Các chỉ tiêu này mô tả bản pre-label hiện có, không phải kết quả đã gán track hoàn chỉnh.

## Tái lập trên máy khác (bổ sung 05/12)

Đã thêm `script/report_evidence.py` để **đo lại và đối chiếu** bộ evidence này (mặc định không ghi đè; muốn ghi đè phải thêm `--write`).

Chạy:

```powershell
python script/report_evidence.py
python script/consistency_check.py
```

Kết quả đối chiếu trên máy này (`clips/Cxx/annotations.xml` **chưa có trong repo**):

| Tệp | Kết quả |
|---|---|
| `evidence_frames.csv` | 200/200 dòng; `clip`, `image`, `width`, `height`, **`sha256` khớp tuyệt đối**; **`decoded_rgb_sha256` khác 200/200** |
| `evidence_clips.csv`, `evidence_tracks.csv` | **không đo lại được** — thiếu 10 tệp `clips/Cxx/annotations.xml` |
| Đối chéo nội bộ (frames ↔ clips ↔ tracks ↔ summary ↔ qc2) | **khớp toàn bộ**: 3.038 track = 3.038 hình; 100% `first_frame == last_frame`; 538 `color` + 507 `group` thiếu; 0 `occluded`; phân bố lớp khớp summary |

Hai hệ quả cần nói rõ khi trình bày:

1. **`decoded_rgb_sha256` phụ thuộc bộ giải mã.** Không tái tạo được bằng OpenCV (BGR/RGB, ảnh
   JPG hay frame giải mã từ mp4) lẫn Pillow trên máy này — tức là con số đo trong môi trường
   gốc. Nó **không** ảnh hưởng các kết luận về trùng ảnh (kết luận đó dùng `sha256` của tệp,
   đã khớp 200/200), nhưng **không được dùng** như dấu vân ảnh chuẩn hoá giữa các máy.
2. **Phần track/attribute chưa tự tái lập được** vì 10 `annotations.xml` chưa nộp
   (danh sách đầy đủ: `SUBMISSION.md` mục 6, sinh từ `consistency_check.py`).
   Các bảng vẫn tự nhất quán với nhau, nhưng để *kiểm chứng độc lập* thì phải có tệp nguồn
   kèm `evidence_inputs.csv` (đã ghi SHA-256 của 13 đầu vào).
