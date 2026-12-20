# 🧭 Kế hoạch và tiến độ thu thập không gian Nội Bài

Created: 2026-12-13  
Last Updated: 2026-12-18

> ✅ **EDA bổ sung — đã hoàn thành mục 1–5 trong notebook riêng.**
>
> Snapshot OSM, QC và tài liệu raw đã hoàn thành kiểm tra nội bộ. Đối chiếu hình học/điểm ở bước 08 và nghiệm thu của nhóm vẫn còn giới hạn.
>
> 🚚 **Phạm vi bản chuyển sang repo tích hợp:** raw OSM, EDA, preprocessing và Physical Graph V1 đã được đưa vào repo. Dữ liệu mặt đất được tách riêng trong `docs/vvnb_ground/`; Map Matching và mô hình vẫn chưa triển khai.

## 📍 1. Đang ở đâu?

- **Rà soát F0017:** hai Way có bốn node chung, hình gần trùng và nhãn `S3` có trong GMC/AIP. Báo cáo bằng chứng đã chuyển vào thư mục này; vẫn chờ quyết định gộp/xóa.
- **Rà soát F0018:** taxiway `way/1468291509` chạm/cắt parking `way/621721162` trên đoạn cuối taxiway, còn khoảng 16,913 m tới node cuối; hai Way không có chung OSM node tại điểm giao. Báo cáo bằng chứng thuộc project nguồn; chưa dùng để sửa hình học trong gói này.
- **Rà soát cờ khoảng cách:** đã kiểm tra 16 cờ `EE`/`EL` trong 9 cụm làm việc và [vẽ phóng to 8 vị trí](../../results/vvnb_spatial/maps/vvnb_proximity_review_20261218_v1.png) thuộc 5 cụm taxiway còn mở. Cụm 3 có ba vị trí, cụm 8 có hai vị trí; cụm 2 thuộc parking–parking. [Báo cáo 9 cụm](PROXIMITY_REVIEW_GROUPS.md) ghi đối chiếu GMC/AIP và kết luận từng vị trí; chưa xác nhận kết nối mới.
- **Physical Graph V1:** đã chuyển vào `data/processed/vvnb/physical_graph/v1/`, gồm 193 node và 262 edge. Ba Way `disused=yes` nằm ngoài graph; hai Way chồng hình vẫn giữ riêng. Có 61 edge `review_only` từ 23 Way có cờ.
- **Kiểm tra graph:** xác minh độc lập đã PASS về ID, tọa độ nguồn, đầu–cuối edge, cờ, GeoJSON, GraphML và checksum. Graph còn chờ đối chiếu ngữ nghĩa/khai thác trước khi dùng chính thức.
- **Vừa xong:** chuẩn hóa 313 đối tượng OSM thành GeoJSON, tạo báo cáo QC và CSV gồm 18 cờ vị trí cần xem lại. Kết quả, cách đọc và lệnh kiểm tra nằm trong [SPATIAL_PREPROCESSING_REPORT.md](SPATIAL_PREPROCESSING_REPORT.md). Kiểm tra độc lập: PASS, số lượng/ID/tag/tọa độ nguồn và checksum khớp.
- **Tiếp theo:** nhóm xem báo cáo và ảnh 8 vị trí; nếu muốn chốt kết nối cho graph V2, cần bằng chứng vị trí chính xác hơn GMC/AIP hiện có hoặc xác nhận từ đơn vị quản lý. F0017 và F0018 vẫn chờ xác minh/quyết định. Chưa tạo graph V2.
- **Vừa xong:** bỏ toàn bộ 7 hộp ghi chú màu khỏi [02_vvnb_spatial_eda.ipynb](../../notebooks/vvnb_spatial/02_spatial_eda.ipynb); giải thích và giới hạn nằm trong Markdown thường. Notebook giữ cell ngắn; tính toán/giao diện nằm trong [eda.py](../../src/preprocessing/vvnb_spatial/eda.py).
- **Kiểm tra phần trình bày:** 11 cell code chạy thành công; KPI, bảng và 5 figure giữ nguyên nội dung; raw, manifest và ba ảnh EDA xuất riêng giữ nguyên checksum.
- **Kiểm chứng EDA:** notebook có 22 cell (11 code), chạy không lỗi; 5 figure, gồm 3 ảnh mới lưu tại `results/vvnb_spatial/maps/`. Các phép tính mục 1–3 giữ nguyên. Bộ kiểm tra tình huống nhân tạo nằm tại [test_spatial_eda.py](../../tests/vvnb_spatial/test_spatial_eda.py).
- **Giới hạn:** ngày/mã GMC xác minh qua danh mục, chưa thấy in trên graphics; giấy phép tái phân phối riêng chưa xác minh. Chi tiết nằm trong references.
- **Đã kiểm tra nội bộ:** bộ raw và tài liệu bàn giao đã được kiểm tra; raw checksum/kích thước khớp manifest, audit QC tham chiếu đúng snapshot. Notebook 01 vẫn là kiểm tra raw; notebook 02 là EDA mở rộng.

