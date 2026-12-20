# Chuẩn hóa dữ liệu không gian Nội Bài

Cập nhật: 18/12/2026

## Kết quả chính

Đã chuyển bản dữ liệu OSM gốc ngày 13/12/2026 thành **GeoJSON gồm 313 đối tượng**. Mỗi đối tượng có mã OSM, nhóm dữ liệu, các thông tin gốc và hình điểm, đường hoặc vùng để nhóm đọc bằng phần mềm bản đồ. File gốc vẫn được giữ nguyên.

Đã kiểm tra số lượng, dữ liệu thiếu, hình dạng và phạm vi theo vùng sân bay OSM. Có **18 cờ** chỉ những vị trí liên quan đến kết nối đường cần xem lại. Cờ là lời nhắc kiểm tra, **chưa xác nhận có 18 lỗi**.

## Mở file nào?

| File | Dùng để làm gì? |
| --- | --- |
| [GeoJSON đã chuẩn hóa](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.geojson) | Xem 313 đối tượng trên bản đồ; tra `object_key`, `ref`, tag nguồn và cờ liên quan |
| [Bảng vị trí cần xem lại](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv) | Tra hai OSM ID, loại cờ và khoảng cách/vị trí của từng trường hợp |
| [Báo cáo kiểm tra](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_qc.json) | Xem số đối tượng, số thiếu mã, hình dạng và số cờ theo loại |
| [Manifest đầu ra](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.manifest.json) | Xem file nào tạo từ raw nào, ngày tạo, giấy phép và mã SHA256 để kiểm tra file |

`object_key` có dạng `way/12345` hoặc `node/12345` để tra lại đúng đối tượng OSM trong [raw JSON](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json). `connection_flag_ids` trong GeoJSON dẫn tới `flag_id` trong CSV. Tọa độ GeoJSON là **kinh độ, vĩ độ (EPSG:4326)**. Các cột `x_a_m`, `y_a_m`, `x_b_m`, `y_b_m` trong CSV là tọa độ đo bằng mét (EPSG:32648), dùng để xem khoảng cách.

## Những gì đã kiểm tra

| Nội dung | Kết quả | Cách hiểu |
| --- | ---: | --- |
| Đối tượng theo sáu nhóm | 313 | Khớp bản gốc: 134 taxiway, 2 runway, 3 apron, 43 holding, 130 parking, 1 aerodrome |
| Mã đối tượng trùng | 0 | Mỗi `object_key` xuất hiện một lần |
| Hình dạng chưa dựng được hoặc không hợp lệ | 0 | Mức kiểm tra hình học cơ bản; chưa chứng minh đường lăn nối đúng |
| Đối tượng được vùng sân bay OSM bao phủ | 312/312 | Đối tượng thứ 313 chính là vùng dùng để so sánh |
| Way đường lăn thiếu `ref` | 57 | Giữ trống; chưa tự đặt tên |
| Cờ cần xem lại | 18 | Có thể có nhiều cờ tại cùng một khu vực |

CSV có **1 cặp đường chồng nhau**, **1 điểm giao không có chung node ID tại điểm đó**, **4 cặp đầu đường gần nhau** và **12 trường hợp đầu đường gần phần giữa đường khác** trong bán kính tối đa 5 m. EE là đầu–đầu; EL là đầu–phần giữa đường. Các trường hợp 1/3/5 m được tính bằng cùng cách khảo sát trong [notebook EDA](../../notebooks/vvnb_spatial/02_spatial_eda.ipynb). Có đường mang tag `disused`; cờ không có nghĩa đường đó đang khai thác.

## Quy tắc đã áp dụng

- Giữ OSM ID, tag và tọa độ gốc. Hình điểm/đường/vùng được tạo theo quy tắc đã trình bày trong notebook EDA; không đổi vị trí, không tự khép vòng, không nối hoặc tách đường.
- Giữ `ref` và `name` nếu nguồn có. Nếu thiếu thì để trống và đánh dấu `ref_missing`/`name_missing`.
- Giữ toàn bộ sáu nhóm, cả đối tượng có tag `disused`. Tag không có nghĩa là đã xác nhận trạng thái hoạt động.
- Ghi cờ vào CSV và gắn ID cờ với hai đối tượng liên quan trong GeoJSON. Chưa sửa đối tượng vì cờ.

## Kiểm tra lại trên máy của nhóm

Từ thư mục project, dùng môi trường Python của EDA:

```bash
.venv-eda/bin/python -m src.preprocessing.vvnb_spatial.verify
```

Lệnh chỉ đọc các file và kiểm tra số lượng, ID, tag, tọa độ, cờ cùng SHA256. Kết quả trên máy tạo dữ liệu: **PASS — 313 đối tượng, 18 cờ**. Để tạo lại từ raw trong một thư mục chưa có bốn file đầu ra, chạy `.venv-eda/bin/python -m src.preprocessing.vvnb_spatial.preprocess`. Script dừng nếu file cùng tên đã tồn tại để tránh ghi đè.

## Trước khi xây dựng Physical Graph

Nhóm cần xem từng cờ trên bản đồ, đối chiếu nguồn GMC/AIP ở những chỗ chưa rõ và chốt quy tắc xử lý giao điểm, đoạn chồng, đầu đường gần nhau. Vùng sân bay OSM cũng chưa được xác nhận độc lập là toàn bộ phạm vi vận hành. GeoJSON này là dữ liệu chuẩn bị cho bước graph; **chưa phải graph và chưa dùng để kết luận đường nào nối được với đường nào**.

Nguồn OSM theo giấy phép ODbL 1.0, ghi công © OpenStreetMap contributors. Thông tin nguồn nằm trong manifest raw và manifest đầu ra.
