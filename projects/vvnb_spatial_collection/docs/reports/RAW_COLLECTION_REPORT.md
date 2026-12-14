# 📦 Kết quả thu thập không gian Nội Bài

Created: 2026-12-13  
Last Updated: 2026-12-13

> ✅ **Đã lưu snapshot raw OSM và kiểm tra tính toàn vẹn.**
>
> **313 đối tượng · 6 lớp · 77 Node · 235 Way · 1 Relation**

## 📦 1. Tổng quan snapshot

Đợt thu thập này lưu dữ liệu không gian sân bay Nội Bài (VVNB) để nhóm xử lý sau. Raw JSON giữ nguyên byte phản hồi từ Overpass, gồm tags và geometry trả về.

- **Dataset:** `vvnb_osm_raw_20261213_v1`.
- **Thời điểm nhận:** 13/12/2026, 16:43:57 (UTC+7).
- **Dung lượng:** 183.837 bytes.
- **Nguồn:** OpenStreetMap qua Overpass API.
- **Phạm vi:** aerodrome area VVNB; area ID nhận diện khi probe: `3620136775`.
- **Tọa độ:** latitude/longitude WGS84 (EPSG:4326).
- **License:** ODbL 1.0 — © OpenStreetMap contributors.

Mốc cơ sở dữ liệu OSM: `2026-12-13T09:42:51Z`, khác với thời điểm nhận phản hồi. Query và metadata nguồn đầy đủ nằm trong manifest.

## 📊 2. Đã thu thập những gì?

Snapshot có **313 đối tượng thuộc 6 lớp**: 134 taxiway, 2 runway, 3 apron, 43 holding position, 130 parking position và 1 aerodrome relation. Về kiểu OSM, tổng cộng có 77 Node, 235 Way và 1 Relation.

Phân rã đầy đủ theo lớp, kiểu đối tượng và tỷ lệ thiếu `ref` được trình bày trong notebook [01_vvnb_raw_collection_review.ipynb](../../notebooks/01_vvnb_raw_collection_review.ipynb), để báo cáo này giữ vai trò tóm tắt kết quả thay vì lặp lại bảng kiểm tra.

> ⚠️ **130 đối tượng parking không đồng nghĩa 130 vị trí đỗ riêng biệt.** Chưa gộp hoặc loại trùng giữa Node và Way theo ý nghĩa thực tế.

`ref`, `name` và trạng thái hoạt động được giữ nếu nguồn cung cấp; không tự bổ sung trường thiếu.

## 📁 3. File kết quả

- **[Mở raw JSON](../../data/raw/osm/vvnb_osm_raw_20261213_v1.json)** — dữ liệu gốc cho giai đoạn xử lý sau.
- **[Mở manifest](../../data/raw/osm/vvnb_osm_raw_20261213_v1.manifest.json)** — query, endpoint, thời gian, ROI, license, thống kê và SHA256.

Luồng đã thực hiện:

```text
Chọn area VVNB → Probe sáu lớp → Lưu raw JSON → Tạo manifest → Đọc lại kiểm tra
```

Năm lớp hạ tầng được chọn bằng `nwr` trong area; aerodrome relation được chọn riêng theo tags VVNB. Query xuất `out body geom`, giữ nguyên các đối tượng trả về.

## 🔎 4. Kết quả kiểm tra

Raw đã được đọc lại và kiểm tra tính toàn vẹn: byte/kích thước/SHA256 khớp manifest, JSON parse được, thống kê khớp trước khi lưu, đủ sáu lớp, không trùng khóa `(type, id)`, geometry và tọa độ vượt qua các kiểm tra cơ bản.

Bằng chứng và chuỗi SHA256 nằm tại các mục `verification`, `statistics` và `raw_file` trong manifest. Notebook [01_vvnb_raw_collection_review.ipynb](../../notebooks/01_vvnb_raw_collection_review.ipynb) chứa bảng kiểm tra có thể chạy lại; không thực hiện biến đổi raw.

### 🟡 Chưa xác minh

- Tính hợp lệ topology của hình học.
- Mọi tọa độ có nằm trong polygon sân bay hay không.
- Độ đầy đủ so với hạ tầng thực tế và độ chính xác vận hành.

## ⚠️ 5. Giới hạn dữ liệu

- **Đơn vị đếm là đối tượng OSM:** không mặc định mỗi đối tượng tương ứng một công trình/vị trí vật lý riêng.
- **Phạm vi là Technical ROI:** area OSM không phải xác nhận ranh giới pháp lý. Bộ lọc có thể lấy Way cắt qua biên; geometry không được clip.
- **Thông tin phụ thuộc query:** `out body geom` có ID, tags, node references/members và geometry trả về; không có lịch sử chỉnh sửa từng đối tượng hoặc tất cả node phụ thuộc dưới dạng bản ghi độc lập.
- **Đối chiếu nguồn chính thức mới hoàn thành một phần:** đã đối chiếu mã/tên; phạm vi hình học và các điểm holding/parking chưa được xác nhận đầy đủ.

🔎 [Kết quả đối chiếu OSM–AIP](OSM_AIP_CROSSCHECK.md): 30 mã taxiway có tương ứng; V5/V6/V7 chưa có ref cùng mã; W11/W12/W14 được AIP ghi dưới nhóm taxilane. Hai cặp runway và ba tên apron có tương ứng. Chi tiết OSM ID, bằng chứng và giới hạn nằm trong báo cáo đối chiếu.

🖼️ [Ảnh QC ref/disused](../../outputs/maps/vvnb_raw_ref_qc_20261213_v1.png): nhận diện các đoạn thiếu ref và khu vực cần kiểm tra thêm; marker kiểm tra không thay thế tên đường lăn chính thức.

📚 Nguồn chính thức và tình trạng xác minh: [GMC_AIP_REFERENCES.md](../references/GMC_AIP_REFERENCES.md).

🧭 Tiến độ, việc còn thiếu và bước tiếp theo: [COLLECTION_PLAN_STATUS.md](../progress/COLLECTION_PLAN_STATUS.md).

## 🛠️ Ghi chú kỹ thuật

Hai lần POST tới máy chủ chính trả HTTP 502; máy chủ dự phòng trả nội dung không đọc được thành JSON. Các phản hồi lỗi không được lưu thành snapshot. Lần GET thành công tại `https://overpass-api.de/api/interpreter` tạo snapshot được báo cáo ở trên.
