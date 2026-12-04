# Guideline gán nhãn phần tử đường — Day 20

**Phiên bản v0 · CVAT · Video camera trước**

## 1. Phạm vi và nhãn

| Nhãn | Hình vẽ trong CVAT | Phần cần gán |
|---|---|---|
| `drivable` | Polygon | Vùng mặt đường xe có thể chạy |
| `lane` | Polyline | Vạch sơn phân làn hoặc phân hướng lưu thông |
| `road_curb` | Polyline | Ranh giới giữa mặt đường với bó vỉa, vỉa hè hoặc lề |
| `traffic_light` | Rectangle | Vỏ cụm đèn tín hiệu giao thông |
| `traffic_sign` | Rectangle | Từng tấm biển báo giao thông |

Xe và người nằm ngoài phạm vi gán. Khi chúng che một phần tử đường, bật `occluded` cho phần tử đó. Bỏ qua vạch qua đường, vạch dừng, mũi tên và chữ sơn với tư cách nhãn riêng trong batch này. Giờ, tốc độ, GPS, logo in đè, nắp capo, vết bẩn trên kính, bóng đổ và ảnh phản chiếu đều nằm ngoài phạm vi vẽ.

## 2. Vùng xe chạy được — `drivable`

1. **Bám đúng ranh giới mặt đường.** Phóng to ở góc cua, lối vào hẻm và chỗ tiếp giáp vỉa hè. Đặt biên polygon sát chân bó vỉa hoặc điểm chuyển rõ giữa mặt đường và lề. Khi mép đường bằng phẳng, dựa vào công năng và ranh giới nhìn thấy như gạch lát, dải sơn biên hoặc đường tiếp giáp nền. Đưa mép chưa xác định được vào review.
2. **Tách mặt đường với vùng bên cạnh.** Loại vỉa hè, bồn cây, dải phân cách, lề đất và dải đỗ xe riêng nếu thấy rõ ranh giới. Phần vạch sơn nằm trên mặt đường vẫn nằm trong polygon. Ở giao lộ hoặc hẻm không vạch, bám phần mặt đường có thể xác định được qua mép đường, đảo giao thông và phần đường dẫn vào nút.
3. **Dùng điểm vừa đủ.** Đoạn thẳng chỉ cần các điểm để giữ đúng biên. Đặt thêm điểm ở đoạn cong, chỗ thắt hẹp và góc gấp. Khép polygon trong khung hình, giữ các cạnh không tự cắt. Nếu hai vùng đã xác định tiếp giáp nhau, đặt chung đường biên để tránh khe hở hoặc chồng vùng.
4. **Xử lý phương tiện che mặt đường.** Nếu xe máy hoặc ô tô che trong lòng vùng mà hai mép đường vẫn rõ, giữ đường bao theo hình học mặt đường, không khoét theo thân xe và bật `occluded`. Nếu vật che làm mất cả mép, chỉ nối phần biên có đủ căn cứ từ hai đầu hoặc các frame kề. Đưa phần biên còn thiếu căn cứ vào review.
5. **Điền loại vùng theo task.** Nếu cấu hình dùng `direct` và `alternative`, gán `direct` cho vùng xe tiếp tục đi trong làn hiện tại. Gán `alternative` cho làn cùng chiều có thể chuyển sang. Làn ngược chiều nằm ngoài `alternative`.

## 3. Vạch làn và mép đường

- **`lane`.** Đi theo tâm nét sơn, từ gần camera ra xa. Dùng một polyline cho các nét đứt cùng một vạch. Giữ hình theo hướng cong thực tế và dừng ở điểm xa nhất còn đủ dấu hiệu. Với vạch mờ, dựa vào vệt sơn còn thấy và frame kề. Bỏ chỗ chỉ có vết nứt, đường vá nhựa hoặc bóng cây.
- **Thuộc tính vạch.** Khi task có các trường tương ứng, ghi màu sơn, nét liền hoặc đứt, vạch đơn hoặc đôi và vị trí so với làn đang đi. Nếu task biểu diễn vạch đôi bằng một polyline, đặt polyline ở trục giữa hai nét. Giữ cách xác định trái–phải theo hướng camera đi tới.
- **`road_curb`.** Vẽ theo chân bó vỉa tiếp giáp mặt đường. Trên đường không có bó vỉa, chỉ vẽ khi ranh giới giữa mặt đường và lề đủ rõ. Thêm điểm ở đoạn uốn cong hoặc mép đổi hướng. Giữ đường riêng cho vạch sơn nếu vạch và mép đường cùng xuất hiện.
- **Đoạn bị che.** Bật `occluded` khi xe che một đoạn vạch hoặc mép đường. Chỉ nối qua khoảng che nếu hai phần còn thấy cùng thuộc một phần tử và hướng nối rõ. Khi chưa xác định được, vẽ đến điểm cuối có căn cứ và ghi ca cần duyệt.

