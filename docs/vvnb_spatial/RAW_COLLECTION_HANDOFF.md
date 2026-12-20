# 📦 Gói bàn giao — Thu thập không gian Nội Bài

Created: 2026-12-13  
Last Updated: 2026-12-17

> ✅ **Phạm vi bàn giao:** raw spatial snapshot OSM của sân bay Nội Bài (VVNB), metadata nguồn, kiểm tra QC và tài liệu tái lập.  
> ⚠️ **Chưa bao gồm:** preprocessing, normalized dataset, graph, Map Matching, feature, label hoặc model.

Tài liệu này mô tả **gói raw ban đầu**. Bước chuẩn hóa được thực hiện sau đó; xem [báo cáo chuẩn hóa và kiểm tra chất lượng](SPATIAL_PREPROCESSING_REPORT.md) để dùng bản GeoJSON mới.

## 🎯 1. Kết quả bàn giao

Snapshot `vvnb_osm_raw_20261213_v1` gồm **313 đối tượng thuộc 6 lớp**:

- Taxiway: 134 Way.
- Runway: 2 Way.
- Apron: 3 Way.
- Holding position: 43 Node.
- Parking position: 130 đối tượng.
- Aerodrome relation: 1 Relation.

Tổng kiểu OSM: 77 Node, 235 Way và 1 Relation. Raw giữ nguyên tags và geometry do Overpass trả về; không tự bổ sung `ref` hoặc sửa trạng thái vận hành.

## 📁 2. Tệp chính

| Nhóm | Tệp | Vai trò |
| --- | --- | --- |
| Raw | [vvnb_osm_raw_20261213_v1.json](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json) | Dữ liệu gốc, không chỉnh sửa |
| Manifest | [vvnb_osm_raw_20261213_v1.manifest.json](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.manifest.json) | Query, endpoint, thời điểm, thống kê, license và checksum |
| Báo cáo raw | [RAW_COLLECTION_REPORT.md](RAW_COLLECTION_REPORT.md) | Kết quả thu thập và giới hạn |
| Đối chiếu | [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md) | Bằng chứng OSM ↔ AIP/GMC |
| Nguồn chính thức | [SOURCE_REFERENCES.md](SOURCE_REFERENCES.md) | Metadata và URL nguồn GMC/AIP |
| Notebook 01 | [01_raw_collection_review.ipynb](../../notebooks/vvnb_spatial/01_raw_collection_review.ipynb) | Xem dữ liệu gốc có những trường nào, thống kê và kiểm tra file |
| Notebook 02 | [02_spatial_eda.ipynb](../../notebooks/vvnb_spatial/02_spatial_eda.ipynb) | Xem bản đồ và kết quả khảo sát mã, hình dạng, phạm vi, các đường giao hoặc gần nhau |
| Ảnh QC | [vvnb_raw_ref_qc_20261213_v1.png](../../results/vvnb_spatial/maps/vvnb_raw_ref_qc_20261213_v1.png) | Trực quan `ref`, thiếu `ref` và `disused` |
| Audit QC | [vvnb_raw_ref_qc_20261213_v1.json](../../results/vvnb_spatial/reports/vvnb_raw_ref_qc_20261213_v1.json) | Danh sách 57 Way thiếu `ref` và marker |

## 🔐 3. Tính toàn vẹn

- SHA256 raw: `263ef8f85c26671ed560a5ff88bc2fdf01d060f7e2a97d352e135ff1ab9fdef1`.
- Dung lượng raw: `183837` bytes.
- Manifest ghi nhận cùng checksum, kích thước và thống kê.
- Notebook xác nhận lại checksum khi chạy cell cuối.

## 🔎 4. Những gì đã kiểm tra

- JSON đọc được và thống kê khớp manifest.
- Có đủ sáu lớp đã duyệt.
- Không trùng khóa `(type, id)`.
- Hình dạng và tọa độ vượt qua kiểm tra cơ bản. Notebook 02 khảo sát thêm vùng sân bay OSM và quan hệ giữa các đường; xem phần giải thích ở cuối mỗi mục.
- 30 mã taxiway có tương ứng trong AIP.
- Hai cặp đường băng và ba tên sân đỗ có thông tin tương ứng khi đối chiếu tên/mã.
- V5/V6/V7 chưa có `ref` cùng mã trong snapshot.
- W11/W12/W14 được AIP ghi dưới nhóm taxilane.