## 🎯 2. Mục tiêu và phạm vi

Thu thập bộ dữ liệu không gian raw sân bay Nội Bài (VVNB) có thông tin nguồn, kiểm tra cơ bản và tài liệu bàn giao để nhóm xử lý sau.

Sáu lớp: taxiway, runway, apron, holding position, parking position và aerodrome. Giữ Node/Way/Relation được truy vấn, tags và geometry nguồn. GMC/AIP chỉ lưu metadata và thông tin tham chiếu.

Phạm vi ban đầu là thu thập raw. Sau EDA, nhóm đã duyệt thêm bước chuẩn hóa dữ liệu không gian và Physical Graph V1. Aircraft, thời tiết, Map Matching, feature, label và model chưa nằm trong phần đã triển khai của project này.

## 🧭 3. Flow tổng thể

✅ Xong · 🟡 Một phần · ⏳ Chưa làm

```text
01 Chốt phạm vi                         [XONG]
 ↓
02 Khảo sát nguồn và cách truy vấn      [XONG METADATA; CÓ GIỚI HẠN]
 ↓
03 Nhận diện Technical ROI             [XONG: area VVNB; có giới hạn phạm vi]
 ↓
04 Probe query read-only               [XONG]
 ↓
05 Lưu raw JSON và manifest            [XONG]
 ↓
06 Kiểm tra tính toàn vẹn              [XONG: kiểm tra cơ bản]
 ↓
07 Ghi metadata GMC/AIP                [XONG METADATA; CÓ GIỚI HẠN]
 ↓
08 Đối chiếu designation và phạm vi     [MỘT PHẦN: MÃ/TÊN XONG; CÒN HÌNH HỌC/ĐIỂM]
 ↓
09 Hoàn thiện QC và báo cáo            [XONG]
 ↓
10 Kiểm tra gói bàn giao               [MỘT PHẦN: đã tạo và kiểm tra nội bộ]
 ↓
11 Chuẩn hóa không gian và QC           [XONG: dữ liệu, báo cáo và kiểm tra lại]
 ↓
12 Physical Graph V1                    [XONG BẢN THỬ; CHỜ XÁC MINH ĐỂ DÙNG CHÍNH THỨC]
```

Bước 7 hoàn tất phần nguồn chính thức còn thiếu của bước 2. Không cần thu thập lại snapshot chỉ để đi theo thứ tự này; cập nhật snapshot chỉ khi có lý do và được duyệt.

## 📋 4. Nhiệm vụ, đầu ra và tiêu chí hoàn thành

### ✅ 01 — Chốt phạm vi

- Việc cần làm: xác định sáu lớp, mục tiêu chỉ thu thập raw, loại đối tượng giữ lại và giới hạn nhiệm vụ.
- Đầu ra/bằng chứng: quyết định Human trong hội thoại, phạm vi tại mục 1 của file này và [báo cáo kết quả](RAW_COLLECTION_REPORT.md).
- Tiêu chí: thống nhất các lớp cần thu thập, định dạng và các bước ngoài phạm vi.
- Sau bước này: khảo sát nguồn và phương thức truy vấn.

