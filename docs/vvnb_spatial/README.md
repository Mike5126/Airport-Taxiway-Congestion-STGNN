# 🛫 VVNB Spatial EDA & Preprocessing

Project này lưu phần **khảo sát dữ liệu không gian (EDA)** và **chuẩn hóa dữ liệu không gian (preprocessing)** cho sân bay Nội Bài — mã ICAO `VVNB`.

Phần này lưu dữ liệu không gian, kết quả EDA/preprocessing và Physical Graph V1 để nhóm tiếp tục kiểm định và chuẩn bị Map Matching.

> ✅ **Đã hoàn thành:** thu thập raw OSM, EDA, chuẩn hóa GeoJSON và kiểm tra chất lượng.  
> ✅ **Đã chuyển thêm:** Physical Graph V1 và các báo cáo topology. Map Matching, dữ liệu máy bay, dữ liệu thời tiết và mô hình dự báo vẫn chưa triển khai.

## 🎯 Kết quả chính

Snapshot OSM ngày **13/12/2026** gồm **313 đối tượng** thuộc sáu lớp:

| Lớp dữ liệu | Số lượng |
| --- | ---: |
| Taxiway | 134 |
| Runway | 2 |
| Apron | 3 |
| Holding position | 43 |
| Parking position | 130 |
| Aerodrome | 1 |

Kết quả kiểm tra:

- Spatial verification: **PASS — 313 đối tượng**.
- Có **18 cờ hình học/kết nối cần xem lại**.
- Có **57 Way taxiway thiếu `ref`**; chưa tự đặt tên.
- Raw giữ nguyên ID, tags và geometry nguồn.
- GeoJSON chuẩn hóa dùng tọa độ EPSG:4326.
- Khoảng cách trong các bảng QC được tính bằng EPSG:32648.

Các cờ là vị trí cần kiểm tra thêm, **không phải 18 lỗi đã được xác nhận**.

## 🧭 Quy trình đã thực hiện

```text
Raw OSM
   ↓
Kiểm tra schema và checksum
   ↓
EDA thuộc tính và hình học
   ↓
Chuẩn hóa sang GeoJSON
   ↓
Kiểm tra phạm vi, hình học và các cờ kết nối
   ↓
Chuẩn bị đầu vào cho Physical Graph
```

EDA và preprocessing **không tự nối, snap, gộp, xóa hoặc sửa hình học**. Các vị trí nghi vấn được giữ lại dưới dạng cờ để nhóm xem xét riêng.

## 📖 Nên đọc theo thứ tự nào?

| Thứ tự | File | Nội dung |
| ---: | --- | --- |
| 1 | [RAW_COLLECTION_REPORT.md](RAW_COLLECTION_REPORT.md) | Dữ liệu được lấy từ đâu và có giới hạn gì |
| 2 | [01_vvnb_raw_collection_review.ipynb](../../notebooks/vvnb_spatial/01_raw_collection_review.ipynb) | Schema Node/Way/Relation, thống kê và checksum |
| 3 | [SOURCE_REFERENCES.md](SOURCE_REFERENCES.md) | Nguồn GMC/AIP được dùng để tham khảo |
| 4 | [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md) | Đối chiếu mã taxiway, runway và apron với AIP |
| 5 | [02_vvnb_spatial_eda.ipynb](../../notebooks/vvnb_spatial/02_spatial_eda.ipynb) | EDA thuộc tính, hình học, ROI và các vị trí gần nhau |
| 6 | [SPATIAL_PREPROCESSING_REPORT.md](SPATIAL_PREPROCESSING_REPORT.md) | Cách chuẩn hóa và kết quả QC |
| 7 | [PROXIMITY_REVIEW_GROUPS.md](PROXIMITY_REVIEW_GROUPS.md) | Rà soát các cụm đường gần nhau, chưa quyết định nối đường |
| 8 | [MIGRATION_MAP.md](MIGRATION_MAP.md) | Bảng ánh xạ tệp từ project cũ sang repo tích hợp |

## 📁 Dữ liệu và đầu ra

### Physical Graph V1

