# Nội Bài · Kết quả 7 bước tiền xử lý ADS-B mặt đất

**Tệp bàn giao chính** là `data/raw/features_1min.parquet`. Mỗi dòng mô tả một đoạn đường lăn trong một phút theo giờ Việt Nam. Từ 5.002.560 bản tin gốc, quy trình xác định được **27.857 phút–đoạn đủ điều kiện tính tỷ lệ dừng**. Có thể dùng 17.448 mẫu để thử dự báo tỷ lệ dừng phút kế tiếp. Nhãn nguy cơ ùn tắc hiện có một mẫu dương thử nghiệm và vẫn cần kiểm chứng trên quỹ đạo.

## Dữ liệu bàn giao

Phiên bản `3c5ecf5c77eb96f0` gồm hai bảng đặc trưng đã xử lý, đặt tại `data/raw/` để nhóm dùng làm đầu vào. Khóa mỗi dòng là cặp `link_id` và `window_vn` (giờ bắt đầu cửa sổ, UTC+7). Cả hai bảng có 27 cột và giữ cả cửa sổ thiếu quan sát.

| Tệp | Số dòng | Mục đích |
|---|---:|---|
| `features_1min.parquet` | 43.871.919 | Phân tích dừng ngắn và chuẩn bị đầu vào theo phút |
| `features_5min.parquet` | 8.774.766 | Đối chiếu độ phủ khi gộp 5 phút |

Khi thực hiện thí nghiệm tháng 9–11, lọc `window_vn` từ 00:00 ngày 01/09 đến trước 00:00 ngày 01/12/2026 theo [cấu hình nghiên cứu](../../configs/data_config.yaml). Số liệu bên dưới tính trên toàn kỳ thu thập. Cần tính lại số mẫu sau khi lọc và tạo cửa sổ lịch sử 30 phút cho các mốc dự báo 5, 10 và 15 phút.

## Dữ liệu thô có vấn đề gì?

Năm tệp CSV ghi nhận hoạt động từ 18:48 ngày 18/08 đến 09:10 ngày 08/12/2026 (UTC+7). Ba đặc điểm ảnh hưởng trực tiếp đến cách đọc kết quả.

- **Bản tin đến không đều.** Toàn vùng có 62.210 phút trống. Ngay cả khi sân bay có tín hiệu, một đoạn đường lăn vẫn có thể thiếu quan sát. Chẳng hạn, lúc 15:54 ngày 15/09 có 102 bản tin toàn sân bay và 0 điểm trên đoạn `osm-37377804-1`.
- **Cùng mã và thời điểm có thể có hai vị trí.** Lúc 15:56:07,964 cùng ngày, mã `888183` có hai bản tin ngang mức chất lượng, báo tốc độ 3,0 và 3,5 kt tại hai kinh độ khác nhau. Nối hai dòng theo thứ tự CSV sẽ tạo ra dịch chuyển trong 0 giây.
- **Tốc độ 0 có nhiều cách diễn giải.** Trong 873.066 điểm tốc độ 0 sau chọn bản tin, 419.156 điểm nằm ở sân đỗ và 365.490 điểm trên đường lăn. Muốn nhận diện hàng đợi còn cần biết các tàu bay đi theo hướng nào, dừng ở đâu và vào lúc nào.

![Thời điểm nhận bản tin của bốn tàu bay trong phút 15:56 ngày 15/09](../figures/vvnb_01_ban_tin_goc.png)

## Bảy bước đã làm và kết quả