### ✅ 02 — Khảo sát nguồn và cách truy vấn · Có giới hạn

- Việc cần làm: xác định OSM/Overpass, license, cách truy vấn và nguồn GMC/AIP.
- Đầu ra hiện có: endpoint, query và license OSM trong [manifest](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.manifest.json).
- Nguồn GMC/AIP: đã ghi tại references sau bước 7; trường chưa xác minh được đánh dấu cụ thể.
- Tiêu chí: nguồn có URL, thời điểm/phiên bản khi có, cách truy cập và điều kiện sử dụng hoặc trạng thái chưa xác minh.
- Sau phần OSM: nhận diện ROI; đóng phần GMC/AIP sau bước 7.

### ✅ 03 — Nhận diện Technical ROI · Có giới hạn

- Việc cần làm: chọn OSM aerodrome area theo `icao=VVNB`, ghi cách chọn và định danh.
- Đầu ra/bằng chứng: mục `roi` và `query` trong manifest; probe nhận diện area `3620136775`.
- Tiêu chí: query trỏ tới area Nội Bài và cách chọn được ghi lại để tái lập.
- Giới hạn: chưa kiểm chứng mọi tọa độ nằm trong polygon; area không phải ranh giới pháp lý. Way giao biên được giữ nguyên.
- Sau bước này: probe query.

### ✅ 04 — Probe query read-only

- Việc cần làm: gọi query thử, kiểm tra area, lớp, số lượng, khóa đối tượng và tọa độ trong bộ nhớ.
- Đầu ra/bằng chứng: kết quả probe trong hội thoại; phương pháp được ghi ở báo cáo kết quả. Không lưu response probe thành snapshot.
- Tiêu chí: có area VVNB, đủ sáu lớp và xác định được giới hạn của kiểm tra trước khi lưu chính thức.
- Sau bước này: xin duyệt và lưu snapshot chính thức.

### ✅ 05 — Lưu raw JSON và manifest

- Việc cần làm: lưu nguyên byte phản hồi thành raw JSON; tạo manifest chứa query, nguồn, ROI, thời gian, license, thống kê và SHA256.
- Đầu ra: [raw JSON](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json) và [manifest](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.manifest.json).
- Tiêu chí: response JSON đầy đủ, có hai file và không ghi đè snapshot cũ.
- Sau bước này: đọc lại để kiểm tra tính toàn vẹn.

### ✅ 06 — Kiểm tra tính toàn vẹn · Kiểm tra cơ bản

- Việc cần làm: đọc lại file, so byte/checksum/kích thước, parse JSON và so thống kê.
- Đầu ra/bằng chứng: mục `verification`, `statistics` trong manifest và mục “Kết quả kiểm tra” của [báo cáo](RAW_COLLECTION_REPORT.md).
- Tiêu chí: file trên đĩa khớp response đã nhận và manifest.
- Giới hạn: chưa phải kiểm định topology, đầy đủ hạ tầng hoặc độ chính xác vận hành.
- Sau bước này: ghi metadata GMC/AIP.

### ✅ 07 — Ghi metadata GMC/AIP · Hoàn tất với giới hạn

- Việc cần làm: xác minh nguồn chính thức cho GMC và các mục AIP VVNB liên quan tới taxiway/runway/apron.
- Đầu ra hiện có: [SOURCE_REFERENCES.md](SOURCE_REFERENCES.md).
- Đã đọc gói hiện hành qua index/frame/menu, xác minh AD 2 VVNB và GEN 3.2, mở/render GMC. Ngày/mã chart dựa trên danh mục; ngày/mã trên graphics và license riêng chưa xác minh. Từng REF ghi bằng chứng cụ thể.
- Nội dung: tên tài liệu, cơ quan phát hành, URL, phiên bản/ngày hiệu lực, ngày truy cập, mục/trang liên quan, điều kiện sử dụng hoặc trạng thái chưa xác minh.
- Tiêu chí: mỗi tài liệu có định danh và bằng chứng nguồn; ghi rõ phần không truy cập được hoặc chưa xác minh. Chỉ lưu metadata/tham chiếu theo phạm vi đã chốt.
- Sau bước này: đối chiếu với snapshot OSM và cập nhật trạng thái bước 2.

