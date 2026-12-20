# 🗂️ Bảng chuyển dữ liệu VVNB Spatial

Tài liệu này ghi lại cách chuyển phần **EDA và preprocessing không gian Nội Bài** từ project nguồn sang repo tích hợp `Airport-Taxiway-Congestion-STGNN`.

## ✅ Các tệp đã chuyển

| Nhóm | Vị trí cũ trong `vvnb_spatial_collection` | Vị trí mới trong repo tích hợp |
| --- | --- | --- |
| Raw OSM | `data/raw/osm/*` | `data/raw/vvnb/osm/*` |
| GeoJSON chuẩn hóa | `data/processed/osm/*` | `data/processed/vvnb/spatial/*` |
| Notebook thu thập | `notebooks/01_vvnb_raw_collection_review.ipynb` | `notebooks/vvnb_spatial/01_raw_collection_review.ipynb` |
| Notebook EDA | `notebooks/02_vvnb_spatial_eda.ipynb` | `notebooks/vvnb_spatial/02_spatial_eda.ipynb` |
| Script vẽ QC raw | `scripts/plot_raw_spatial_qc.py` | `src/collection/vvnb_spatial/plot_raw_qc.py` |
| Script EDA | `scripts/vvnb_spatial_eda.py` | `src/preprocessing/vvnb_spatial/eda.py` |
| Script preprocessing | `scripts/preprocess_vvnb_spatial.py` | `src/preprocessing/vvnb_spatial/preprocess.py` |
| Script kiểm tra | `scripts/verify_vvnb_spatial.py` | `src/preprocessing/vvnb_spatial/verify.py` |
| Script proximity | `scripts/plot_proximity_review.py` | `src/preprocessing/vvnb_spatial/plot_proximity.py` |
| Test EDA | `tests/test_spatial_eda.py` | `tests/vvnb_spatial/test_spatial_eda.py` |
| Tài liệu VVNB | `docs/reports`, `docs/references`, `docs/progress` liên quan | `docs/vvnb_spatial/` |
| Ảnh và báo cáo QC | `outputs/maps`, `outputs/reports` liên quan | `results/vvnb_spatial/maps`, `results/vvnb_spatial/reports` |
| Requirements | `requirements-eda.txt` | `requirements/vvnb_spatial_eda.txt` |

## 🧩 Các tệp chuyển bổ sung

| Nhóm | Vị trí cũ | Vị trí mới |
| --- | --- | --- |
| Physical Graph V1 | `data/processed/physical_graph/v1/*` | `data/processed/vvnb/physical_graph/v1/*` |
| Script graph | `scripts/build_vvnb_physical_graph.py`, `scripts/verify_vvnb_physical_graph.py` | `src/graph/vvnb_spatial/` |
| Báo cáo topology | `docs/reports/F0017_*`, `F0018_*`, `PHYSICAL_GRAPH_V1_REPORT.md` | `docs/vvnb_spatial/` |
| Gói bàn giao raw | `docs/reports/RAW_COLLECTION_HANDOFF.md` | `docs/vvnb_spatial/RAW_COLLECTION_HANDOFF.md` |
| Dữ liệu mặt đất | `download_position_full_v2.py`, `scripts/pilot_vvnb_ground_august.py` | `src/collection/vvnb_ground/` |
| Tài liệu mặt đất | `docs/progress/VVNB_GROUND_AUG2026_PILOT.md` | `docs/vvnb_ground/` |
| Requirements mặt đất | `requirements-ground.txt` | `requirements/vvnb_ground.txt` |

## ⏳ Chưa chuyển trong đợt này

- Map Matching, dữ liệu máy bay, dữ liệu thời tiết và mô hình dự báo.
- Các tài liệu/rule chỉ phục vụ agent, không thuộc sản phẩm nghiên cứu.

Các phần trên vẫn được giữ ở project nguồn và sẽ chỉ chuyển khi có phạm vi hoặc Approval riêng.

## 🔍 Kiểm tra sau chuyển

- `src.preprocessing.vvnb_spatial.verify`: **PASS — 313 đối tượng, 18 cờ; checksum khớp manifest**.
- `unittest`: **7/7 PASS**.
- Notebook JSON hợp lệ: `01_raw_collection_review.ipynb` và `02_spatial_eda.ipynb`.
- Raw snapshot vẫn giữ nguyên; thay đổi manifest chỉ cập nhật đường dẫn mới trong repo tích hợp.

## 📌 Lưu ý Git

Repo tích hợp đang bỏ qua một số thư mục dữ liệu bằng `.gitignore` (ví dụ `data/raw`, `data/processed`, CSV). Vì vậy các tệp đã chuyển có thể tồn tại trên máy nhưng chưa xuất hiện trong `git status` nếu chưa được cho phép force-add trong một commit riêng.
