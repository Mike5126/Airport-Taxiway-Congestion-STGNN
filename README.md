# Airport Taxiway Congestion Prediction and Detection Using Spatio-Temporal Graph Neural Networks (ST-GNN)

**Phát hiện và dự báo ùn tắc trên mạng lưới đường lăn sân bay bằng mạng nơ-ron đồ thị không gian – thời gian**

*Nghiên cứu trường hợp: Cảng hàng không quốc tế Nội Bài (HAN / VVNB), Việt Nam.*

| Thông tin nghiên cứu | Nội dung |
|---|---|
| Lĩnh vực | Trí tuệ nhân tạo, khoa học dữ liệu, giao thông hàng không |
| Đơn vị dự báo | Từng đoạn đường lăn có độ phủ dữ liệu đáng tin cậy |
| Khoảng thời gian nghiên cứu dự kiến | 01/09/2026 – 30/11/2026 (91 ngày) |
| Độ phân giải mô hình | 1 phút |
| Đầu vào / chân trời dự báo | 30 phút lịch sử / 5, 10, 15 phút tương lai |
| Phương pháp | ST-GNN; thiết kế thử nghiệm chính: GCN + GRU |
| Trạng thái | Đề cương và thu thập dữ liệu; chưa có kết quả huấn luyện đã kiểm chứng |

> Đây là README phục vụ hồ sơ nghiên cứu khoa học và quản lý repository. Các cấu hình, kiến trúc và giả thuyết dưới đây là phương án nghiên cứu; số liệu sơ bộ chỉ được báo cáo khi có căn cứ. Không sử dụng hệ thống này để trực tiếp điều hành hàng không.

## Mục lục

