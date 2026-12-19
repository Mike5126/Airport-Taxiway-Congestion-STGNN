# 🛫 Thu thập dữ liệu không gian sân bay Nội Bài

Project `vvnb_spatial_collection` lưu dữ liệu không gian **Nội Bài — VVNB** từ OpenStreetMap (OSM), thông tin nguồn và kết quả kiểm tra để bàn giao cho nhóm nghiên cứu.

> 📦 **Sản phẩm hiện tại:** bộ dữ liệu raw ban đầu, manifest, notebook kiểm tra và ảnh QC.  
> 🟡 **Trạng thái:** đã kiểm tra tính toàn vẹn; chưa xác nhận đầy đủ độ phủ hạ tầng thực tế.

## 🎯 Đã thu thập gì?

Snapshot ngày **13/12/2026**, gồm **313 đối tượng OSM** thuộc sáu lớp:

| Lớp | Nội dung | Số đối tượng |
| --- | --- | ---: |
| Taxiway | Đường lăn | 134 |
| Runway | Đường băng | 2 |
| Apron | Sân đỗ | 3 |
| Holding position | Vị trí chờ | 43 |
| Parking position | Vị trí đỗ | 130 |
| Aerodrome | Đối tượng sân bay/ranh giới OSM | 1 |

Raw giữ nguyên geometry, ID và tags nguồn, bao gồm `ref`, tên và trạng thái nếu có. Tọa độ lưu theo WGS84 (EPSG:4326). Thông tin GMC/AIP được lưu dưới dạng metadata và liên kết tham chiếu.

**Số đối tượng OSM không đồng nghĩa số công trình riêng biệt**; ví dụ 130 đối tượng parking chưa được xác nhận là 130 vị trí đỗ khác nhau.

## 📖 Nhóm nên xem file nào trước?

| Thứ tự | Mở file | Xem để hiểu gì? |
| ---: | --- | --- |
| **1** | [Tài liệu bàn giao](docs/reports/RAW_COLLECTION_HANDOFF.md) | Sản phẩm, giới hạn và checklist nghiệm thu |
| **2** | [Ảnh bản đồ QC](outputs/maps/vvnb_raw_ref_qc_20261213_v1.png) | Hình học tổng quan, đoạn có/thiếu `ref` và `disused` |
| **3** | [Notebook xem và kiểm tra raw](notebooks/01_vvnb_raw_collection_review.ipynb) | Schema Node/Way/Relation, mẫu dữ liệu, thống kê, checksum và tra marker |
| **4** | [Báo cáo đối chiếu OSM–AIP](docs/reports/OSM_AIP_CROSSCHECK.md) | Mã/tên tương ứng, khác biệt và những điểm chưa xác minh |
| **5** | [Metadata GMC/AIP](docs/references/GMC_AIP_REFERENCES.md) | Nguồn chính thức, phiên bản, ngày hiệu lực và điều kiện sử dụng đã ghi nhận |
| **6** | [Raw JSON](data/raw/osm/vvnb_osm_raw_20261213_v1.json) và [manifest](data/raw/osm/vvnb_osm_raw_20261213_v1.manifest.json) | Dữ liệu đầu vào, query, thời gian, license và checksum để nhóm tiếp tục xử lý |

**Nếu chỉ cần nắm kết quả:** đọc mục 1 và xem ảnh ở mục 2 trước. Thành viên phụ trách xử lý dữ liệu nên xem tiếp notebook rồi mở raw cùng manifest.

## 🔎 Cần lưu ý trước khi sử dụng