### 🟡 08 — Đối chiếu designation và phạm vi

- Việc cần làm: so `ref`/tên và phạm vi thể hiện trong nguồn chính thức với OSM; ghi chỗ tương ứng, thiếu và chưa rõ.
- Đầu ra: [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md); báo cáo raw dẫn tới kết quả này.
- Đã làm: bảng 30 mã taxiway tương ứng kèm ID đại diện, khoảng trống ref V5/V6/V7, taxilane W11/W12/W14, hai runway, ba tên apron và mẫu parking. Holding và phạm vi hình học được đánh dấu chưa đủ bằng chứng.
- QC bổ sung: đã vẽ raw theo ref/disused và xem song song GMC; có geometry ứng viên gần V5/V6/V7, chưa gán mã. [Audit JSON](../../results/vvnb_spatial/reports/vvnb_raw_ref_qc_20261213_v1.json) giữ đủ 57 ID. Chưa có căn cứ yêu cầu tải lại toàn bộ.
- EDA bổ sung đã kiểm tra 312 đối tượng so với chính ranh giới OSM và khảo sát quan hệ hình học trong snapshot. Kết quả nằm ở notebook 02; đây không phải kiểm chứng ranh giới/hình học bằng GMC/AIP nên bước 08 vẫn **MỘT PHẦN**.
- Tiêu chí: nhận định truy nguyên được tới đối tượng OSM và mục/trang tài liệu; phân biệt không có tag với không có công trình; không sửa raw để khớp nguồn.
- Sau bước này: tổng hợp QC và giới hạn.

### ✅ 09 — Hoàn thiện QC và báo cáo

- Đã có: [RAW_COLLECTION_REPORT.md](RAW_COLLECTION_REPORT.md), [OSM_AIP_CROSSCHECK.md](OSM_AIP_CROSSCHECK.md), [SOURCE_REFERENCES.md](SOURCE_REFERENCES.md), ảnh/audit QC và notebook [01_vvnb_raw_collection_review.ipynb](../../notebooks/vvnb_spatial/01_raw_collection_review.ipynb).
- Đã cập nhật: báo cáo giữ kết luận và bằng chứng; hướng dẫn kiểm tra chi tiết, tra marker và cách xem QC nằm trong notebook để tránh lặp.
- Kết quả: số liệu, đường dẫn, checksum và giới hạn đã được đối chiếu với manifest; bước 08 vẫn được ghi là **MỘT PHẦN** vì chưa xác nhận đầy đủ hình học/điểm chi tiết.
- Tiêu chí: số liệu khớp manifest, đường dẫn đúng, kết luận chỉ dựa trên kiểm tra đã làm; vấn đề chưa giải quyết được ghi rõ.
- Sau bước này: kiểm tra bộ file bàn giao.

### 🟡 10 — Kiểm tra gói bàn giao

- Việc cần làm: kiểm tra danh sách file, checksum, link, metadata nguồn và hướng dẫn đọc.
- Đã làm: chuyển [RAW_COLLECTION_HANDOFF.md](RAW_COLLECTION_HANDOFF.md), kiểm tra các tệp chính, link nội bộ và checksum raw khớp manifest.
- Đầu ra: danh sách bàn giao, giới hạn sử dụng, cách chạy notebook và checklist nghiệm thu trong tài liệu bàn giao.
- Còn chờ: nhóm đọc/nghiệm thu; việc upload GitHub hoặc gửi dữ liệu ra ngoài cần Human duyệt riêng.
- Hoàn thành nhiệm vụ: khi nhóm xác nhận gói raw và tài liệu đủ theo phạm vi được duyệt; không tự mở rộng sang xử lý dữ liệu.
- Upload GitHub hoặc gửi dữ liệu ra ngoài cần phạm vi được Human duyệt riêng.