- [Báo cáo Physical Graph](PHYSICAL_GRAPH_V1_REPORT.md)
- [Node CSV](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1_nodes.csv)
- [Edge CSV](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1_edges.csv)
- [Graph GeoJSON](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1.geojson)
- [GraphML](../../data/processed/vvnb/physical_graph/v1/vvnb_physical_graph_20261213_v1.graphml)
- [QC graph](../../results/vvnb_spatial/reports/vvnb_physical_graph_20261213_v1_qc.json)

### Dữ liệu nguồn

- [Raw OSM JSON](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json)
- [Raw manifest](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.manifest.json)

Raw snapshot được giữ nguyên để có thể kiểm tra lại nguồn và tái lập kết quả.

### Dữ liệu sau preprocessing

- [GeoJSON chuẩn hóa](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.geojson)
- [Manifest GeoJSON](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.manifest.json)
- [QC JSON](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_qc.json)
- [CSV các cờ kết nối](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv)

GeoJSON giữ `object_key`, OSM ID, tags nguồn, loại hình học và các cờ liên quan. CSV dùng để tra hai đối tượng, loại cờ và khoảng cách của từng trường hợp.

### Ảnh kiểm tra

- [Phạm vi và phân bố](../../results/vvnb_spatial/maps/vvnb_eda_scope_20261215_v1.png)
- [Giao cắt và chồng hình](../../results/vvnb_spatial/maps/vvnb_eda_relations_20261215_v1.png)
- [Độ nhạy khoảng cách 1/3/5 m](../../results/vvnb_spatial/maps/vvnb_eda_proximity_20261215_v1.png)
- [QC `ref` và `disused`](../../results/vvnb_spatial/maps/vvnb_raw_ref_qc_20261213_v1.png)
- [Phóng to 8 vị trí cần xem](../../results/vvnb_spatial/maps/vvnb_proximity_review_20261218_v1.png)

## ▶️ Cách kiểm tra lại

Tạo môi trường Python 3.12 rồi cài các thư viện:

```bash
python3 -m venv .venv-eda
source .venv-eda/bin/activate
pip install -r requirements/vvnb_spatial_eda.txt
```

Kiểm tra dữ liệu đã chuẩn hóa:

```bash
.venv-eda/bin/python -m src.preprocessing.vvnb_spatial.verify
```

Kết quả mong đợi:

```text
PASS: 313 đối tượng, 18 cờ; tọa độ và tag nguồn khớp; checksum các file khớp manifest.
```

Tạo lại GeoJSON trong thư mục chưa có file cùng tên:

```bash
.venv-eda/bin/python -m src.preprocessing.vvnb_spatial.preprocess
```

Chạy kiểm thử logic EDA:

```bash
.venv-eda/bin/python -m unittest -q tests/vvnb_spatial/test_spatial_eda.py
```

Mở notebook bằng Jupyter hoặc VS Code. Notebook không gọi API và không sửa raw snapshot.

## ⚠️ Giới hạn hiện tại

- 18 cờ chỉ là vị trí cần xác minh, chưa phải lỗi topology đã kết luận.
- 57 Way taxiway thiếu `ref` chưa được suy đoán tên.
- GMC/AIP mới hỗ trợ đối chiếu mã và khu vực tổng quan; chưa georeference để xác nhận mọi khoảng hở vài mét.
- Dữ liệu OSM chưa được xác nhận là ranh giới vận hành hoặc pháp lý đầy đủ của sân bay.
- Physical Graph V1 đã chuyển sang repo, nhưng vẫn là bản thử nghiệm; các edge `review_only` chưa được dùng cho Map Matching hay phân tích ùn tắc chính thức.
- Chưa thực hiện Map Matching, Feature Engineering cho máy bay, Label Generation hoặc Model Training.

## 🔜 Bước tiếp theo

Sau khi nhóm duyệt gói hiện tại, bước kế tiếp là kiểm định **Physical Graph V1** và thiết kế Map Matching. Không sử dụng các cờ chưa được xác minh để kết luận kết nối vận hành.

## 📜 Nguồn và giấy phép

Dữ liệu OSM được sử dụng theo ODbL 1.0 và ghi công © OpenStreetMap contributors. GMC/AIP chỉ được lưu dưới dạng metadata và liên kết tham khảo; điều kiện tái phân phối riêng của AIP chưa được xác minh.
