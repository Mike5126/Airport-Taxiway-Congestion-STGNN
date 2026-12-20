# 🔎 Đối chiếu OSM và AIP — Không gian Nội Bài

Created: 2026-12-13  
Last Updated: 2026-12-13

> ✅ Đã đối chiếu designation taxiway/runway và tên apron.
>
> 🟡 Holding, parking và phạm vi hình học chưa đủ bằng chứng để xác nhận đầy đủ. Không sửa raw để khớp AIP.

## 📚 1. Bằng chứng và cách đối chiếu

- Snapshot: [vvnb_osm_raw_20261213_v1.json](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json), 313 đối tượng.
- SHA256 và query: [manifest](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.manifest.json).
- Nguồn chính thức: [AD 2 VVNB, gói hiệu lực 29/10/2026](https://aim.vatm.vn/images/stories/vnaic.vn/SanPhamDichVu/AIPVietNam/AIP/2026-10-29-AIRAC/html/eAIP/VV-AD-2.VVNB-en-GB.html), truy cập trực tiếp bằng HTTP GET ngày 13/12/2026.
- Mục đối chiếu: AD 2.8, AD 2.12; GMC được định danh qua AD 2.24. Metadata và giới hạn chart: [SOURCE_REFERENCES.md](SOURCE_REFERENCES.md).
- Cách làm: đọc tags raw; đếm theo `(type, id)`; so tập `ref` với designation trong các mục AIP. Tên apron được đối chiếu theo ý nghĩa tên, không đo hình học. Nội dung AIP bị đánh dấu xóa không dùng làm thông tin áp dụng.
- Phạm vi kết luận: tương ứng mã/tên, không xác nhận vị trí chính xác, topology, chiều dài, quyền khai thác hoặc trạng thái vận hành.

Trạng thái: ✅ tương ứng · 🟡 khác biệt · 🔎 chỉ thấy ở một nguồn trong phạm vi kiểm tra · ❓ chưa đủ bằng chứng.

## 📊 2. Taxiway — kết quả tổng quan

- 134 Way có `aeroway=taxiway`.
- 77/134 Way có `ref`; 57/134 Way thiếu `ref`.
- 33 giá trị `ref` khác nhau trong OSM.
- AD 2.8, mục 2 liệt kê 33 designation taxiway. Có 30 mã giao với tập OSM.
- V5, V6, V7 có trong danh sách AIP nhưng chưa có `ref` cùng mã trong snapshot.
- W11, W12, W14 nằm trong danh sách taxilane ở AD 2.8, mục remarks. OSM dùng `aeroway=taxiway` cho các Way này; đây là khác biệt mức phân loại, không phải mã không có trong AIP.

Không dùng tỷ lệ mã trùng để đại diện độ phủ chiều dài hoặc độ chính xác bản đồ. Một mã có thể xuất hiện trên nhiều Way.

### ✅ 30 mã có tương ứng trong AD 2.8, mục 2

Mỗi dòng dưới đưa một OSM ID đại diện để truy nguyên; không phải danh sách toàn bộ Way của mã đó. Các Way khác cùng `ref` vẫn giữ trong raw.

| Mã OSM/AIP | OSM Way đại diện | Kết quả |
| --- | --- | --- |
| N | 1312618133 | ✅ Trùng mã |
| N1 | 1470199553 | ✅ Trùng mã |
| N2 | 37377800 | ✅ Trùng mã |
| N3 | 37377801 | ✅ Trùng mã |
| N4 | 37377802 | ✅ Trùng mã |
| N5 | 1470199554 | ✅ Trùng mã |
| P3 | 1312618136 | ✅ Trùng mã |
| P4 | 1149145069 | ✅ Trùng mã |
| P5 | 37377806 | ✅ Trùng mã |
| P6 | 37378234 | ✅ Trùng mã |
| P7 | 1149145071 | ✅ Trùng mã |
| P8 | 37377803 | ✅ Trùng mã |
| P9 | 621721273 | ✅ Trùng mã; xem cảnh báo trạng thái bên dưới |
| S | 37377799 | ✅ Trùng mã |
| S1 | 1312681923 | ✅ Trùng mã |
| S3 | 585469903 | ✅ Trùng mã |
| S4 | 1149145066 | ✅ Trùng mã |
| S5 | 621721261 | ✅ Trùng mã |
| S6 | 1371038666 | ✅ Trùng mã |
| S7 | 37377809 | ✅ Trùng mã |
| S8 | 621721269 | ✅ Trùng mã |
| S9 | 1468291517 | ✅ Trùng mã |
| S10 | 37377808 | ✅ Trùng mã; xem cảnh báo trạng thái bên dưới |
| V | 452788246 | ✅ Trùng mã |
| V1 | 1312681924 | ✅ Trùng mã |
| V2 | 621721650 | ✅ Trùng mã |
| V3 | 1312681927 | ✅ Trùng mã |
| V4 | 1312681929 | ✅ Trùng mã |
| V8 | 943713056 | ✅ Trùng mã |
| V9 | 943713055 | ✅ Trùng mã |

### 🔎 Mã chưa có ref tương ứng và khác biệt phân loại

| Mã | Bằng chứng OSM | Nguồn AIP | Nhận định |
| --- | --- | --- | --- |
| V5 | Chưa có `ref=V5` trong 134 Way taxiway | AD 2.8, mục 2 | 🔎 AIP có mã; chưa kết luận thiếu geometry |
| V6 | Chưa có `ref=V6` | AD 2.8, mục 2 | 🔎 Tương tự V5 |
| V7 | Chưa có `ref=V7` | AD 2.8, mục 2 | 🔎 Tương tự V5 |
| W11 | Way 621721270, ref W11 | AD 2.8, remarks: taxilanes | 🟡 Mã có nguồn; mức phân loại khác |
| W12 | Way 1468291523, ref W12 | AD 2.8, remarks: taxilanes | 🟡 Mã có nguồn; mức phân loại khác |
| W14 | Way 943713053, ref W14 | AD 2.8, remarks: taxilanes | 🟡 Mã có nguồn; mức phân loại khác |

❓ **57 Way thiếu ref:** ví dụ Way 37377804, 37377805, 452788245. Không tự gán chúng thành V5/V6/V7 hoặc taxilane khác bằng khoảng cách/tên lân cận.

⚠️ **Trạng thái cần xem xét riêng:** Way 1468291537 (P9), 37377808 và 621721271 (S10) có `disused=yes`. AIP liệt kê P9/S10 nhưng điều đó không đủ để xác nhận các đoạn OSM cụ thể đang hoạt động. Không xóa tag và không kết luận AIP mâu thuẫn nếu chưa đối chiếu đoạn/hình học và thời điểm.

## 🛫 3. Runway

| OSM ref | OSM ID | Bằng chứng chính thức | Nhận định |
| --- | --- | --- | --- |
| 11L/29R | Way 37377798 | AD 2.12: hướng 11L và 29R | ✅ Tương ứng cặp designation |
| 11R/29L | Way 10047217 | AD 2.12: hướng 11R và 29L | ✅ Tương ứng cặp designation |

AIP trình bày theo đầu hướng runway; OSM ref gộp hai hướng của một đường băng. Kết quả 2/2 là đối chiếu cặp mã, không phải kiểm tra geometry, kích thước hoặc ngưỡng runway.

## 🅿️ 4. Apron, holding và parking

### Apron — đối chiếu tên

| Tags/đối tượng OSM | Nguồn AD 2.8, mục 1 | Nhận định |
| --- | --- | --- |
| Way 37377810, ref 1, name APN 1 | Apron 1 | ✅ Tương ứng tên khu vực |
| Way 943713059, ref 2, name APN 2 | Apron 2 | ✅ Tương ứng tên khu vực |
| Way 1468291511, name APN HANGAR, thiếu ref | Hangar Apron | ✅ Tương ứng tên; không tự điền ref |
| Không có đối tượng `aeroway=apron` mang tên Military Apron trong ba đối tượng | Military Apron | 🔎 Có trong AIP; chưa có apron cùng tên trong kết quả truy vấn |

Military Apron có thể liên quan đến dữ liệu ngoài sáu lớp/tag hoặc biểu diễn khác; không kết luận khu vực không tồn tại trong toàn OSM. Chưa so polygon/phạm vi từng apron.

### Holding position — chưa ghép từng điểm

- 43 Node, không có `ref` hoặc `name` trên cả 43 Node.
- Ví dụ: Node 10690742363, 11147976913, 11147976914.
- AD 2.8 remarks và legend GMC có thông tin holding position, nhưng chưa có bảng tương ứng từng điểm OSM với từng ký hiệu chart.
- ❓ Chưa đủ bằng chứng để xác nhận 43 điểm đúng/đủ hoặc phân loại runway/intermediate holding cho từng điểm.

### Parking position — kiểm tra thuộc tính và mẫu mã

- 130 đối tượng; 61 có `ref`, 69 thiếu `ref`; 55 giá trị ref khác nhau. Chỉ 1 đối tượng có `name`.
- Ví dụ tương ứng với stand trong AD 2.8, mục 1: Node 5873235164 (49), Node 5873235169 (48), Node 5873235728 (18).
- ✅ Ba ví dụ trên tương ứng mã stand; chưa xác minh tọa độ hoặc quan hệ Node/Way.
- ❓ Chưa lập bảng toàn bộ stand hoặc đánh giá độ đầy đủ. Không lấy số đối tượng 130 so trực tiếp với số stand AIP. Chart parking hỗ trợ mới được xác minh liên kết ở bước 7, chưa kiểm tra nội dung/ngày để dùng cho đối chiếu chi tiết.

## 🗺️ 5. Phạm vi tổng quan — chưa đủ bằng chứng hình học

- Relation 20136775: `icao=VVNB`, `ref=HAN`, tên sân bay Nội Bài; đây là đối tượng aerodrome trong snapshot.
- Có các lớp runway, taxiway và ba apron tương ứng tên dân dụng trong AIP; đây là tương ứng semantic tổng quan.
- Việc giữ các Way giao biên và thiếu tag không cho phép suy ra mọi công trình nằm gọn trong area hoặc được thu thập đầy đủ.
- ❓ Chưa chồng lớp/kiểm tra trực quan geometry snapshot với chart, chưa đo sai lệch và chưa xác nhận ranh giới vận hành/pháp lý. Không coi phần semantic trên là kiểm định độ bao phủ hình học.

## 🖼️ 6. QC trực quan bổ sung

[Mở ảnh QC ref/disused](../../results/vvnb_spatial/maps/vvnb_raw_ref_qc_20261213_v1.png) · [Mở audit 57 Way thiếu ref](../../results/vvnb_spatial/reports/vvnb_raw_ref_qc_20261213_v1.json) · [Xem script tạo ảnh](../../src/collection/vvnb_spatial/plot_raw_qc.py)

Ảnh QC chỉ dùng để định vị các đối tượng có/thiếu `ref`, các Way `disused=yes` và những khu vực cần kiểm tra tiếp; không gán mã mới, không thay thế đối chiếu AIP và không phải phép chồng lớp đã georeference. Kết quả đọc ảnh, tra marker M01–M57 và cách tái lập được gom vào notebook [01_vvnb_raw_collection_review.ipynb](../../notebooks/vvnb_spatial/01_raw_collection_review.ipynb).

Kết luận trực quan hiện tại vẫn giữ nguyên: có geometry ứng viên gần các khu vực V5/V6/V7 nhưng chưa đủ bằng chứng để gán designation; 57 Way thiếu `ref` chưa được suy ra chức năng; trạng thái `disused` chưa được xác nhận theo AIP/GMC.

### 📌 Quyết định về thu thập bổ sung

Chưa có bằng chứng từ kiểm tra này rằng query đã bỏ sót geometry V5/V6/V7. **Chưa cần tải lại toàn bộ hoặc tự bổ sung ref.** Nếu muốn xác định chính xác tên các Way ứng viên, cần đối chiếu hình học/tài liệu chi tiết hơn trong phạm vi được duyệt. Nếu phát hiện đối tượng nằm ngoài area hoặc dùng tag khác, khi đó mới đề xuất query bổ sung và snapshot phiên bản mới.

## ⚠️ 7. Kết luận và giới hạn

Đã xác nhận tương ứng mã của 30 taxiway, hai cặp runway, ba tên apron và ba ví dụ stand. V5/V6/V7 là khoảng trống ref trong snapshot; W11/W12/W14 được AIP hỗ trợ dưới nhóm taxilane. Các ghi nhận này phục vụ hiểu chất lượng bộ raw, không phải sửa bản đồ hoặc xác nhận vận hành.

Đã bổ sung kiểm tra trực quan tổng quan và nhóm Way ứng viên gần V5/V6/V7. Phần chưa hoàn tất: xác nhận chính xác geometry/designation các ứng viên, phạm vi biên, holding từng điểm, toàn bộ parking và trạng thái các đoạn disused. Bước 8 được giữ **MỘT PHẦN**, không kết luận dữ liệu bao phủ đầy đủ sân bay. Nhiệm vụ/approval tiếp theo theo [kế hoạch tiến độ](PROJECT_STATUS.md).
