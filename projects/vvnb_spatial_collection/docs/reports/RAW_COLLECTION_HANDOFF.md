# 📦 Gói bàn giao — Thu thập không gian Nội Bài

Created: 2026-12-13  
Last Updated: 2026-12-13

> ✅ **Phạm vi bàn giao:** raw spatial snapshot OSM của sân bay Nội Bài (VVNB), metadata nguồn, kiểm tra QC và tài liệu tái lập.  
> ⚠️ **Chưa bao gồm:** preprocessing, normalized dataset, graph, Map Matching, feature, label hoặc model.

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
| Raw | [vvnb_osm_raw_20261213_v1.json](../../data/raw/osm/vvnb_osm_raw_20261213_v1.json) | Dữ liệu gốc, không chỉnh sửa |
| Manifest | [vvnb_osm_raw_20261213_v1.manifest.json](../../data/raw/osm/vvnb_osm_raw_20261213_v1.manifest.json) | Query, endpoint, thời điểm, thống kê, license và checksum |
| Báo cáo raw | [RAW_COLLECTION_REPORT.md](RAW_COLLECTION_REPORT.md) | Kết quả thu thập và giới hạn |
| Đối chiếu | [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md) | Bằng chứng OSM ↔ AIP/GMC |
| Nguồn chính thức | [GMC_AIP_REFERENCES.md](../references/GMC_AIP_REFERENCES.md) | Metadata và URL nguồn GMC/AIP |
| Notebook | [01_vvnb_raw_collection_review.ipynb](../../notebooks/01_vvnb_raw_collection_review.ipynb) | Xem schema, thống kê, QC và kiểm tra checksum |
| Ảnh QC | [vvnb_raw_ref_qc_20261213_v1.png](../../outputs/maps/vvnb_raw_ref_qc_20261213_v1.png) | Trực quan `ref`, thiếu `ref` và `disused` |
| Audit QC | [vvnb_raw_ref_qc_20261213_v1.json](../../outputs/reports/vvnb_raw_ref_qc_20261213_v1.json) | Danh sách 57 Way thiếu `ref` và marker |

## 🔐 3. Tính toàn vẹn

- SHA256 raw: `263ef8f85c26671ed560a5ff88bc2fdf01d060f7e2a97d352e135ff1ab9fdef1`.
- Dung lượng raw: `183837` bytes.
- Manifest ghi nhận cùng checksum, kích thước và thống kê.
- Notebook xác nhận lại checksum khi chạy cell cuối.

## 🔎 4. Những gì đã kiểm tra

- JSON đọc được và thống kê khớp manifest.
- Có đủ sáu lớp đã duyệt.
- Không trùng khóa `(type, id)`.
- Geometry và tọa độ vượt qua kiểm tra cơ bản.
- 30 mã taxiway có tương ứng trong AIP.
- Hai cặp runway và ba tên apron có tương ứng semantic.
- V5/V6/V7 chưa có `ref` cùng mã trong snapshot.
- W11/W12/W14 được AIP ghi dưới nhóm taxilane.

Chi tiết đối tượng, OSM ID và nguồn AIP nằm trong [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md), không lặp lại ở đây.

## ⚠️ 5. Giới hạn cần bàn giao kèm dữ liệu

- Đối chiếu hình học với GMC/AIP chưa phải phép chồng lớp georeference.
- Chưa xác nhận đầy đủ holding position, parking position và phạm vi vận hành.
- 57 Way thiếu `ref` chưa được gán tên hoặc chức năng.
- Không suy ra V5/V6/V7 từ vị trí lân cận.
- `aerodrome area` là Technical ROI OSM, không phải ranh giới pháp lý.
- License AIP/GMC tái phân phối riêng chưa xác minh; không áp dụng ODbL của OSM cho AIP.

## ▶️ 6. Cách kiểm tra và tái lập

1. Mở notebook từ thư mục project.
2. Chọn kernel `noibai-taxiway-graph`.
3. Chạy **Run All**.
4. Kiểm tra bảng thống kê, bảng `PASS`, ảnh QC và cell xác nhận checksum cuối.
5. Đối chiếu checksum với manifest trước khi chuyển raw cho nhóm.

Notebook chỉ đọc raw và manifest; không gọi API, không biến đổi dữ liệu và không tạo dataset xử lý mới.

## ✅ 7. Tiêu chí nghiệm thu bàn giao

### 🔍 Kiểm tra nội bộ đã thực hiện

- ✅ 46 liên kết nội bộ trong các tài liệu chính đều trỏ tới tệp tồn tại.
- ✅ Raw checksum và kích thước khớp manifest.
- ✅ Notebook có 15 cell; 7 cell Python vượt qua kiểm tra cú pháp.
- ✅ Audit QC tham chiếu đúng raw snapshot và có đủ 57 marker thiếu `ref`.
- ✅ `git diff --check` không phát hiện lỗi khoảng trắng.

Các mục dưới đây vẫn chờ người nhận xác nhận:

- [ ] Người nhận mở được raw JSON và manifest.
- [ ] Checksum raw khớp manifest.
- [ ] Người nhận hiểu sáu lớp và kiểu Node/Way/Relation.
- [ ] Người nhận đọc được kết quả đối chiếu OSM–AIP và các giới hạn.
- [ ] Người nhận chạy được notebook QC.
- [ ] Không dùng raw snapshot này như graph hoặc dữ liệu Map Matching khi chưa có bước xử lý được phê duyệt.

Trạng thái tiến độ được quản lý tại [COLLECTION_PLAN_STATUS.md](../progress/COLLECTION_PLAN_STATUS.md).