## 4. Đèn tín hiệu và biển báo

| Tình huống | Cách gán |
|---|---|
| Đèn có nhiều bóng trong cùng một vỏ | Vẽ một box sát bốn cạnh của vỏ cụm đèn. Bỏ cột, tay treo, dây điện và vùng ánh sáng loang xung quanh. Các cụm có vỏ riêng dùng box riêng. |
| Đèn đỏ, vàng, xanh hoặc khó đọc | Ghi `color` theo trạng thái nhìn thấy của cụm đèn tại frame đó. Phân biệt đèn tắt với trường hợp chói, mờ hoặc bị che khiến màu không đọc được. Dùng đúng giá trị đã cấu hình trong task. |
| Biển chính kèm tấm phụ hoặc nhiều biển cùng cột | Vẽ một box cho mỗi tấm biển nhìn đủ rõ. Ôm mép tấm biển, bỏ cột và giá đỡ. Xác định nhóm theo chức năng như cấm, hiệu lệnh, cảnh báo, chỉ dẫn hoặc biển phụ. |
| Biển hoặc đèn bị lá cây, xe hay người che | Nếu còn nhận ra đối tượng, vẽ box sát phần nhìn thấy và bật `occluded`. Nếu nhóm biển hoặc màu đèn chưa xác định được, ghi ca cần duyệt. |
| Biển ở mép ảnh, quay lưng hoặc dễ nhầm với quảng cáo | Giới hạn box ở mép ảnh. Dùng thuộc tính cắt mép nếu task có cấu hình. Ghi review đối với biển quay lưng hoặc chi tiết chưa đủ để xác nhận. Bỏ bảng quảng cáo, màn hình và ảnh phản chiếu. |

Điền tên trường và giá trị theo cấu hình **Road v2.0** trong CVAT. Màu hiển thị của lớp trên CVAT dùng để xem lớp phủ. Chọn nhãn theo phần tử nhìn thấy.

## 5. Gán theo track trong video

1. **Bắt đầu và giữ ID.** Mở track ở frame đầu tiên đủ căn cứ để gán. Giữ một ID cho cùng phần tử khi camera đổi góc, khoảng cách hoặc kích thước hình vẽ thay đổi.
2. **Che kín tạm thời.** Ẩn hình trong khoảng che kín theo cấu hình của task. Khi phần tử xuất hiện lại, giữ ID nếu vị trí tương đối và các mốc xung quanh đủ để xác nhận. Khi chưa chắc là cùng phần tử, mở track mới lúc hiện lại và ghi ca cần duyệt.
3. **Ra khỏi khung.** Kết thúc track ở frame đầu tiên phần tử đã ra hẳn. Khi vẫn thấy một phần ở mép, giữ track và giới hạn hình vẽ trong ảnh.
4. **Keyframe và thuộc tính.** Đặt keyframe tại chỗ biên đổi rõ, hai đầu đoạn che và frame màu đèn thực sự đổi. Rà các frame nội suy để sửa hình trượt khỏi mép hoặc tâm vạch. Tắt `occluded` khi vật che đã đi qua.

## 6. Quy trình gán và kiểm trước khi xuất

1. Mở đúng job, kiểm danh sách nhãn và thứ tự frame. Gán polygon `drivable` trước, rồi kiểm vạch, mép đường, biển và đèn. Giảm độ đậm lớp phủ khi rà đường biên và phóng to các cụm đèn hoặc biển nhỏ.
2. **Lượt kiểm hình.** Rà cả frame để tìm nhãn sót hoặc trùng. Kiểm polygon tự cắt, khe hở hoặc vùng chồng ở biên tiếp giáp, polyline lệch tâm và box lấy thừa nền.
3. **Lượt kiểm video.** Xem lại các đoạn chuyển màu, vào hoặc ra khỏi khung và che khuất. Kiểm ID, keyframe và trạng thái `occluded` trên các frame liền kề.
4. Ghi ca cần reviewer chốt theo mẫu `clip | frame | nhãn | phần nhìn thấy | câu hỏi cần chốt`. Ví dụ `C06 | f08 | lane | vẫn thấy vệt sơn ở hai phía xe máy | có đủ căn cứ nối cùng vạch không?`. Nếu đính kèm ảnh vào form hoặc bảng chung, làm mờ mặt và biển số nhìn rõ, đồng thời che GPS in trên hình.
5. Lưu job và xuất theo **CVAT for video 1.1**.
