# Rà soát F0017 — hai Way đường lăn chồng hình

Cập nhật: 18/12/2026  
Trạng thái: **nghi vẽ lặp cùng hành lang; chưa quyết định xóa hoặc gộp**.

## Kết luận ngắn

`way/1312681928` (thiếu `ref`) và `way/585469903` (`ref=S3`) có cùng điểm đầu, điểm cuối và bốn OSM node chung. Hai nét vẽ gần như trùng nhau. Đây là **bằng chứng mạnh cho khả năng dữ liệu OSM vẽ hai lần cùng một đường**, nhưng chưa đủ để khẳng định hai đối tượng có cùng chức năng ngoài thực tế hoặc chọn một Way để xóa.

Physical Graph V1 tiếp tục giữ cả hai Way; các edge của chúng mang cờ `F0017`, trạng thái `review_only`. Không dùng chúng cho Map Matching hoặc phân tích ùn tắc chính thức.

## Bằng chứng từ snapshot OSM

| Nội dung | Way không có `ref` | Way `S3` |
| --- | --- | --- |
| OSM ID | `way/1312681928` | `way/585469903` |
| Tag | `aeroway=taxiway` | `aeroway=taxiway`, `ref=S3` |
| Số node theo thứ tự đường | 4 | 6 |
| Chiều dài hình học | 181,735434 m | 181,735568 m |
| Trong graph V1 | 3 edge `review_only` | 3 edge `review_only` |

Hai Way có chung các OSM node ID `436334255`, `5873235950`, `5873235926`, `436334257` theo cùng thứ tự. Way `S3` thêm `11147976946` và `13794717521` ở giữa hai node chung thứ hai và thứ ba. Điểm đầu và điểm cuối có cùng tọa độ nguồn.

Phép kiểm tra hình học trên EPSG:32648 ghi **91,054589 m chồng đúng nét**. Phần giữa còn lại đi gần như cùng đường nhưng khác đôi chút do hai node trung gian: khoảng cách lớn nhất giữa hai đường theo phép đo Hausdorff là **0,076880 m** (khoảng 7,7 cm). Đây là độ lệch của *hai nét vẽ OSM*, **không phải** độ chính xác đo đạc ngoài sân bay.

Xem [bản đồ Physical Graph V1](../../results/vvnb_spatial/maps/vvnb_physical_graph_20261213_v1.png), khung bên phải, và [cờ F0017 trong CSV](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv). Các con số có thể tính lại từ [raw JSON](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json); graph và dữ liệu gốc không bị sửa trong lần rà soát này.

## Đối chiếu nguồn chính thức

[AD 2 VVNB](https://aim.vatm.vn/images/stories/vnaic.vn/SanPhamDichVu/AIPVietNam/AIP/2026-10-29-AIRAC/html/eAIP/VV-AD-2.VVNB-en-GB.html), mục AD 2.8, có mã đường lăn `S3`. [Sơ đồ GMC VVNB](https://aim.vatm.vn/images/stories/vnaic.vn/SanPhamDichVu/AIPVietNam/AIP/2026-10-29-AIRAC/graphics/218836) thể hiện nhãn `S3` ở phía tây sân bay. Ngày rà soát này đã tải và xem bản GMC tạm; SHA256 PDF là `7186f3acfaf4ca6a62dbc25c4acaa3c6b3d23283caba3852fce596cc95282854`, trùng hồ sơ [GMC/AIP](SOURCE_REFERENCES.md). PDF chính thức không được sao chép vào project.

Nguồn chính thức xác nhận **tên S3 có tồn tại** trong tài liệu được kiểm tra. Nó không ghi OSM ID, không xác nhận Way thiếu `ref` là bản sao và chưa được chồng tọa độ chính xác với snapshot OSM. Một nét vẽ đơn trên GMC cũng không đủ để kết luận về mọi chi tiết hình học hay trạng thái của từng đối tượng OSM.

## Quyết định ở bước này

| Câu hỏi | Trạng thái |
| --- | --- |
| Hai hình OSM có gần như cùng vị trí không? | **Có**, theo node chung và phép đo hình học |
| `S3` có trong AIP/GMC không? | **Có**, theo mã/tên trên nguồn chính thức |
| Đã chứng minh hai OSM Way là cùng một đối tượng vận hành để xóa một Way chưa? | **Chưa** |
| Có sửa hoặc xóa Way trong graph V1 không? | **Không**; giữ `F0017` và `review_only` |

Để đóng cờ cần thêm bằng chứng gắn đúng hình học nguồn với hạ tầng thật, ví dụ lịch sử chỉnh sửa OSM và đối chiếu bản đồ chính thức có kiểm soát tọa độ hoặc xác nhận của người am hiểu sân bay. Khi có quyết định được nhóm duyệt, tạo graph phiên bản mới; không ghi đè V1.
