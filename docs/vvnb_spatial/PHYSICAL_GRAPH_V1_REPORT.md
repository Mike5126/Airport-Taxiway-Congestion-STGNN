# Physical Graph V1 — mạng đường lăn Nội Bài

Cập nhật: 18/12/2026

## Đọc nhanh

Đã tạo graph thử từ [dữ liệu OSM đã chuẩn hóa](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.geojson): **193 node và 262 edge**. Node là điểm đầu/cuối hoặc điểm chung giữa các đường lăn. Edge là phần đường giữa hai node; các điểm uốn của đường vẫn được giữ nguyên.

Trong 134 Way taxiway nguồn, **131 Way được đưa vào graph**. Ba Way có `disused=yes` nằm ngoài graph và vẫn có trong dữ liệu nguồn: `way/37377808`, `way/621721271` (cùng `ref=S10`) và `way/1468291537` (`ref=P9`). Việc không có tag `disused` **chưa xác nhận** 131 Way còn lại đang khai thác.

Graph có **một phần mạng liên thông** theo các OSM node ID hiện có. Điều đó chỉ nói các edge nối được với nhau theo dữ liệu OSM; chưa xác nhận các kết nối ngoài sân bay hoặc quy tắc vận hành.

## Mở file nào?

| File | Nội dung |
| --- | --- |
| [Ảnh bản đồ](../../results/vvnb_spatial/maps/vvnb_physical_graph_20261213_v1.png) | Xem đường trong graph, đường cần xem lại, ba Way `disused` và vùng cặp chồng hình F0017 |
| [Node CSV](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1_nodes.csv) | ID, tọa độ, vai trò và số edge chạm vào mỗi node |
| [Edge CSV](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1_edges.csv) | ID, hai node đầu/cuối, Way nguồn, chiều dài và trạng thái xem lại |
| [Graph GeoJSON](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1.geojson) | Hình điểm và đường để mở bằng phần mềm bản đồ |
| [GraphML](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1.graphml) | Cấu trúc graph vô hướng, giữ được nhiều edge giữa cùng hai node |
| [QC JSON](../../results/vvnb_spatial/reports/vvnb_physical_graph_20261213_v1_qc.json) | Số liệu kiểm tra, ba Way bị loại và trạng thái của từng cờ nguồn |
| [Manifest](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1.manifest.json) | Nguồn đầu vào, quy tắc, thời điểm tạo và SHA256 của từng file |

`node_id` có dạng `osm_node/<OSM node ID>`. `edge_id` có dạng `way/<OSM Way ID>/seg/<số thứ tự>`. `source_way_key` cho biết edge đến từ Way nào. Tọa độ lưu theo kinh độ/vĩ độ EPSG:4326; `length_m` đo bằng mét trên EPSG:32648.

## Quy tắc tạo graph

1. Chỉ dùng Way `taxiway` không mang `disused=yes` để tạo mạng. Runway, apron, holding và parking không trở thành edge của graph này.
2. Đầu Way và OSM node ID được hai Way taxiway cùng dùng là node của graph. Hai đường chỉ cắt nhau trên hình, hoặc có đầu gần nhau nhưng khác node ID, **không được tự nối**.
3. Mỗi Way được chia thành các edge giữa những node nói trên. Các edge theo thứ tự ghép lại thành đúng hình đường gốc; không kéo, chèn hay xóa tọa độ.
4. Giữ cả `way/1312681928` và `way/585469903` dù có phần chồng hình khoảng 91 m. Cả hai gắn cờ `F0017` để xem lại; không gộp hay xóa.
5. Nếu một Way nằm trong bất kỳ [cờ cần xem lại](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv), **mọi edge tạo từ Way đó** mang `review_status=review_only` và `flag_ids` tương ứng. Cách đánh dấu rộng này tránh dùng nhầm phần nghi vấn khi ranh giới chính xác của nó chưa được xác minh. Edge không có cờ mang `review_status=provisional`.