### ✅ 11 — Chuẩn hóa không gian và kiểm tra chất lượng

- Việc đã làm: giữ 313 đối tượng và thông tin nguồn, chuyển hình điểm/đường/vùng sang GeoJSON; đánh dấu dữ liệu thiếu và 18 vị trí kết nối cần xem lại. Raw không thay đổi.
- Đầu ra: [GeoJSON](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.geojson), [QC JSON](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_qc.json), [CSV cờ](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv), [manifest đầu ra](../../data/processed/vvnb/spatial/vvnb_spatial_normalized_20261213_v1.manifest.json) và [báo cáo dễ đọc](SPATIAL_PREPROCESSING_REPORT.md).
- Kiểm tra lại: script độc lập xác nhận đủ ID, tag, tọa độ và các cờ tham chiếu đúng đối tượng; checksum đầu ra và raw khớp manifest. Kết quả PASS.
- Giới hạn: các cờ là vị trí cần xem lại, không tự xác nhận lỗi, không sửa hình học hoặc tạo kết nối.
- Sau bước này: kiểm định Physical Graph V1 và chuẩn bị Map Matching khi đủ dữ liệu máy bay.

### 🟡 12 — Physical Graph V1

- Đã dựng bản thử theo quy tắc đã duyệt: taxiway không mang `disused=yes`; node theo OSM node ID; không tự nối điểm gần hoặc giao hình; giữ cả hai Way chồng và gắn cờ.
- Đầu ra hiện nằm ở project nguồn; chưa có trong repo tích hợp. Không dùng các artifact này làm đầu vào của nhánh EDA/preprocessing hiện tại.
- Kiểm tra kỹ thuật: PASS — nguồn và đầu ra khớp checksum; 131 Way được biểu diễn, 3 Way `disused` loại đúng; edge ghép lại đúng tọa độ Way; cờ đúng; các định dạng có cùng node/edge.
- Còn mở: xác minh 18 cờ và phạm vi vận hành. Chưa dùng graph cho Map Matching hoặc phân tích ùn tắc chính thức.

## ➡️ 5. Hành động kế tiếp

1. Đọc [bảng 9 cụm](PROXIMITY_REVIEW_GROUPS.md) và [báo cáo Physical Graph V1](PHYSICAL_GRAPH_V1_REPORT.md); xem ảnh và tra 18 cờ nguồn bằng OSM ID. Không mặc định khoảng cách 5 m là ngưỡng tự nối.
2. Gom các cờ `EE_CANDIDATE` và `EL_CANDIDATE` theo khu vực, sau đó đối chiếu nguồn chính thức và ghi quyết định. Chỉ dùng graph cho các bước nghiên cứu tiếp theo sau khi nhóm chốt giới hạn sử dụng.
3. Giữ rõ giới hạn bước 08 và nghiệm thu bộ raw theo `RAW_COLLECTION_REPORT.md`. Hình học hợp lệ chưa chứng minh độ đầy đủ hạ tầng hoặc ranh giới vận hành.

Chi tiết nguồn được cập nhật tại `SOURCE_REFERENCES.md`; kết quả thu thập được cập nhật tại các report trong thư mục này. File này chỉ quản lý nhiệm vụ và trạng thái.

## 🔄 6. Cách cập nhật file này

Sau mỗi đợt công việc được duyệt:

1. Cập nhật trạng thái bước tương ứng: CHƯA LÀM, ĐANG LÀM, MỘT PHẦN, XONG hoặc BỊ CHẶN.
2. Gắn đường dẫn đầu ra/bằng chứng; ghi rõ kiểm tra nào đã thực hiện và giới hạn.
3. Cập nhật mục “Đang ở đâu?” và flow để chỉ rõ bước tiếp theo.
4. Ghi quyết định chưa chốt và nội dung cần Human duyệt trước khi tiếp tục.
5. Cập nhật ngày sửa; giữ kết quả chi tiết trong báo cáo, query/checksum trong manifest.

File này theo dõi tiến độ; danh sách việc dự kiến không tự cấp quyền thực hiện các bước chưa được duyệt.
