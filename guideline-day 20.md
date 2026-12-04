# Guideline CVAT — Gán nhãn đối tượng trên đường phố Việt Nam

| Thông tin | Giá trị |
|---|---|
| Phiên bản | `v0.2` · Bản mẫu Day 20 |
| Mục đích | Tạo dữ liệu phát hiện người và phương tiện từ ảnh hoặc khung hình video đường phố |
| Kiểu hình học | Bounding box chữ nhật song song với mép ảnh, ôm phần đối tượng nhìn thấy |
| Dự án / bộ dữ liệu | Day 20 · Xem mục Nguồn video · `[điền độ phân giải ảnh dùng để gán và link CVAT]` |
| Người soạn / người duyệt | `[điền tên hoặc mã thành viên]` |
| Định dạng bàn giao | `[điền đúng định dạng và phiên bản theo đề bài]` |

> Danh sách nhãn và ngưỡng kích thước dưới đây là cấu hình mẫu. Dùng tên nhãn, ngưỡng và định dạng của đề bài nếu đã được quy định. Chốt các mục `[điền]` trước khi chia job và dùng cùng một phiên bản guideline trong cả lô.

## Nguồn video

| Video | Kênh YouTube | Địa điểm theo tiêu đề | Giấy phép theo thông tin được cung cấp |
|---|---|---|---|
| [Da Nang City Drive 4K \| Relaxing ASMR Drive Through Vietnam](https://youtu.be/xEk8hHKcA3k) | Cait & Ky In The Sky | Đà Nẵng | Giấy phép chuẩn của YouTube (Standard YouTube License) |
| [Driving Hanoi 4K - Sunny Winter Drive - Vietnam](https://youtu.be/6JuxWcAf-wM) | Vietnam Silent Routes | Hà Nội | Giấy phép chuẩn của YouTube (Standard YouTube License) |

Tiêu đề và kênh đã được đối chiếu qua YouTube. Giấy phép của từng video được ghi theo thông tin người cung cấp link và chưa được xác minh độc lập. Giấy phép chuẩn áp dụng trong phạm vi YouTube cho phép. Nếu dự án cần trích khung hình đưa vào CVAT hoặc phát hành bộ dữ liệu ảnh, xác nhận quyền sử dụng cho mục đích đó. [Các loại giấy phép trên YouTube](https://support.google.com/youtube/answer/2797468?hl=vi) · [Điều khoản dịch vụ YouTube](https://www.youtube.com/t/terms?hl=vi)

## 1. Phạm vi gán nhãn

- Rà toàn bộ khung hình, gồm lòng đường, vỉa hè, dải phân cách, làn ngược chiều và khu vực đỗ xe nhìn thấy trong ảnh. Xe đang chạy, dừng đèn đỏ hoặc đỗ đều có thể được gán.
- Gán đối tượng thật thuộc danh sách nhãn, đủ kích thước và có dấu hiệu nhìn thấy để xác định lớp. Gán cả đối tượng nằm sát mép ảnh nếu đạt các điều kiện này.
- Bỏ qua hình in, màn hình, tượng, đồ chơi, ảnh phản chiếu, bóng đổ và phần thân của phương tiện gắn camera. Trong cùng khung hình, vẫn gán đối tượng thật nếu đối tượng đó xuất hiện trực tiếp.
- Bản mẫu tập trung vào người và phương tiện. Biển báo, đèn tín hiệu, vạch đường, vỉa hè, vật cản và động vật nằm ngoài danh sách nhãn bên dưới.

## 2. Danh sách nhãn

| Nhãn mẫu | Đối tượng được gán | Ranh giới lớp |
|---|---|---|
| `pedestrian` | Người đi, chạy, đứng, ngồi hoặc làm việc ngoài phương tiện. Người đang dắt xe máy hoặc xe đạp cũng thuộc lớp này. | Người còn ngồi trên yên khi xe dừng thuộc `rider`. Người trong khoang kín được xử lý theo R07. |
| `rider` | Từng người đang ngồi hoặc đứng trên xe máy hay xe đạp để di chuyển, gồm người điều khiển và người được chở. | Người đứng cạnh xe hoặc đang dắt xe thuộc `pedestrian`. |
| `motorcycle` | Xe máy, xe tay ga, mô tô, xe số và xe máy điện nhận ra được qua hình dáng. | Người, hàng chở và xe máy khác ở phía sau là đối tượng riêng hoặc ngoài phạm vi box. |
| `bicycle` | Xe đạp thường và xe đạp điện nhận ra được qua bàn đạp hoặc khung xe đạp. | Với xe điện khó phân biệt, chuyển reviewer khi góc nhìn chưa cho thấy dấu hiệu đủ rõ. |
| `car` | Ô tô con, SUV, taxi, MPV, van chở khách có cửa kính dọc thân và pickup có thùng thấp nguyên bản. | Pickup lắp thùng kín hoặc thùng chuyên dụng thuộc `truck` theo cấu hình mẫu. |
| `truck` | Xe tải thùng kín, xe tải thùng hở, xe bồn, đầu kéo, van chở hàng thân kín và pickup đã lắp thùng chuyên dụng. | Với đầu kéo kéo sơ-mi rơ-moóc, dùng R09 để xác định box. Xe khách và xe buýt thuộc `bus`. |
| `bus` | Xe buýt, xe khách và minibus có thân chuyên chở khách, nhận ra qua dáng thân, dãy cửa sổ khoang khách hoặc cửa lên xuống. | Van gia đình và MPV thuộc `car`. Màu sơn hoặc logo riêng lẻ chưa đủ để phân lớp. |

Xích lô, xe ba gác, xe lăn, xe đẩy hàng và xe điện đứng nằm ngoài bảy nhãn mẫu. Vẫn xét người đi bộ bên cạnh hoặc người đang đẩy các phương tiện này. Nếu đề bài dùng một lớp `person` bao gồm cả người đi bộ và người đi xe, dùng `person` cho cả hai nhóm. Nếu đề chỉ có `car`, `truck`, `pedestrian`, giữ định nghĩa của ba lớp theo đề và bỏ qua các lớp còn lại. Với bộ nhãn ba lớp theo Day 19, người đang ngồi trên xe máy hoặc đạp xe nằm ngoài `pedestrian`.

## 3. Quy tắc vẽ bounding box

| Mã | Quy tắc | Cách áp dụng |
|---|---|---|
| R01 | Một đối tượng, một box | Vẽ hình chữ nhật nhỏ nhất bao trọn các phần nhìn thấy của đối tượng. Xét từng cá thể trong cụm. Box của hai đối tượng có thể giao nhau. |
| R02 | Bám theo biên thật | Phóng to để căn bốn cạnh. Với xe, tính thân, bánh, cản và gương gắn liền đang thấy. Bỏ ăng-ten mảnh, bóng đổ, hàng chở rời và phụ kiện nhô tạm thời. Với người, tính quần áo đang mặc và mũ đang đội. Bỏ ô, túi xách, đồ đang cầm và phương tiện. |
| R03 | Bị vật khác che | Gán nếu còn xác định được lớp. Nếu hai mảnh nhìn thấy thuộc cùng một cá thể, vẽ một box bao cả hai mảnh. Khoảng giữa box có thể chứa vật che. Dừng các cạnh tại phần nhìn thấy xa nhất của đối tượng. |
| R04 | Bị cắt bởi mép ảnh | Căn box đến mép ảnh nơi đối tượng bị cắt. Một đối tượng có thể vừa bị vật khác che vừa bị cắt bởi mép ảnh. |
| R05 | Kích thước tối thiểu | Ngưỡng mẫu là chiều cao phần box nhìn thấy **từ 16 px**, đo trên ảnh gốc. Box cao đúng 16 px được xét. Box dưới 16 px được bỏ qua theo cấu hình mẫu. Đạt ngưỡng vẫn cần nhận ra được lớp. Mọi ngưỡng theo lớp hoặc bộ dữ liệu do đề bài quy định được ưu tiên. |
| R06 | Nhận diện trong điều kiện khó | Với mưa, ngược sáng, mất nét hoặc ban đêm, phóng to và dựa vào phần cấu trúc còn thấy. Chỉ một chấm đèn, một đốm màu hoặc một mảnh bánh chưa đủ để gán lớp. Ghi ca cần duyệt khi còn đủ dấu hiệu để nghi ngờ có đối tượng thuộc phạm vi. |
| R07 | Người và phương tiện | Vẽ riêng box phương tiện và từng người đủ điều kiện. Box người bám theo người, kể cả khi chân bị thân xe che. Người trong khoang kín như ô tô, xe tải hoặc xe buýt nằm ngoài phạm vi gán người. |
| R08 | Cụm chen dày | Tách từng cá thể còn nhận diện được. Phần xa không tách được thì bỏ qua trong cấu hình mẫu. Chỉ vẽ vùng bỏ qua nếu đề bài có nhãn hoặc cơ chế dành riêng cho vùng đó. |
| R09 | Xe ghép hoặc chở phương tiện | Với đầu kéo, lấy phần đầu kéo nhìn thấy và bỏ sơ-mi rơ-moóc khỏi box theo cấu hình mẫu. Với xe cứu hộ hoặc xe chở xe, gán xe chở và xét từng xe thật được chở nếu đủ rõ và đủ kích thước. Lấy biên xe chở theo kết cấu của chính nó. |
| R10 | Toàn bộ đối tượng khuất | Khi frame không có phần đối tượng nhìn thấy, để frame đó không có box cho đối tượng. Với video có yêu cầu track, xử lý trạng thái khuất theo mục 6. |

**Ví dụ căn box** — Hai phần của cùng một xe máy nhìn thấy ở hai phía cột điện. Mép trái xa nhất ở `x=104`, mép phải ở `x=158`, mép trên ở `y=72` và mép dưới ở `y=119`. Dùng một box với bốn cạnh đó và đánh dấu bị che nếu task có thuộc tính tương ứng.

## 4. Thuộc tính và cách ghi ca khó

Áp dụng các thuộc tính sau khi task có cấu hình tương ứng. Dùng đúng tên và kiểu giá trị đã chốt trong CVAT.

| Thuộc tính mẫu | Khi nào bật |
|---|---|
| `occluded` | Một phần đối tượng ở trong khung bị vật khác che. Ví dụ, thân xe máy bị ô tô phía trước che, vẫn thấy đầu xe và bánh sau. |
| `truncated` | Mép khung hình cắt mất một phần đối tượng. Ví dụ, bánh trước khuất khỏi ảnh vì xe đi qua mép trái. |
| `needs_review` | Có thể xác định đối tượng để tạo box nhưng còn phân vân lớp, biên hoặc thuộc tính. Nếu chưa đủ căn cứ tạo box, ghi vấn đề ở cấp frame theo quy trình của nhóm. |

Khi gặp ca khó mới, ghi ID job, số frame, vị trí trong ảnh, mã quy tắc và câu hỏi cụ thể. Nếu có ảnh minh họa đúng và sai, lưu tên hoặc link của cả hai để reviewer và annotator đối chiếu.

## 5. Ví dụ trên đường phố Việt Nam

| Tình huống | Cách gán | Quy tắc |
|---|---|---|
| Một xe máy chở hai người lớn và một trẻ em | Gán `motorcycle` và tối đa ba `rider`, xét độ rõ và kích thước của từng người. Nếu chỉ thấy một đốm màu sau lưng người lớn, đưa ca nghi vấn vào review. | R01, R05, R07 |
| Xe máy dừng đèn đỏ, người lái chống chân | Gán một `motorcycle` và một `rider` vì người vẫn ngồi trên yên. Khi người xuống và dắt xe, gán `pedestrian` cho người và `motorcycle` cho xe nếu cả hai hợp lệ. | R07 |
| Tài xế giao hàng có thùng lớn phía sau xe | Gán `rider` cho người và `motorcycle` cho xe. Căn box xe theo thân, bánh và bộ phận gắn liền theo R02, loại thùng giao hàng rời khỏi biên. | R02, R07 |
| Xe máy đi qua sau ô tô, chỉ thấy đầu xe và bánh sau | Nếu hai phần rõ ràng thuộc cùng một xe, vẽ một `motorcycle` bao cả hai phần. Nếu nghi là hai xe khác nhau, ghi ca cần duyệt. | R03 |
| Xe máy đỗ sát nhau trên vỉa hè | Phóng to và tách từng xe còn nhận diện được. Phần cụm phía sau không phân biệt được thì xử lý theo R08. | R01, R08 |
| Xe buýt chen giữa dòng xe, thân dài bị cắt ở mép phải | Gán `bus` nếu dáng thân hoặc cấu trúc khoang khách đủ rõ. Căn box đến mép phải và bật `truncated` nếu có thuộc tính. | R04, R06 |
| Ô tô đỗ bên lề, chỉ lộ một phần gương và thân | Gán `car` khi phần nhìn thấy đủ xác nhận lớp và đủ kích thước. Nếu chỉ thấy gương rời khỏi ngữ cảnh, ghi ca cần duyệt khi có căn cứ. | R03, R05, R06 |
| Người bán hàng đứng dưới ô cạnh xe đẩy | Gán `pedestrian` theo phần người nhìn thấy. Để ô và xe đẩy nằm ngoài biên box người. | R02, R03 |
| Sau mưa, mặt đường phản chiếu một xe có thật trong ảnh | Gán xe thật một lần. Bỏ ảnh phản chiếu trên mặt đường. | Phạm vi, R01 |
| Xe đạp điện nhìn nghiêng, thấy rõ bàn đạp và khung xe đạp | Gán `bicycle` theo dấu hiệu nhìn thấy. Với xe điện nhìn từ sau, nếu thiếu dấu hiệu phân biệt thì ghi frame cho reviewer. | R06, danh sách nhãn |
| Người đi bộ ló ra giữa hai ô tô đang đỗ | Gán `pedestrian` nếu thấy đủ phần cơ thể để xác định người và đạt ngưỡng. Chỉ bao phần nhìn thấy giữa hai xe. | R03, R05 |
| Video đang chạy ban đêm, chỉ có hai đèn sau ở xa | Xét dáng thân hoặc cấu trúc xe quanh đèn. Nếu frame chỉ có hai đốm sáng và thiếu dấu hiệu phân lớp, bỏ qua hoặc ghi ca cần duyệt nếu có căn cứ. | R06 |

## 6. Video có yêu cầu theo dõi đối tượng

- Giữ cùng ID khi còn nhận ra đó là cùng một đối tượng qua các frame. Đặt điểm chỉnh box khi đối tượng đổi hướng, đổi kích thước nhanh, bị che hoặc xuất hiện lại.
- Kiểm các frame giữa hai điểm chỉnh. Sửa các frame mà box trượt sang người hoặc xe bên cạnh, rộng quá ở đoạn bị che, hoặc vượt ra ngoài ảnh.
- Khi đối tượng khuất hoàn toàn, đánh dấu ngoài vùng quan sát cho đoạn khuất theo cấu hình track. Khi xuất hiện lại, nối cùng ID nếu diễn biến trước và sau đủ xác nhận. Chuyển reviewer nếu có nhiều đối tượng tương tự cùng xuất hiện tại vị trí đó.
- Khi đối tượng ra khỏi khung hình, kết thúc đoạn theo dõi tại lần ra khỏi khung. Mẫu này bắt đầu ID mới nếu đối tượng trở lại sau khi đã rời khung. Dùng quy ước riêng của đề nếu yêu cầu nối ID giữa các lần vào khung.
- Nếu cấu hình lưu một nhãn cho cả track, kết thúc track `rider` ở frame cuối người còn ngồi trên xe và bắt đầu track `pedestrian` ở frame đầu người đã xuống xe. Nếu đề dùng nhãn chung `person`, giữ cùng track cho người đó khi xác định được danh tính qua các frame.
- Nếu dự án chỉ yêu cầu gán từng ảnh hoặc từng frame độc lập, áp dụng R01–R10 cho mỗi frame.

## 7. Quy trình gán, kiểm và bàn giao

### Annotator

1. Rà danh sách nhãn của task và làm thử chung một nhóm ảnh có ca che khuất, xe máy chở người và xe sát mép. Thống nhất những chỗ hai người gán khác nhau trước khi chia lô chính.
2. Quét toàn khung từ trái sang phải, gồm vùng xa, mép ảnh và bóng râm. Với pre-label, rà cả ảnh trống, bổ sung box thiếu, sửa lớp hoặc biên và xóa box thừa.
3. Kiểm box sau khi vẽ. So lại bốn cạnh ở chế độ phóng to, kiểm thuộc tính và ghi lại ca cần reviewer quyết định.
4. Đánh dấu đã rà cả frame không có đối tượng hợp lệ. Nếu phải sửa sau khi rà, kiểm lại frame trước khi bàn giao.

### Reviewer

| Nhóm lỗi | Nội dung cần kiểm |
|---|---|
| Thiếu hoặc thừa | Sót xe và người ở mép, trong vùng tối hoặc sau vật che. Gán thừa phản chiếu, đối tượng ngoài phạm vi hoặc box trùng. |
| Sai lớp | Nhầm `rider` với `pedestrian`, `motorcycle` với `bicycle`, hoặc `car` với `truck`. |
| Sai hình học | Box lỏng, cắt phần đối tượng đang nhìn thấy, gộp hai đối tượng, kéo box theo bóng hoặc suy đoán phần ngoài ảnh. |
| Sai thuộc tính hoặc ID | Bỏ sót che khuất, cắt mép hoặc đổi nhầm ID giữa hai đối tượng trong video. |

**Tiêu chí nghiệm thu** — `[điền cách lấy mẫu, số frame cần kiểm, lỗi phải sửa và ngưỡng chấp nhận]`. Nếu dùng tỷ lệ frame lỗi, tính `số frame có ít nhất một lỗi / số frame đã kiểm × 100%`. Ghi loại lỗi, số frame bị ảnh hưởng và kết quả kiểm lại sau khi sửa.

### Bàn giao

1. Xử lý hoặc ghi kết luận cho các ca cần duyệt. Đối chiếu số frame đã rà với danh sách được giao.
2. Xuất đúng định dạng và tùy chọn ảnh, thuộc tính hoặc track theo đề bài. Kiểm tệp xuất có đúng tên lớp và hình học trên một vài frame đại diện. Đối chiếu ảnh trống với bộ đếm review trong CVAT nếu định dạng xuất không ghi riêng những ảnh đó.
3. Ghi phiên bản guideline, định dạng xuất, số frame đã rà, số box theo lớp nếu có và quyết định về các ca đã thống nhất.

## 8. Mẫu ghi quyết định và lịch sử thay đổi

| Job / frame | Vị trí | Ca cần duyệt | Mã quy tắc | Quyết định / lý do | Phiên bản |
|---|---|---|---|---|---|
| `[link đến frame]` | Góc phải dưới | Xe nhìn từ sau, chưa phân biệt xe gắn máy điện với xe đạp điện | R06 | `[reviewer ghi lớp và dấu hiệu dùng để quyết định]` | `[v0.1]` |

| Phiên bản | Thay đổi | Phạm vi áp dụng lại |
|---|---|---|
| `v0.1` | Bản mẫu cho ảnh và video đường phố Việt Nam. | `[điền bộ dữ liệu hoặc job áp dụng]` |
| `v0.2` | Bổ sung hai nguồn video Đà Nẵng và Hà Nội cùng thông tin giấy phép. | Mục Nguồn video |