- Đã kiểm tra checksum/kích thước, thống kê, khóa `(type, id)` và tọa độ/geometry cơ bản. Đây chưa phải kiểm định topology hoặc độ chính xác vận hành.
- Có **57 Way taxiway thiếu `ref`**. V5/V6/V7 chưa có `ref` cùng mã trong snapshot; chưa được phép suy ra tên từ vị trí lân cận.
- Chưa xác minh đầy đủ holding, parking và phạm vi hình học toàn sân bay. Area OSM là phạm vi kỹ thuật, không phải ranh giới pháp lý.
- Bộ dữ liệu này chưa có graph, kết quả Map Matching, dữ liệu chuyển động máy bay hoặc thời tiết. Nhóm cần các bước xử lý tiếp theo để sử dụng cho mô hình.
- Dữ liệu OSM mang giấy phép **ODbL**, ghi công **© OpenStreetMap contributors**. Điều kiện tái phân phối riêng của GMC/AIP chưa được xác minh; xem hồ sơ nguồn trước khi sử dụng lại tài liệu chính thức.

## ▶️ Xem notebook

Notebook đã lưu output để đọc kết quả. Để chạy lại, chọn kernel Python phù hợp rồi **Run All**; notebook chỉ đọc file trong project và không gọi API.

Kernel đã dùng trên máy người thu thập: `noibai-taxiway-graph`. Tên kernel này không mặc định tồn tại trên máy thành viên khác. Notebook sử dụng thư viện chuẩn Python và `IPython`; project hiện chưa có môi trường riêng hoặc file dependency được chốt cho việc bàn giao.

Giữ nguyên raw và manifest khi nhận dữ liệu. Nếu cần xử lý, tạo đầu ra riêng để bảo toàn nguồn.

## 📁 Các tài liệu bổ sung

- [Báo cáo thu thập raw](docs/reports/RAW_COLLECTION_REPORT.md): tóm tắt phương pháp và kết quả lưu snapshot.
- [Audit 57 Way thiếu ref](outputs/reports/vvnb_raw_ref_qc_20261213_v1.json): marker và OSM ID để truy nguyên.
- [Script tạo ảnh QC](scripts/plot_raw_spatial_qc.py): vẽ lại ảnh/audit từ raw; cần `matplotlib`.
- [Kế hoạch và tiến độ](docs/progress/COLLECTION_PLAN_STATUS.md): các bước đã làm và phần còn chờ nghiệm thu.

Tài liệu hướng dẫn đọc được cập nhật ngày **14/12/2026**; thời điểm dữ liệu nguồn được ghi riêng trong manifest.

## 🧭 EDA và preprocessing — trạng thái cập nhật 19/12/2026

Phần EDA và preprocessing đã được bổ sung trên nhánh này. Kết quả gồm:

- GeoJSON chuẩn hóa: [vvnb_spatial_normalized_20261213_v1.geojson](data/processed/osm/vvnb_spatial_normalized_20261213_v1.geojson).
- Notebook EDA mở rộng: [02_vvnb_spatial_eda.ipynb](notebooks/02_vvnb_spatial_eda.ipynb).
- Báo cáo chuẩn hóa: [SPATIAL_PREPROCESSING_REPORT.md](docs/reports/SPATIAL_PREPROCESSING_REPORT.md).
- CSV 18 cờ cần xem lại: [vvnb_spatial_normalized_20261213_v1_connection_flags.csv](outputs/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv).
- Ảnh EDA: [scope](outputs/maps/vvnb_eda_scope_20261215_v1.png), [relations](outputs/maps/vvnb_eda_relations_20261215_v1.png), [proximity](outputs/maps/vvnb_eda_proximity_20261215_v1.png).
- Rà soát 8 vị trí gần nhau: [PROXIMITY_REVIEW_GROUPS.md](docs/reports/PROXIMITY_REVIEW_GROUPS.md) và [ảnh phóng to](outputs/maps/vvnb_proximity_review_20261218_v1.png).

Kết quả verification hiện tại là **PASS — 313 đối tượng, 18 cờ**. Preprocessing chỉ giữ nguyên dữ liệu nguồn, chuẩn hóa định dạng và ghi cờ chất lượng; chưa snap, nối, gộp, xóa hoặc sửa geometry.

Physical Graph V1, Map Matching và dữ liệu máy bay chưa được đưa vào lần cập nhật này. Physical Graph sẽ được bàn giao bằng commit riêng sau khi hoàn thiện kiểm định topology.