- [1. Tóm tắt nghiên cứu](#1-tóm-tắt-nghiên-cứu)
- [2. Bối cảnh và mục tiêu](#2-bối-cảnh-và-mục-tiêu)
- [3. Phạm vi và đóng góp kỳ vọng](#3-phạm-vi-và-đóng-góp-kỳ-vọng)
- [4. Nguồn dữ liệu và chất lượng](#4-nguồn-dữ-liệu-và-chất-lượng)
- [5. Phương pháp tiền xử lý](#5-phương-pháp-tiền-xử-lý)
- [6. Đồ thị và xây dựng đặc trưng](#6-đồ-thị-và-xây-dựng-đặc-trưng)
- [7. Xác định nhãn ùn tắc](#7-xác-định-nhãn-ùn-tắc)
- [8. Kiến trúc ST-GNN](#8-kiến-trúc-st-gnn)
- [9. Thiết kế thực nghiệm](#9-thiết-kế-thực-nghiệm)
- [10. Sản phẩm và ứng dụng](#10-sản-phẩm-và-ứng-dụng)
- [11. Cấu trúc repository và tái lập](#11-cấu-trúc-repository-và-tái-lập)
- [12. Tiến độ và giới hạn](#12-tiến-độ-và-giới-hạn)
- [13. Tài liệu tham khảo](#13-tài-liệu-tham-khảo)

## 1. Tóm tắt nghiên cứu

Ùn tắc trên mạng đường lăn có thể làm tăng thời gian chờ, thời gian lăn và mức tiêu thụ nhiên liệu. Do mạng đường lăn có cấu trúc kết nối, trạng thái lưu thông của một đoạn có thể ảnh hưởng đến các đoạn lân cận. Phương pháp chỉ khai thác chuỗi thời gian độc lập có thể không biểu diễn đầy đủ mối quan hệ này.

Nghiên cứu đề xuất sử dụng dữ liệu giám sát hàng không ADS-B từ OpenSky Network, dữ liệu khí tượng METAR và hình học mạng đường lăn để xây dựng tập dữ liệu không gian – thời gian tại Nội Bài. Tọa độ máy bay được gán vào từng đoạn đường lăn bằng map matching, sau đó tổng hợp thành đặc trưng theo phút. Mỗi đoạn trở thành một node trong line graph. ST-GNN học thông tin lân cận trên đồ thị và diễn biến 30 phút lịch sử để ước lượng mức độ ùn tắc tại ba chân trời 5, 10 và 15 phút. Mô hình được so sánh với các baseline phi đồ thị và đánh giá tác động của thời tiết, độ phủ dữ liệu và thông tin luồng máy bay đến/đi. Do chưa có nhãn ùn tắc vận hành chính thức, mục tiêu thực nghiệm ban đầu là dự báo nhãn proxy được xây dựng và kiểm định từ dữ liệu quan sát.

Sản phẩm kỳ vọng là pipeline nghiên cứu có thể tái lập, báo cáo đánh giá định lượng và dashboard minh họa cảnh báo sớm trên từng đoạn đường lăn.

**Từ khóa:** ADS-B, airport surface traffic, taxiway congestion, map matching, spatio-temporal graph neural network, METAR, multi-horizon forecasting.

![Quy trình nghiên cứu](docs/images/01_pipeline.png)

*Hình 1. Luồng nghiên cứu dự kiến từ dữ liệu đến mô hình và dashboard.*

## 2. Bối cảnh và mục tiêu

### 2.1. Bài toán thực tiễn

Máy bay đến sân bay phải rời đường băng và lăn về sân đỗ (taxi-in); máy bay đi phải rời sân đỗ, lăn ra đường băng và chờ cất cánh (taxi-out). Hai luồng có thể chia sẻ các đoạn đường lăn và nút giao. Khi năng lực khai thác, thời tiết hoặc phân bố lưu lượng thay đổi, trạng thái đông đúc có thể xuất hiện và lan truyền trên mạng.

Các nghiên cứu về dự báo thời gian lăn [1] và mô hình đồ thị cho giao thông [2, 3] là cơ sở tham khảo. Đề tài này chuyển trọng tâm sang trạng thái ùn tắc theo **đoạn đường lăn và từng phút**, thay vì chỉ dự báo tổng thời gian lăn của một chuyến bay.

### 2.2. Mục tiêu tổng quát

Xây dựng và đánh giá mô hình ST-GNN nhằm phát hiện trạng thái hiện tại và dự báo nguy cơ ùn tắc trong ngắn hạn trên các đoạn đường lăn có đủ dữ liệu quan sát tại Nội Bài.

### 2.3. Mục tiêu cụ thể

1. Xây dựng bộ dữ liệu ADS-B mặt đất có kiểm định chất lượng, kết hợp METAR và mạng đường lăn.
2. Tái dựng quỹ đạo, tính vận tốc khi thiếu và gán vị trí vào đoạn đường lăn.
3. Xây dựng đồ thị kết nối và đặc trưng giao thông theo phút; thiết kế nhãn proxy ùn tắc có mask chất lượng.
4. Phát triển mô hình dự báo đa chân trời, so sánh với baseline và thực hiện ablation study.
5. Trực quan hóa kết quả, sai số và độ tin cậy trên dashboard nghiên cứu.

### 2.4. Câu hỏi và giả thuyết nghiên cứu

| Câu hỏi | Giả thuyết / cách kiểm định |
|---|---|
| RQ1. ADS-B mặt đất có đủ độ phủ để phân tích ở cấp đoạn không? | Đánh giá coverage theo giờ, đoạn và tính liên tục của quỹ đạo; chưa giả định đủ độ phủ. |
| RQ2. Quan hệ đồ thị có giúp cải thiện dự báo? | So sánh GCN + GRU với GRU/LSTM phi đồ thị trên cùng tập dữ liệu. |
| RQ3. Thời tiết có mang thêm thông tin dự báo? | So sánh mô hình có và không METAR, đặc biệt theo nhóm tầm nhìn/thời tiết. |
| RQ4. Luồng máy bay đến/đi có cải thiện dự báo sớm? | Thí nghiệm mở rộng nếu có đủ dữ liệu và nhận diện được máy bay tiếp cận một cách đáng tin cậy. |

Không mặc định các giả thuyết là đúng. Kết quả âm tính hoặc không đủ dữ liệu cũng cần được báo cáo.

## 3. Phạm vi và đóng góp kỳ vọng

### 3.1. Phạm vi không gian, thời gian

- Sân bay nghiên cứu: Nội Bài (VVNB); phạm vi truy vấn ban đầu là vĩ độ 21.19–21.25, kinh độ 105.76–105.85. Bounding box chỉ phục vụ lọc dữ liệu, không phải ranh giới chính thức của sân bay.
- Đơn vị không gian: đoạn đường lăn giữa các nút giao, chia nhỏ thêm nếu có căn cứ về chiều dài và độ phủ. Không đồng nhất một tên taxiway với một node duy nhất.
- Khoảng thời gian dự kiến: `[2026-09-01 00:00, 2026-12-01 00:00)` theo giờ Việt Nam (UTC+7).
- Tần suất dữ liệu gốc: bản ghi trạng thái có mốc giây nhưng cập nhật vị trí thực tế không đều. Độ phân giải mô hình: 1 phút.
- Đường băng, sân đỗ và taxilane được dùng làm lớp hỗ trợ phân loại; không tự động coi mọi hoạt động mặt đất là ùn tắc đường lăn.

### 3.2. Máy bay hạ cánh có được tính đến không?

![Luồng máy bay đến và đi](docs/images/02_arrival_departure.png)

*Hình 2. Taxi-in và taxi-out đều thuộc bài toán lưu thông mặt đất; sơ đồ khái niệm.*

Dữ liệu đang thu thập sử dụng `onground = TRUE`, vì vậy có thể chứa cả máy bay sau hạ cánh và trước cất cánh nếu nhận được tín hiệu. Tuy nhiên, trường này không phân biệt taxi-in, taxi-out, máy bay đang đỗ hay đang trên đường băng. Mô hình cơ sở sử dụng cả hai luồng quan sát được mà không buộc phân loại khi thông tin chưa đủ.

Hướng mở rộng là thu thập thêm dữ liệu airborne của máy bay đang tiếp cận, nhận diện quỹ đạo đến và ước lượng số máy bay dự kiến gia nhập mạng đường lăn. Đây là đặc trưng ngoại sinh, không thay đổi mục tiêu dự báo theo đoạn. Dữ liệu airborne và thuật toán phân loại luồng chưa được xác nhận hoàn thành.

### 3.3. Đóng góp dự kiến

| Khía cạnh | Đóng góp dự kiến |
|---|---|
| Dữ liệu | Quy trình tích hợp ADS-B, METAR và hình học đường lăn ở một sân bay Việt Nam. |
| Phương pháp | Biểu diễn từng đoạn thành node; xử lý cập nhật vị trí lặp, thiếu tốc độ và thiếu quan sát một cách tường minh. |
| Mô hình | Dự báo đa chân trời và kiểm định giá trị của graph, thời tiết, luồng đến/đi. |
| Ứng dụng | Dashboard minh họa trạng thái và cảnh báo theo đoạn, kèm độ tin cậy dữ liệu. |

Đây là hướng đóng góp cần chứng minh bằng tổng quan tài liệu và thực nghiệm; không tuyên bố là nghiên cứu đầu tiên hoặc vượt trội khi chưa có bằng chứng.

## 4. Nguồn dữ liệu và chất lượng

### 4.1. Các nguồn dữ liệu

| Nguồn | Nội dung | Hiện trạng |
|---|---|---|
| [OpenSky – Historical Data](https://opensky-network.org/data/) | `state_vectors_data4` qua Trino; `position_data4` là nguồn ứng viên bổ sung tốc độ mặt đất | Đã truy cập và kiểm tra mẫu 1 ngày; chưa kiểm định đủ 91 ngày |
| [IEM METAR – Vietnam](https://mesonet.agron.iastate.edu/request/download.phtml?network=VN__ASOS) | Trạm VVNB; bản tin routine/special, thời tiết quan trắc tại sân bay | Đã xác định nguồn và schema; chưa kiểm tra đủ 91 ngày |
| [OpenStreetMap](https://www.openstreetmap.org/) / AIP Việt Nam | Hình học đường lăn, đường băng, sân đỗ, nút giao | Cần thu thập và đối chiếu đúng thời kỳ nghiên cứu |
| [OpenSky REST API](https://openskynetwork.github.io/opensky-api/rest.html) | Quan sát gần thời gian thực | Tùy chọn demo; cần kiểm tra quyền, hạn mức và độ phủ |
| OpenSky airborne (mở rộng) | Độ cao, tốc độ, hướng và quỹ đạo máy bay tiếp cận | Chưa kiểm chứng |

### 4.2. Kế hoạch lấy dữ liệu ba tháng

| Tháng | Số ngày | Số giờ | Số bin một phút lý thuyết |
|---|---:|---:|---:|
| 09/2026 | 30 | 720 | 43.200 |
| 10/2026 | 31 | 744 | 44.640 |
| 11/2026 | 30 | 720 | 43.200 |
| **Tổng** | **91** | **2.184** | **131.040** |

Số bin lý thuyết không phải số quan sát thực tế. Các file theo giờ hỗ trợ tiếp tục tải sau lỗi, hạn chế truy vấn lại. Cần phân biệt lỗi truy vấn, file rỗng và giờ có dữ liệu nhưng không đủ điều kiện lọc. Log tháng 9 được cung cấp cho thấy ít nhất 34 giờ liên tiếp không có quan sát (28/09 00:00 đến 29/09 09:59, giờ VN); không suy luận sân bay ngừng hoạt động. Chưa có báo cáo tổng hợp cuối cùng của ba tháng.

### 4.3. Từ điển dữ liệu OpenSky (16 cột)

| Cột | Ý nghĩa / xử lý |
|---|---|
| `unix_time` | Mốc giây Unix của state vector. |
| `icao24` | Địa chỉ ICAO 24-bit, đọc dưới dạng chuỗi; không phải mã chuyến bay. |
| `callsign` | Nhận dạng chuyến bay phát qua thiết bị; có thể thiếu; không bắt buộc cho ST-GNN. |
| `latitude` | Vĩ độ WGS84 (độ). |
| `longitude` | Kinh độ WGS84 (độ). |
| `speed_mps` | Vận tốc mặt đất (m/s); kiểm chứng nếu có. |
| `heading` | Hướng track theo schema nguồn (độ); có thể thiếu. |
| `onground` | Cờ mặt đất; không đồng nghĩa đang lăn. |
| `lastposupdate` | Thời điểm cập nhật vị trí cuối (Unix giây); dùng cho vận tốc suy ra. |
| `lastcontact` | Thời điểm nhận tín hiệu cuối (Unix giây). |
| `airport` | Mã sân bay VVNB. |
| `timestamp_utc` | Mốc quan sát UTC, giữ trong raw. |
| `timestamp_vn` | Mốc quan sát UTC+7, time index chính. |
| `speed_knots` | Vận tốc theo knot; trùng đại lượng với `speed_mps`. |
| `position_age_s` | `unix_time - lastposupdate` (giây). |
| `contact_age_s` | `unix_time - lastcontact` (giây). |

### 4.4. Từ điển METAR và chuẩn hóa

| Trường IEM | Đặc trưng chuẩn hóa |
|---|---|
| `station`, `valid`, `metar` | Mã trạm, thời gian bản tin, bản tin gốc đối chiếu |
| `vsby` | Tầm nhìn: mile × 1609,344 → m |
| `sknt`, `gust` | Tốc độ gió/gió giật: knot × 0,514444 → m/s |
| `drct` | Hướng gió (độ), mã hóa sin/cos |
| `tmpf`, `dwpf` | Nhiệt độ/điểm sương: (°F − 32) × 5/9 → °C |
| `relh` | Độ ẩm tương đối (%) |
| `wxcodes` | Mã mưa, sương mù, giông; tách thành cờ có/không/không rõ |
| `skyc1`–`skyc4`, `skyl1`–`skyl4` | Lớp mây và độ cao đáy mây (ft × 0,3048 → m); có thể suy ra ceiling từ lớp BKN/OVC hoặc vertical visibility nếu có dữ liệu |
| `p01i`, `alti`, `mslp`, `feel`, các cột peak wind, ice, snow | Giữ ở raw, cân nhắc sau EDA. IEM không có lượng giáng thủy định lượng `p01i` cho trạm ngoài Mỹ theo mô tả nguồn [5]. |

Các đặc trưng METAR áp dụng chung ở cấp sân bay tại cùng một thời điểm. Không giả định có phép đo riêng cho từng đoạn. Không thay mã thiếu bằng trạng thái trời quang.

### 4.5. Kết quả kiểm tra sơ bộ (dữ liệu thực)

Nguồn: file mẫu `VVNB_ground_all.csv` ngày **15/11/2026**, được đọc và thống kê bằng Pandas khi chuẩn bị README. Đây không phải kết quả dự báo hay số liệu chính thức của sân bay.

| Chỉ số | Giá trị quan sát |
|---|---:|
| Số bản ghi / số cột | 99.855 / 16 |
| Số địa chỉ ICAO24 khác nhau | 220 |
| Số giờ có ít nhất một bản ghi | 24/24 |
| Bản ghi trùng `(icao24, unix_time)` | 0 |
| Bản ghi lặp `(icao24, lastposupdate)` | 58.596 |
| Cập nhật vị trí phân biệt | 41.259 |
| Thiếu `callsign` | 3.247 (3,25%) |
| Có `speed_mps` / có `heading` | 106 / 106 |
| Tỷ lệ thiếu mỗi cột tốc độ và hướng | 99,89% |
| Vận tốc báo cáo min–max (106 giá trị) | 41,00–87,53 m/s; cần kiểm chứng |
| Thiếu latitude / longitude | 0 / 0 |
| Phân vị 99% của kinh độ | khoảng 105,791461° |

![Phân bố mẫu dữ liệu theo giờ](docs/images/03_sample_hourly.png)

*Hình 3. Biểu đồ thống kê trực tiếp từ file mẫu; một bản ghi không phải một chuyến bay.*

**Hàm ý:** số bản ghi lớn không đảm bảo nhiều cập nhật độc lập hay đủ độ phủ mạng đường lăn. Tốc độ báo cáo rất thiếu, các giá trị còn lại tương đối cao và cần kiểm tra trạng thái chuyển tiếp. Tọa độ tập trung mạnh về một phần của phạm vi truy vấn. Chỉ chốt cấp đoạn sau khi chồng dữ liệu lên bản đồ và kiểm tra từng đoạn. Không ngoại suy các chỉ số trên thành chất lượng toàn bộ 91 ngày.

## 5. Phương pháp tiền xử lý

### 5.1. Data Cleaning và quản lý quỹ đạo

1. Giữ file raw bất biến; chuẩn hóa kiểu dữ liệu và timezone. Đọc `icao24` như chuỗi, kiểm tra tọa độ WGS84 bằng Python thay vì sửa file bằng Excel.
2. Kiểm tra phạm vi truy vấn, `onground`, độ cũ vị trí và tín hiệu. Script hiện tại giữ các quan sát có `position_age_s`, `contact_age_s` trong [0, 15] giây.
3. Loại trùng theo `(icao24, unix_time)` trong bảng quan sát. Với bảng quỹ đạo, loại cập nhật lặp theo `(icao24, lastposupdate)`; giữ bảng quan sát riêng để đánh giá coverage.
4. Sắp xếp theo ICAO24 và thời gian cập nhật; chia session khi có khoảng mất tín hiệu lớn hoặc quỹ đạo không liên tục. Không nối máy bay qua nhiều chuyến bay chỉ vì cùng ICAO24.
5. Giữ callsign thiếu, không forward-fill qua các session. Không dùng ICAO24 hoặc callsign như feature học máy trực tiếp.

### 5.2. Tính vận tốc khi thiếu

Ưu tiên kiểm tra surface ground speed trong `position_data4` (xác nhận schema và đơn vị theo [4]) và khớp với quỹ đạo dựa trên thời gian, địa chỉ và vị trí. Nếu không có phép đo phù hợp, ước lượng từ hai cập nhật vị trí thực sự liên tiếp:

$$
a=\sin^2\left(\frac{\phi_2-\phi_1}{2}\right)+\cos\phi_1\cos\phi_2\sin^2\left(\frac{\lambda_2-\lambda_1}{2}\right)
$$

$$
d=2R\arcsin(\sqrt{a}),\qquad v=\frac{d}{t_2-t_1}
$$

Trong đó tọa độ tính theo radian, bán kính Trái Đất $R\approx6\,371\,000$ m, thời gian lấy từ `lastposupdate` và $v$ tính bằng m/s. Thử khoảng cách thời gian 1–15 giây; đây là ngưỡng khởi tạo cần hiệu chỉnh. Vận tốc suy ra từ vị trí có sai số do nhiễu tọa độ, đặc biệt khi máy bay dừng hoặc lăn rất chậm. Có thể dùng khoảng dịch chuyển tích lũy hoặc làm mượt nhân quả và kiểm chứng bằng phép đo độc lập. Không nối qua khoảng trống dài. Ghi `speed_source = reported / derived / missing` và mask chất lượng. Không gán tốc độ thiếu bằng 0.

### 5.3. EDA và điều kiện đủ dữ liệu

| Phân tích | Đầu ra cần bàn giao |
|---|---|
| Temporal coverage | Heatmap ngày × giờ, số giờ lỗi/rỗng, khoảng mất dữ liệu liên tiếp. |
| Spatial coverage | Bản đồ điểm và quỹ đạo, độ phủ từng đoạn, mức sai số map matching. |
| Missingness | Tỷ lệ thiếu từng cột, tính liên tục và tuổi cập nhật. |
| Traffic pattern | Phân bố số máy bay quan sát, tốc độ và thời gian hiện diện theo giờ/ngày. |
| Weather | Độ đầy đủ bản tin, tầm nhìn, gió, mưa; tuổi thông tin khi ghép. |
| Label feasibility | Kiểm tra thủ công các tình huống lăn chậm, chờ bình thường, sân đỗ và hàng chờ. |

Chỉ chọn đoạn có đủ bằng chứng quan sát để tạo nhãn và đánh giá. Nếu cấp đoạn không khả thi, thu hẹp đồ thị hoặc chuyển sang cấp khu vực và báo cáo rõ thay đổi mục tiêu. Không tự gán giờ không quan sát thành trạng thái thông thoáng.

## 6. Đồ thị và xây dựng đặc trưng

### 6.1. Map Matching

![Map matching](docs/images/04_map_matching.png)

*Hình 4. Minh họa nguyên tắc gán điểm vào đoạn đường lăn trước khi tổng hợp.*

- Lấy hình học `aeroway=taxiway` và các lớp liên quan từ OSM; đối chiếu AIP cùng thời kỳ.
- Chuyển hình học sang CRS theo mét (UTM zone 48N, EPSG:32648 là lựa chọn phù hợp vị trí Nội Bài).
- Tách đoạn tại các nút giao, gán `segment_id` ổn định, lưu đường tim, độ dài và tọa độ đại diện tại giữa chiều dài.
- Tìm đoạn ứng viên theo khoảng cách, hướng và tính liên tục quỹ đạo. Xử lý riêng điểm gần ngã giao, điểm thuộc đường băng/sân đỗ, hoặc điểm không khớp; không ép toàn bộ điểm vào đoạn gần nhất.
- Kiểm tra thủ công mẫu quỹ đạo và ghi `match_distance_m`, `match_confidence`, `match_status` hoặc các chỉ số tương đương.

### 6.2. Line Graph

![Line graph](docs/images/05_line_graph.png)

*Hình 5. Chuyển đoạn đường lăn thành node trong đồ thị mô hình.*

Gọi $G=(V,E)$ là line graph, trong đó $V$ là tập đoạn đường lăn, $E$ biểu diễn các chuyển tiếp hợp lệ giữa hai đoạn. Ma trận kề $A$ có kích thước $N\times N$ với $N=|V|$.

- `A[i,j] = 1` nếu đoạn i kết nối và có chuyển tiếp được xác nhận đến đoạn j; ngược lại bằng 0.
- Baseline đồ thị vô hướng nếu chưa đủ thông tin hướng; mở rộng cạnh có hướng khi được kiểm chứng. Không nối chỉ vì các đường gần nhau về tọa độ.
- Lưu `nodes.csv`, `edges.csv`, `taxiway_segments.geojson`, `adjacency_matrix.npy`; thứ tự node phải nhất quán với tensor.

### 6.3. Tổng hợp theo phút

Nhóm theo `(minute, segment_id)` sau map matching. Một máy bay đi qua hai đoạn trong cùng phút có thể đóng góp vào cả hai. Tọa độ đại diện của node là cố định theo hình học đường lăn, không lấy trung bình lat/lon của tất cả máy bay.

Để nhất quán nhân quả, một bin một phút có dạng `[t−1 phút, t)` và được gắn nhãn thời gian kết thúc `t`. Khi tính từ `.dt.floor('min')`, cộng một phút nếu muốn lưu mốc kết thúc bin. Ví dụ các quan sát từ 07:59:00 đến trước 08:00:00 tạo đặc trưng tại 08:00.

| Feature | Định nghĩa đề xuất |
|---|---|
| `aircraft_count` | Số ICAO24 khác nhau được quan sát trên đoạn trong bin; không phải số đồng thời. |
| `mean_concurrent_count` | Số máy bay hiện diện đồng thời trung bình, chỉ ước lượng trên các tiểu khoảng đủ dữ liệu. |
| `avg_speed`, `speed_std` | Trung bình và độ phân tán vận tốc hợp lệ; cân bằng theo máy bay/thời gian để hạn chế bias do tần suất lấy mẫu. |
| `density` | `mean_concurrent_count / length_km` (máy bay/km). |
| `waiting_s` | Thời gian dừng/chậm ước lượng; quy ước theo máy bay hoặc tổng aircraft-seconds phải được ghi rõ. |
| `occupancy_rate` | Tỷ lệ thời gian có ít nhất một máy bay hiện diện trong phần bin quan sát đủ. |
| `length_m` | Độ dài đoạn cố định. |
| `hour_sin`, `hour_cos`, `day_of_week`, `is_weekend` | Đặc trưng thời gian UTC+7. |
| `visibility_m`, `wind_speed_mps`, `wind_sin`, `wind_cos`, `is_rain`, `is_fog`, ... | Đặc trưng METAR. |
| `observation_mask`, `speed_mask`, `weather_mask`, `weather_age_s` | Tách trạng thái quan sát và độ tin cậy. |

$$
\rho_{i,t}=\frac{\bar n_{i,t}}{L_i/1000},\qquad o_{i,t}=\frac{\text{thời gian có hiện diện quan sát được}}{\text{thời gian quan sát đủ tin cậy}}
$$

Không mặc định $\bar n$ bằng 0 khi không có tín hiệu. Nếu mẫu quá thưa, mask các chỉ số cần thông tin liên tục. Khi đưa vào tensor, chỉ impute theo quy tắc học từ train và giữ mask độc lập.

### 6.4. Ghép thời tiết và đặc trưng luồng đến/đi

Ghép METAR gần nhất đã có tại thời điểm dự báo bằng `merge_asof(direction='backward')`, đồng nhất UTC+7, giới hạn tuổi bản tin (thử 60–120 phút và kiểm định), sử dụng thời điểm bản tin thực sự khả dụng nếu có. Không dùng quan trắc tương lai. Nếu không biết độ trễ phát hành, ghi rõ giả định và thực hiện phân tích độ nhạy.

Đặc trưng mở rộng: `taxi_in_count`, `taxi_out_count`, `observed_arrivals`, `observed_departures`, `approaching_count`, `expected_arrivals_5min/10min/15min`. Chỉ tạo khi có thuật toán nhận diện được kiểm chứng. Dự kiến đến phải tính từ dữ liệu đã biết tại thời điểm t; không lấy số hạ cánh thực tế ở tương lai làm input.

### 6.5. Ví dụ schema cuối

| minute (UTC+7) | segment_id | aircraft_count | avg_speed (m/s) | visibility_m | mask | label |
|---|---|---:|---:|---:|---:|---|
| 08:00 | A01 | 3 | 5.1 | 10000 | 1 | 0 |
| 08:00 | A02 | 5 | 1.4 | 10000 | 1 | 2 |
| 08:01 | A01 | 4 | 3.2 | 10000 | 1 | 1 |
| 08:01 | A02 | — | — | 10000 | 0 | unknown |

*Số liệu giả lập để giải thích schema, không phải nhãn được suy ra từ dữ liệu thực.*

## 7. Xác định nhãn ùn tắc

OpenSky không cung cấp ground truth ùn tắc đường lăn. Nghiên cứu sử dụng nhãn proxy có giải thích, xây dựng từ tổ hợp tốc độ, mức hiện diện, thời gian chờ và tính kéo dài của trạng thái bất thường.

| Lớp | Diễn giải |
|---|---|
| 0 – Free flow | Trạng thái lưu thông bình thường so với baseline của đoạn, với dữ liệu đủ tin cậy. |
| 1 – Moderate | Có dấu hiệu đông hoặc chậm, chưa đủ bằng chứng ùn tắc kéo dài. |
| 2 – Congested | Tốc độ thấp kết hợp mức hiện diện/hàng chờ cao và kéo dài, có đủ bằng chứng. |
| Unknown / masked | Thiếu quan sát hoặc chưa phân biệt được hành vi; không dùng như nhãn 0. |

**Quy trình xây dựng quy tắc:**

1. Chỉ dùng train để ước lượng phân bố tốc độ và mật độ theo đoạn/nhóm đoạn đủ mẫu. Có thể thử ngưỡng phân vị thấp của tốc độ và cao của mật độ.
2. Kết hợp tiêu chí duy trì liên tiếp trong một số phút đã qua, với ngưỡng đề xuất được kiểm tra trên quỹ đạo. Không nhìn vào tương lai để gán nhãn hiện tại.
3. Kiểm tra tình huống chờ theo quy trình, dừng ở sân đỗ hoặc chờ đường băng; không mặc định tất cả là ùn tắc. Nếu chưa đủ bằng chứng, gán unknown.
4. Ghi định nghĩa, version ngưỡng và đánh giá độ nhạy; khóa quy tắc trước khi đánh giá test. Nếu có dữ liệu vận hành hoặc chuyên gia, dùng mẫu độc lập để kiểm định nhãn.

Chưa có ngưỡng số chính thức hay phân bố lớp toàn bộ dữ liệu. Nếu lớp ùn tắc quá hiếm, cân nhắc bài toán nhị phân và báo cáo rõ thay đổi. Đánh giá trên nhãn proxy chỉ chứng minh khả năng dự báo định nghĩa proxy, không tự chứng minh khả năng phát hiện ùn tắc vận hành thật.

## 8. Kiến trúc ST-GNN

### 8.1. Phát biểu bài toán

Cho tensor đặc trưng $X\in\mathbb{R}^{T\times N\times F}$ và ma trận kề $A\in\mathbb{R}^{N\times N}$. Tối đa $T=131\,040$ bin phút theo kế hoạch; $N$ và $F$ được xác định sau EDA. Mục tiêu là ánh xạ 30 bước thời gian đã hoàn tất sang xác suất 3 lớp tại 3 mốc tương lai cho từng node.

$$
\hat Y_{t+\{5,10,15\}}=f_\theta(X_{t-29:t},A,M_{t-29:t})
$$

$M$ là mask đầu vào. Tensor nhãn $Y$ và target mask được lưu riêng.

![Kiến trúc ST-GNN](docs/images/06_model_architecture.png)

*Hình 6. Kiến trúc thử nghiệm GCN + GRU, chưa phải mô hình đã huấn luyện.*

### 8.2. Các thành phần mô hình

- **Spatial encoder – GCN:** lan truyền thông tin giữa các node kết nối. Với baseline vô hướng, sử dụng self-loop và chuẩn hóa ma trận kề.

$$
\tilde A=A+I,\qquad \hat A=\tilde D^{-1/2}\tilde A\tilde D^{-1/2},\qquad Z_s=\sigma(\hat A X_s W+b)
$$

- **Temporal encoder – GRU:** nhận chuỗi $Z_s$ tại mỗi node qua 30 bước để học diễn biến theo thời gian. Mask được đưa vào input hoặc cơ chế xử lý thiếu, không coi các giá trị imputed là quan sát thật.
- **Prediction head:** dùng biểu diễn cuối để sinh logits cho 3 mốc và 3 lớp. Softmax theo chiều lớp. Với batch B, output có shape `(B, 3, N, 3)`.
- **Loss:** masked cross-entropy; trọng số lớp tính từ train nếu mất cân bằng. Bỏ target không đáng tin cậy khỏi loss; báo cáo tỷ lệ bị mask.

$$
\mathcal L=-\frac{\sum_{b,h,i}m_{bhi}\,w_{y_{bhi}}\log p_{bhi,y_{bhi}}}{\sum_{b,h,i}m_{bhi}}
$$

Bỏ qua batch không có target hợp lệ; có thể chuẩn hóa theo tổng trọng số nếu chọn cách loss tương ứng. Thiết kế chính là GCN + GRU; STGCN và DCRNN là mô hình so sánh/mở rộng lấy cảm hứng từ [2, 3], không khẳng định đã triển khai chúng.

### 8.3. Historical Window và Prediction Horizon

![Cửa sổ dự báo](docs/images/07_prediction_horizon.png)

*Hình 7. Ví dụ tại 08:00, dùng 30 phút từ 07:30 đến trước 08:00 để dự báo tại 08:05, 08:10 và 08:15.*

| Thành phần | Shape dự kiến |
|---|---|
| Toàn bộ đặc trưng | `(T, N, F)` |
| Đồ thị | `(N, N)` hoặc edge index `(2, E)` |
| Batch input | `(B, 30, N, F)` |
| Batch target | `(B, 3, N)` |
| Batch logits | `(B, 3, N, 3)` |
| Target mask | `(B, 3, N)` |

Các biến N, F, số mẫu hữu hiệu không được giả định trước. Nếu mất tín hiệu dài, loại hoặc mask những cửa sổ không thỏa điều kiện chất lượng.

## 9. Thiết kế thực nghiệm

### 9.1. Phân chia dữ liệu

| Tập | Khoảng ngày (2026, UTC+7) | Số ngày / số phút lý thuyết |
|---|---|---:|
| Train | 01/09 – 03/11 | 64 / 92.160 |
| Validation | 04/11 – 16/11 | 13 / 18.720 |
| Test | 17/11 – 30/11 | 14 / 20.160 |

Tỷ lệ xấp xỉ 70/15/15 theo lịch. Chia theo thời gian trước khi tạo sliding windows; tránh input hoặc target vượt biên tập. Chỉ fit scaler, imputer, ngưỡng nhãn, trọng số lớp và chọn graph từ thông tin phù hợp trong train; validation dùng để chọn cấu hình; test không dùng tinh chỉnh. Nếu thay đổi phạm vi vì coverage, báo cáo lại ngày và số mẫu từng tập.

### 9.2. Mô hình đối chứng và ablation

| Thí nghiệm | Mô hình / đầu vào | Mục đích |
|---|---|---|
| B0 | Persistence | Giữ trạng thái hiện tại làm dự báo. |
| B1 | Historical climatology | Tần suất lớp theo đoạn và khung giờ từ train. |
| B2 | XGBoost hoặc GRU/LSTM | Baseline không sử dụng kết nối đồ thị. |
| V1 | GCN + GRU + giao thông | Đánh giá thông tin đồ thị. |
| V2 | V1 + METAR | Đo đóng góp của thời tiết. |
| V3 (mở rộng) | V2 + thông tin arrival/departure | Đo đóng góp của luồng đến/đi nếu dữ liệu đủ. |

Sử dụng cùng split, target, mask và quy trình đánh giá. Khi so sánh ablation, giữ cùng tập mẫu đánh giá để tránh lợi thế do thay đổi coverage. Có thể báo cáo thêm kết quả trên tập dữ liệu chung và tỷ lệ bao phủ riêng của từng mô hình.

### 9.3. Cấu hình khởi tạo

| Hyperparameter | Giá trị thử nghiệm |
|---|---|
| Hidden dimension | 64 |
| Số lớp (khởi tạo) | 2 |
| Dropout | 0,2 |
| Batch size | 32 (điều chỉnh theo bộ nhớ) |
| Learning rate | 0,001 |
| Epochs tối đa / early stopping patience | 100 / 10 |
| Seed | 42; nên đánh giá thêm nhiều seed |

Đây là cấu hình thử nghiệm, chưa được tối ưu. Lưu version dữ liệu, seed, commit, config và log của mỗi lần chạy.

### 9.4. Metrics và bảng kết quả cần hoàn thiện

- Macro F1 là chỉ số chính cho bài toán ba lớp; báo cáo Precision, Recall, F1 riêng của lớp ùn tắc, confusion matrix và Accuracy bổ sung. Báo cáo số mẫu từng lớp và tỷ lệ mask.
- PR-AUC cho lớp ùn tắc nếu đủ mẫu; đánh giá calibration của xác suất và ngưỡng cảnh báo trên validation nếu triển khai hiển thị xác suất.
- MAE/RMSE chỉ dùng nếu có nhiệm vụ dự báo đại lượng liên tục như tốc độ hay mật độ.
- Đánh giá riêng từng horizon, đoạn đường, giờ cao điểm và nhóm điều kiện thời tiết; có thể ước lượng bất định bằng bootstrap theo block thời gian/ngày và lặp seed.

| Model | Macro F1 +5p | Macro F1 +10p | Macro F1 +15p | Recall lớp ùn tắc | Tỷ lệ target hợp lệ |
|---|---|---|---|---|---|
| Persistence | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| GRU/LSTM | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| ST-GNN V1 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| ST-GNN V2 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| ST-GNN V3 | Tùy điều kiện | Tùy điều kiện | Tùy điều kiện | Tùy điều kiện | Tùy điều kiện |

Không có kết quả thực nghiệm, tỷ lệ cải thiện hay mức tiết kiệm nhiên liệu được xác nhận ở thời điểm soạn README. Cần thay bảng này bằng kết quả thực tế trước khi nộp hồ sơ kết quả cuối cùng.

## 10. Sản phẩm và ứng dụng

![Dashboard minh họa](docs/images/08_dashboard_mockup.png)

*Hình 8. Mockup giao diện dashboard; mọi số liệu và hình học đều giả lập.*

Dashboard dự kiến hiển thị mạng đường lăn, trạng thái hiện tại, nguy cơ ùn tắc ở +5/+10/+15 phút, xác suất, tuổi dữ liệu và mask thiếu quan sát. Có thể dùng màu xanh/vàng/đỏ kết hợp nhãn hoặc kiểu nét để hỗ trợ phân biệt; xám dành cho dữ liệu không đủ tin cậy.

- **Demo tối thiểu:** replay dữ liệu lịch sử theo phút, dự báo bằng model đã huấn luyện trên tập không chứa tương lai của thời điểm replay.
- **Demo mở rộng:** thu thập gần thời gian thực theo quyền cho phép, buffer 30 phút, cùng pipeline feature và suy luận mỗi phút. Kiểm tra sự khác biệt tần suất, độ phủ và độ trễ giữa Trino và REST. Việc tích hợp API trong hệ thống vận hành cần thỏa điều khoản OpenSky [4]; không tự động triển khai khi chưa có thỏa thuận cần thiết.
- **Giá trị kỳ vọng:** hỗ trợ người điều hành xem xét phân bổ luồng, thời điểm pushback hoặc kế hoạch khởi hành. Giảm thời gian chờ/nhiên liệu/phát thải là lợi ích kỳ vọng, cần mô phỏng hoặc đánh giá vận hành riêng để chứng minh.


### 11. Các artifact cần bàn giao

| Artifact | Nội dung |
|---|---|
| `coverage_summary.csv` | Trạng thái từng giờ, lỗi/rỗng và số bản ghi hợp lệ. |
| `clean_trajectories.parquet` | Quỹ đạo đã làm sạch, tốc độ và provenance. |
| `taxiway_segments.geojson` | Hình học đoạn và ID. |
| `matched_trajectories.parquet` | Quỹ đạo gán đoạn, sai số và trạng thái match. |
| `minute_features.parquet` | Bảng minute × segment với feature và mask. |
| `nodes.csv`, `edges.csv`, `adjacency_matrix.npy` | Cấu trúc đồ thị và thứ tự node. |
| `X.npy`, `Y.npy`, `mask.npy` | Tensor input, target, mask (tách input/target nếu cần). |
| `results/metrics/` | Metrics từng horizon, confusion matrix và ablation. |
| `models/` | Metadata và checkpoint theo quyền lưu trữ. |

Các tên file trung gian là giao ước đề xuất, chưa phải tất cả file đã được sinh ra.

## 12. Tiến độ và giới hạn

- [x] Xác định đề tài, phạm vi sơ bộ và tài liệu định hướng.
- [x] Truy cập OpenSky Trino và kiểm tra file mẫu ngày 15/11.
- [x] Xác định cấu trúc dữ liệu OpenSky, nguồn METAR và kế hoạch 91 ngày.
- [ ] Xác nhận đủ dữ liệu 3 tháng, phân tích các khoảng trống và chất lượng từng đoạn.
- [ ] Xác minh hình học mạng đường lăn, hoàn thành map matching và EDA.
- [ ] Chốt feature, định nghĩa nhãn, graph và pipeline tái lập.
- [ ] Huấn luyện baseline, ST-GNN, ablation và đánh giá test.
- [ ] Hoàn thiện dashboard replay, báo cáo kết quả và tài liệu bảo vệ.

| Rủi ro | Biện pháp |
|---|---|
| Thiếu độ phủ mặt đất / mất tín hiệu | Coverage report, mask, giới hạn phạm vi hoặc đổi cấp không gian. |
| Thiếu vận tốc / nhiễu tọa độ | Bổ sung ground speed nếu có; ước lượng có kiểm định và provenance. |
| Nhãn proxy không đồng nhất với ùn tắc thực | Kiểm tra quỹ đạo, chuyên gia nếu có; phân tích độ nhạy và mô tả rõ giới hạn. |
| Leakage | Split theo thời gian, fit train-only, weather/arrival features nhân quả. |
| Class imbalance | Weighted loss, Macro F1, PR-AUC, so sánh với baseline mạnh. |
| Dữ liệu lớn và khác tần suất live | Xử lý theo chunk/tháng, Parquet, replay trước khi thử live. |

## 13. Tài liệu tham khảo

1. *Prediction and Analysis of Airport Surface Taxi Time: Classification, Features, and Methodology*. Applied Sciences, 14(3), 1306 (2024). [DOI: 10.3390/app14031306](https://doi.org/10.3390/app14031306). Tổng quan phương pháp và đặc trưng dự báo thời gian lăn.
2. Yu, B., Yin, H., & Zhu, Z. (2018). *Spatio-Temporal Graph Convolutional Networks: A Deep Learning Framework for Traffic Forecasting*. IJCAI, 3634–3640. [DOI: 10.24963/ijcai.2018/505](https://doi.org/10.24963/ijcai.2018/505). Cơ sở mô hình không gian – thời gian trên mạng giao thông.
3. Li, Y., Yu, R., Shahabi, C., & Liu, Y. (2018). *Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting*. ICLR. [arXiv:1707.01926](https://arxiv.org/abs/1707.01926). Cơ sở tham khảo về mô hình đồ thị có hướng kết hợp chuỗi thời gian.
4. Schäfer, M., Strohmeier, M., Lenders, V., Martinovic, I., & Wilhelm, M. (2014). *Bringing Up OpenSky: A Large-scale ADS-B Sensor Network for Research*. IPSN, 83–94. [OpenSky citation and API documentation](https://openskynetwork.github.io/opensky-api/); [Trino schema](https://github.com/openskynetwork/opensky-api/blob/master/docs/free/trino.rst); [Terms of Use](https://opensky-network.org/about/terms-of-use).
5. Iowa Environmental Mesonet (IEM). [Download ASOS/AWOS/METAR Data – Vietnam](https://mesonet.agron.iastate.edu/request/download.phtml?network=VN__ASOS). Mô tả trường, đơn vị và dữ liệu METAR lịch sử.
6. OpenStreetMap contributors. [Copyright and License](https://www.openstreetmap.org/copyright). Nguồn dữ liệu hình học và điều khoản ODbL.