## Kết quả kiểm định

| Kiểm tra | Kết quả | Cách hiểu |
| --- | ---: | --- |
| Node / edge | 193 / 262 | Mã duy nhất, có thể tra về nguồn |
| Way taxiway được biểu diễn | 131/131 Way đã chọn | Không mất Way được chọn |
| Way `disused=yes` ngoài graph | 3/3 | Vẫn lưu ở GeoJSON nguồn và hiện trên ảnh tham chiếu |
| Edge `review_only` | 61, từ 23 Way | Chưa dùng cho Map Matching và phân tích ùn tắc chính thức |
| Edge chưa có cờ (`provisional`) | 201 | Cũng chưa được phê duyệt sử dụng chính thức |
| Phần mạng liên thông / node đầu cụt | 1 / 44 | Chỉ là thống kê cấu trúc; node đầu cụt chưa mặc nhiên là lỗi |
| Node đứng riêng | 0 | Mỗi node thuộc ít nhất một edge |

Trong 18 cờ nguồn, 13 cờ liên quan đến hai Way đều có trong graph, 4 cờ chỉ có một Way trong graph, và 1 cờ liên quan đến hai đối tượng parking nên không có Way nào trong graph. QC JSON ghi rõ từng trường hợp. Hai cờ liên quan Way `disused` vẫn được giữ để tra cứu; phía Way còn trong graph được đánh dấu `review_only` theo quy tắc thận trọng.

Đã rà soát riêng cặp chồng hình `F0017` bằng node/tọa độ nguồn và sơ đồ GMC; xem [báo cáo F0017](F0017_OVERLAP_REVIEW.md). Kết quả nghi vẽ lặp cùng hành lang nhưng chưa đủ căn cứ xóa/gộp, nên trạng thái V1 giữ nguyên.

Đã rà soát `F0018` giữa taxiway và parking position; xem [báo cáo F0018](F0018_INTERSECTION_REVIEW.md). Điểm giao nằm trên đoạn cuối taxiway (còn khoảng 16,913 m tới node cuối) và ở phần giữa parking, không có chung OSM node. V1 giữ cờ và không tạo kết nối taxiway–parking.

16 cờ khoảng cách đã được gom thành 9 cụm và rà soát 8 vị trí thuộc 5 cụm taxiway còn mở; xem [báo cáo và ảnh phóng to](PROXIMITY_REVIEW_GROUPS.md). GMC/AIP hiện chưa đủ để xác nhận các khoảng hở ở độ chính xác mét. Cách gom và rà soát không thay đổi số cờ hoặc dữ liệu graph.

Kiểm tra độc lập đã **PASS**: manifest và checksum khớp; ID node/edge không trùng; mỗi edge có Way nguồn và node đầu/cuối; ghép các edge trả lại đúng dãy tọa độ của từng Way gốc; cặp chồng hình giữ riêng; cờ đi cùng đúng Way; GeoJSON và GraphML khớp bảng CSV. Ảnh bản đồ đã được mở để xem trực quan.

## Tái lập và giới hạn sử dụng

Từ thư mục project, dùng môi trường Python của EDA:

```bash
.venv-eda/bin/python -m scripts.verify_vvnb_physical_graph
```

Lệnh trên chỉ đọc và kiểm tra. Để tạo lại trong thư mục chưa có đầu ra cùng tên, chạy `.venv-eda/bin/python -m scripts.build_vvnb_physical_graph`. Script sẽ dừng nếu các file phiên bản V1 đã tồn tại để tránh ghi đè.

**Chưa dùng graph V1 cho Map Matching hoặc phân tích ùn tắc chính thức.** Những edge `review_only` đặc biệt cần được xác minh. Cả graph cũng cần nhóm đối chiếu các trường hợp nghi vấn với GMC/AIP và chốt mức độ tin cậy trước khi dùng vào nghiên cứu tiếp theo. Nguồn OSM theo ODbL 1.0, ghi công © OpenStreetMap contributors.