| Bước | Cách xử lý | Kết quả toàn kỳ |
|---|---|---|
| **1 · Đo độ phủ** | Lập lịch đủ từng phút, đếm bản tin và mã tàu bay, giữ cờ thiếu dữ liệu. | 98.493/160.703 phút có ít nhất một bản tin trong vùng quét (61,29%). |
| **2 · Chọn bản tin** | So sánh 15 cột để nhận diện bản sao. Với cùng mã và thời điểm, xét chất lượng vị trí (NIC) và chuyển động từ điểm trước. | Còn 4.394.141 điểm đại diện. Có 463.922 điểm mang cờ mơ hồ sau khi chọn. |
| **3 · Kiểm tra chuyển động** | So sánh độ dịch chuyển giữa hai điểm liên tiếp với thời gian đã trôi qua. Giữ điểm tốc độ cao để phân vùng ở bước 5. | 177/4.360.783 chặng được kiểm tra vượt ngưỡng. Một chặng ghi nhận dịch chuyển 1.922 m trong 4,915 giây. |
| **4 · Phân đoạn quỹ đạo** | Thử ngưỡng 120, 300 và 600 giây. Chọn tách chuỗi khi khoảng cách giữa hai bản tin vượt 300 giây. | 33.358 đoạn quỹ đạo, trong đó 19.316 đoạn chứa khoảng trống trên 60 giây. Thời gian mất dấu chưa cho biết tàu bay dừng bao lâu. |
| **5 · Ghép bản đồ** | Gán điểm vào đường lăn, đường băng hoặc sân đỗ. Giữ trạng thái chưa gán tại nơi khó phân biệt hai trục. | 2.471.837 điểm thuộc đường lăn, trải trên 32/273 đoạn. Có 459.308 điểm chưa gán được vùng. |
| **6 · Ước lượng thời gian dừng** | Xét cặp điểm đạt chất lượng của cùng tàu bay trên cùng đoạn, cách nhau tối đa 2 giây. Tính thời lượng ở tốc độ ≤ 1 kt. | Trong 291,31 giờ tàu bay đủ dữ liệu, có 45,04 giờ dừng hoặc gần dừng (15,46%). Còn 980,71 giờ giữa các điểm cùng đoạn chưa xác định được trạng thái. |
| **7 · Tổng hợp và gán nhãn** | Dùng lưới 1 phút, đối chiếu với 5 phút. Mỗi cửa sổ đầy đủ cần có quan sát đạt chuẩn ≥ 10% thời lượng và độ phủ cặp ≥ 50%. | Lưới 1 phút có 27.857 cửa sổ đạt trên 22 đoạn, gồm 24.334 dừng ít, 1 có nguy cơ và 3.522 chưa phân loại. Lưới 5 phút có 3.042 cửa sổ đạt và 0 nhãn nguy cơ. |

## Đọc một dòng của tệp bàn giao

**15:56 ngày 15/09/2026.** Từ 111 dòng gốc trên toàn sân bay, bước 2 giữ 99 điểm. Bước 5 gán 80 điểm vào đường lăn, trong đó 71 điểm của hai tàu bay thuộc đoạn `osm-37377804-1`. Bước 7 tổng hợp 71 điểm này thành **một dòng**.

![Các khoảng di chuyển, dừng và thiếu quan sát của hai tàu bay trong phút 15:56](../figures/vvnb_04_khoang_dung.png)

Hai tàu bay có tổng cộng **25,504 giây dừng trên 43,039 giây tàu bay đủ dữ liệu**. Tỷ lệ dừng đạt 59,26%, độ phủ cặp đạt 54,53% và cả hai cùng được quan sát trong 4,905 giây. Dòng này vì thế đạt nhãn nguy cơ. Trên hình, các khoảng dừng màu cam của hai tàu bay xuất hiện ở hai thời điểm khác nhau. **Thời lượng quan sát được cả hai cùng dừng là 0 giây.**

Độ phủ cặp bằng `supported_s / (supported_s + unknown_s)`. Tỷ lệ dừng bằng `stopped_s / supported_s` khi đủ độ phủ. Nhãn 1 yêu cầu tỷ lệ dừng ≥ 50% và ít nhất hai tàu bay cùng hiện diện từ 1 giây trở lên (`overlap_s`).

Khi đọc bảng, tra `label_state` cùng với `congestion_proxy`. Nhãn 0 biểu thị dừng ít trên phần quan sát đủ chuẩn (≤ 10%). Giá trị trống có thể do thiếu độ phủ hoặc do diễn biến chưa đủ rõ để phân loại.

## Sử dụng trước khi huấn luyện ST-GNN

- **Dự báo tỷ lệ dừng.** Có 17.448 phút mục tiêu đủ độ phủ và có ít nhất một cặp đạt chuẩn trong 5 phút trước trên cùng đoạn. Trong đó, 1.643 phút có tỷ lệ dừng ≥ 50%. Dùng các cột `asof_` của những cửa sổ đã kết thúc trước thời điểm dự báo để tránh dùng thông tin tương lai.
- **Cải thiện nhãn hàng đợi từ ADS-B gốc.** Trong 51 phút ứng viên, 21 phút có ít nhất một giây hai tàu bay cùng dừng. Ưu tiên kiểm tra hướng, thứ tự và diễn biến chạy lại. So với các lượt đi bình thường trên cùng tuyến để đánh giá mức chậm. Gộp các phút thuộc cùng hàng đợi thành một sự kiện trước khi chia tập theo thời gian.

## Nguồn và phương pháp

- Dữ liệu mặt đất từ [OpenSky Network](https://opensky-network.org/about/terms-of-use), bảng `position_data4`. Schäfer và cộng sự (2014), *Bringing Up OpenSky: A Large-scale ADS-B Sensor Network for Research*, IPSN.
- Hình học sân bay từ [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) và thông số AIP.
- [Phương pháp tiền xử lý và thiết kế nghiên cứu của nhóm](../../README.md).
