# Rà soát F0018 — taxiway giao với parking position

Cập nhật: 18/12/2026  
Trạng thái: **giữ cờ; chưa tạo kết nối taxiway–parking**.

## Kết luận ngắn

`way/1468291509` là một Way `aeroway=taxiway` dài khoảng 221,43 m. `way/621721162` là một Way `aeroway=parking_position` dài khoảng 193,15 m và không có `ref`. Hai hình cắt nhau tại `105.813435991, 21.213053897`.

Điểm cắt nằm trên **đoạn cuối của Way taxiway, còn khoảng 16,913 m tới node cuối**, và ở **phần giữa của Way parking**. Hai đối tượng không có chung OSM node ID tại điểm đó. Vì vậy chưa có bằng chứng để coi đây là một điểm nối taxiway trong Physical Graph; cũng chưa có lý do để sửa hoặc xóa một đối tượng.

Graph V1 giữ Way taxiway và gắn `F0018`, trạng thái `review_only`. Parking vẫn chỉ là lớp tham chiếu trong dữ liệu không gian, không trở thành edge của graph.

## Bằng chứng từ raw OSM

| Nội dung | Taxiway | Parking position |
| --- | --- | --- |
| OSM ID | `way/1468291509` | `way/621721162` |
| Tags | `aeroway=taxiway` | `aeroway=parking_position` |
| `ref` | không có | không có |
| Số node nguồn | 6 | 6 |
| Chiều dài đo tạm | 221,432859 m | 193,147831 m |
| Vị trí điểm giao trên đường | 204,519907 m từ đầu, còn 16,912952 m tới cuối | 106,671754 m từ đầu, tức phần giữa đường |
| OSM node chung tại điểm giao | Không | Không |

Điểm giao **không trùng** node cuối `13466700095` của taxiway; khoảng cách từ điểm giao tới node này là 16,913 m. Trên parking, điểm đó cũng không phải một node riêng; nó nằm trên đoạn giữa các node nguồn của parking. Đây là lý do EDA ghi `NO_SHARED_NODE_AT_POINT`.

Chi tiết cờ nằm trong [CSV kết nối](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv), dòng `F0018`. Way taxiway tương ứng trong graph là [edge CSV](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1_edges.csv), với các edge từ `way/1468291509` mang `F0018`.

## Đối chiếu với nguồn chính thức

Sơ đồ GMC và sơ đồ Aircraft Parking/Docking của Nội Bài thể hiện đồng thời taxiway và khu vực sân đỗ, nhưng tài liệu không gắn OSM ID hoặc tọa độ của hai Way này. OSM parking cũng không có `ref`, nên chưa thể chỉ ra đây là stand nào hoặc đường tiếp cận nào trên chart. Nguồn chính thức hỗ trợ việc xem vị trí này như khu vực taxiway–apron/parking cần đối chiếu; nó chưa đủ để tự tạo node nối cho graph.

## Quyết định xử lý

| Câu hỏi | Kết quả |
| --- | --- |
| Hai hình có giao nhau không? | Có, tại một điểm |
| Điểm giao có chung OSM node ID không? | Không |
| Taxiway có được giữ trong graph V1 không? | Có, nhưng `review_only` |
| Parking có được đưa thành edge graph không? | Không |
| Có tự tạo node nối tại điểm giao không? | Không |
| Có sửa hoặc xóa geometry không? | Không |

F0018 được xem là **điểm taxiway chạm/cắt đối tượng parking chưa đủ thông tin**, không phải bằng chứng graph bị đứt. Nếu sau này cần mô hình hóa luồng từ taxiway vào vị trí đỗ, nhóm phải chốt riêng Segment Graph hoặc lớp kết nối parking, rồi đối chiếu từng vị trí với nguồn chính thức. Quyết định đó nằm ngoài Physical Graph V1 hiện tại.