Chi tiết đối tượng, OSM ID và nguồn AIP nằm trong [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md), không lặp lại ở đây.

## ⚠️ 5. Giới hạn cần bàn giao kèm dữ liệu

- Chưa chồng bản đồ OSM lên sơ đồ GMC/AIP theo cùng hệ tọa độ để so từng vị trí.
- Chưa xác nhận đầy đủ holding position, parking position và phạm vi vận hành.
- 57 Way thiếu `ref` chưa được gán tên hoặc chức năng.
- Không suy ra V5/V6/V7 từ vị trí lân cận.
- Vùng sân bay lấy từ OSM chỉ dùng để khoanh vùng khảo sát; chưa được xác nhận là ranh giới pháp lý hay ranh giới vận hành.
- License AIP/GMC tái phân phối riêng chưa xác minh; không áp dụng ODbL của OSM cho AIP.

## ▶️ 6. Cách đọc và chạy lại

1. Đọc [notebook 01](../../notebooks/vvnb_spatial/01_raw_collection_review.ipynb) để biết file gốc chứa gì và đã được kiểm tra ra sao.
2. Đọc phần **“Đọc nhanh trong 3 phút”** của [notebook 02](../../notebooks/vvnb_spatial/02_spatial_eda.ipynb), rồi xem đoạn **“Kết luận dễ hiểu”** ở cuối mỗi mục. Bảng và bản đồ bên trên là bằng chứng cho các kết luận đó.
3. Muốn chạy lại notebook 01, chọn môi trường Python có `IPython`; kernel `noibai-taxiway-graph` là tên đã dùng trên máy tạo notebook, có thể không có trên máy khác.
4. Muốn chạy lại notebook 02, dùng Python 3.12 và cài thư viện trong [vvnb_spatial_eda.txt](../../requirements/vvnb_spatial_eda.txt), rồi chọn mã tính toán trong [eda.py](../../src/preprocessing/vvnb_spatial/eda.py).
5. Chọn **Run All**, kiểm tra bảng kết quả và mã SHA256 của file gốc so với manifest. Notebook 02 vẽ lại ba ảnh trong `results/vvnb_spatial/maps/` khi chạy.

Hai notebook không gọi API và không sửa file raw. Notebook 02 tạo lại ảnh khảo sát, chưa xuất bộ dữ liệu đã xử lý.

## ✅ 7. Tiêu chí nghiệm thu bàn giao

### 🔍 Kiểm tra nội bộ đã thực hiện

- ✅ 46 liên kết nội bộ trong các tài liệu chính đều trỏ tới tệp tồn tại.
- ✅ Raw checksum và kích thước khớp manifest.
- ✅ Notebook có 15 cell; 7 cell Python vượt qua kiểm tra cú pháp.
- ✅ Audit QC tham chiếu đúng raw snapshot và có đủ 57 marker thiếu `ref`.
- ✅ `git diff --check` không phát hiện lỗi khoảng trắng.
- ✅ Notebook 02 đã chạy thành công 11 cell code và lưu kết quả EDA trong notebook; phần kết luận cho người đọc được bổ sung sau lần chạy này.

Các mục dưới đây vẫn chờ người nhận xác nhận:

- [ ] Người nhận mở được raw JSON và manifest.
- [ ] Checksum raw khớp manifest.
- [ ] Người nhận hiểu sáu lớp và kiểu Node/Way/Relation.
- [ ] Người nhận đọc được kết quả đối chiếu OSM–AIP và các giới hạn.
- [ ] Người nhận chạy được notebook QC.
- [ ] Người nhận đọc được phần kết luận trong notebook EDA và phân biệt kết quả đã kiểm tra với chỗ còn phải xác minh.
- [ ] Không dùng raw snapshot này như graph hoặc dữ liệu Map Matching khi chưa có bước xử lý được phê duyệt.

Trạng thái tiến độ được quản lý tại [PROJECT_STATUS.md](PROJECT_STATUS.md).
