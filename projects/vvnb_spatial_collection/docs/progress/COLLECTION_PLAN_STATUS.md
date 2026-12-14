# 🧭 Kế hoạch và tiến độ thu thập không gian Nội Bài

Created: 2026-12-13  
Last Updated: 2026-12-13

> 🟡 **Bước 10 — đã tạo gói bàn giao nội bộ; chưa gửi dữ liệu ra ngoài.**
>
> ✅ Snapshot OSM, QC và báo cáo đã hoàn tất. ⏳ Gói bàn giao chính thức chưa kiểm tra cuối.

## 📍 1. Đang ở đâu?

- **Vừa xong:** bổ sung [ảnh QC](../../outputs/maps/vvnb_raw_ref_qc_20261213_v1.png), audit 57 Way thiếu ref, notebook [01_vvnb_raw_collection_review.ipynb](../../notebooks/01_vvnb_raw_collection_review.ipynb), báo cáo rút gọn và [gói bàn giao](../reports/RAW_COLLECTION_HANDOFF.md).
- **Giới hạn:** ngày/mã GMC xác minh qua danh mục, chưa thấy in trên graphics; giấy phép tái phân phối riêng chưa xác minh. Chi tiết nằm trong references.
- **Đã kiểm tra nội bộ:** 46 liên kết nội bộ hợp lệ, raw checksum/kích thước khớp manifest, notebook 15 cell không lỗi cú pháp và audit QC tham chiếu đúng snapshot.
- **Tiếp theo:** nhóm đọc gói bàn giao và Human duyệt việc gửi/upload ra ngoài nếu cần.

## 🎯 2. Mục tiêu và phạm vi

Thu thập bộ dữ liệu không gian raw sân bay Nội Bài (VVNB) có thông tin nguồn, kiểm tra cơ bản và tài liệu bàn giao để nhóm xử lý sau.

Sáu lớp: taxiway, runway, apron, holding position, parking position và aerodrome. Giữ Node/Way/Relation được truy vấn, tags và geometry nguồn. GMC/AIP chỉ lưu metadata và thông tin tham chiếu.

Ngoài phạm vi: aircraft, thời tiết, preprocessing, normalized dataset, graph, Map Matching, feature, label và model.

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
```

Bước 7 hoàn tất phần nguồn chính thức còn thiếu của bước 2. Không cần thu thập lại snapshot chỉ để đi theo thứ tự này; cập nhật snapshot chỉ khi có lý do và được duyệt.

## 📋 4. Nhiệm vụ, đầu ra và tiêu chí hoàn thành

### ✅ 01 — Chốt phạm vi

- Việc cần làm: xác định sáu lớp, mục tiêu chỉ thu thập raw, loại đối tượng giữ lại và giới hạn nhiệm vụ.
- Đầu ra/bằng chứng: quyết định Human trong hội thoại, phạm vi tại mục 1 của file này và [báo cáo kết quả](../reports/RAW_COLLECTION_REPORT.md).
- Tiêu chí: thống nhất các lớp cần thu thập, định dạng và các bước ngoài phạm vi.
- Sau bước này: khảo sát nguồn và phương thức truy vấn.

### ✅ 02 — Khảo sát nguồn và cách truy vấn · Có giới hạn

- Việc cần làm: xác định OSM/Overpass, license, cách truy vấn và nguồn GMC/AIP.
- Đầu ra hiện có: endpoint, query và license OSM trong [manifest](../../data/raw/osm/vvnb_osm_raw_20261213_v1.manifest.json).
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
- Đầu ra: [raw JSON](../../data/raw/osm/vvnb_osm_raw_20261213_v1.json) và [manifest](../../data/raw/osm/vvnb_osm_raw_20261213_v1.manifest.json).
- Tiêu chí: response JSON đầy đủ, có hai file và không ghi đè snapshot cũ.
- Sau bước này: đọc lại để kiểm tra tính toàn vẹn.

### ✅ 06 — Kiểm tra tính toàn vẹn · Kiểm tra cơ bản

- Việc cần làm: đọc lại file, so byte/checksum/kích thước, parse JSON và so thống kê.
- Đầu ra/bằng chứng: mục `verification`, `statistics` trong manifest và mục “Kết quả kiểm tra” của [báo cáo](../reports/RAW_COLLECTION_REPORT.md).
- Tiêu chí: file trên đĩa khớp response đã nhận và manifest.
- Giới hạn: chưa phải kiểm định topology, đầy đủ hạ tầng hoặc độ chính xác vận hành.
- Sau bước này: ghi metadata GMC/AIP.

### ✅ 07 — Ghi metadata GMC/AIP · Hoàn tất với giới hạn

- Việc cần làm: xác minh nguồn chính thức cho GMC và các mục AIP VVNB liên quan tới taxiway/runway/apron.
- Đầu ra hiện có: [GMC_AIP_REFERENCES.md](../references/GMC_AIP_REFERENCES.md).
- Đã đọc gói hiện hành qua index/frame/menu, xác minh AD 2 VVNB và GEN 3.2, mở/render GMC. Ngày/mã chart dựa trên danh mục; ngày/mã trên graphics và license riêng chưa xác minh. Từng REF ghi bằng chứng cụ thể.
- Nội dung: tên tài liệu, cơ quan phát hành, URL, phiên bản/ngày hiệu lực, ngày truy cập, mục/trang liên quan, điều kiện sử dụng hoặc trạng thái chưa xác minh.
- Tiêu chí: mỗi tài liệu có định danh và bằng chứng nguồn; ghi rõ phần không truy cập được hoặc chưa xác minh. Chỉ lưu metadata/tham chiếu theo phạm vi đã chốt.
- Sau bước này: đối chiếu với snapshot OSM và cập nhật trạng thái bước 2.

### 🟡 08 — Đối chiếu designation và phạm vi

- Việc cần làm: so `ref`/tên và phạm vi thể hiện trong nguồn chính thức với OSM; ghi chỗ tương ứng, thiếu và chưa rõ.
- Đầu ra: [OSM_AIP_CROSSCHECK.md](../reports/OSM_AIP_CROSSCHECK.md); báo cáo raw dẫn tới kết quả này.
- Đã làm: bảng 30 mã taxiway tương ứng kèm ID đại diện, khoảng trống ref V5/V6/V7, taxilane W11/W12/W14, hai runway, ba tên apron và mẫu parking. Holding và phạm vi hình học được đánh dấu chưa đủ bằng chứng.
- QC bổ sung: đã vẽ raw theo ref/disused và xem song song GMC; có geometry ứng viên gần V5/V6/V7, chưa gán mã. [Audit JSON](../../outputs/reports/vvnb_raw_ref_qc_20261213_v1.json) giữ đủ 57 ID. Chưa có căn cứ yêu cầu tải lại toàn bộ.
- Tiêu chí: nhận định truy nguyên được tới đối tượng OSM và mục/trang tài liệu; phân biệt không có tag với không có công trình; không sửa raw để khớp nguồn.
- Sau bước này: tổng hợp QC và giới hạn.

### ✅ 09 — Hoàn thiện QC và báo cáo

- Đã có: [RAW_COLLECTION_REPORT.md](../reports/RAW_COLLECTION_REPORT.md), [OSM_AIP_CROSSCHECK.md](../reports/OSM_AIP_CROSSCHECK.md), [GMC_AIP_REFERENCES.md](../references/GMC_AIP_REFERENCES.md), ảnh/audit QC và notebook [01_vvnb_raw_collection_review.ipynb](../../notebooks/01_vvnb_raw_collection_review.ipynb).
- Đã cập nhật: báo cáo giữ kết luận và bằng chứng; hướng dẫn kiểm tra chi tiết, tra marker và cách xem QC nằm trong notebook để tránh lặp.
- Kết quả: số liệu, đường dẫn, checksum và giới hạn đã được đối chiếu với manifest; bước 08 vẫn được ghi là **MỘT PHẦN** vì chưa xác nhận đầy đủ hình học/điểm chi tiết.
- Tiêu chí: số liệu khớp manifest, đường dẫn đúng, kết luận chỉ dựa trên kiểm tra đã làm; vấn đề chưa giải quyết được ghi rõ.
- Sau bước này: kiểm tra bộ file bàn giao.

### 🟡 10 — Kiểm tra gói bàn giao

- Việc cần làm: kiểm tra danh sách file, checksum, link, metadata nguồn và hướng dẫn đọc.
- Đã làm: tạo [RAW_COLLECTION_HANDOFF.md](../reports/RAW_COLLECTION_HANDOFF.md), kiểm tra các tệp chính, link nội bộ và checksum raw khớp manifest.
- Đầu ra: danh sách bàn giao, giới hạn sử dụng, cách chạy notebook và checklist nghiệm thu trong tài liệu bàn giao.
- Còn chờ: nhóm đọc/nghiệm thu; việc upload GitHub hoặc gửi dữ liệu ra ngoài cần Human duyệt riêng.
- Hoàn thành nhiệm vụ: khi nhóm xác nhận gói raw và tài liệu đủ theo phạm vi được duyệt; không tự mở rộng sang xử lý dữ liệu.
- Upload GitHub hoặc gửi dữ liệu ra ngoài cần phạm vi được Human duyệt riêng.

## ➡️ 5. Hành động kế tiếp

1. Giữ rõ các phần chưa xác minh của bước 08; không tự sửa geometry/ref hoặc gán trạng thái vận hành.
2. Đọc [RAW_COLLECTION_HANDOFF.md](../reports/RAW_COLLECTION_HANDOFF.md) và kiểm tra danh sách file bàn giao.
3. Nhóm xác nhận link, checksum, nguồn/query và giới hạn sử dụng trước khi gửi hoặc upload.

Chi tiết nguồn được cập nhật tại references; kết quả thu thập được cập nhật tại report; hướng dẫn đọc và danh sách bàn giao nằm trong [RAW_COLLECTION_HANDOFF.md](../reports/RAW_COLLECTION_HANDOFF.md). File này chỉ quản lý nhiệm vụ và trạng thái.

## 🔄 6. Cách cập nhật file này

Sau mỗi đợt công việc được duyệt:

1. Cập nhật trạng thái bước tương ứng: CHƯA LÀM, ĐANG LÀM, MỘT PHẦN, XONG hoặc BỊ CHẶN.
2. Gắn đường dẫn đầu ra/bằng chứng; ghi rõ kiểm tra nào đã thực hiện và giới hạn.
3. Cập nhật mục “Đang ở đâu?” và flow để chỉ rõ bước tiếp theo.
4. Ghi quyết định chưa chốt và nội dung cần Human duyệt trước khi tiếp tục.
5. Cập nhật ngày sửa; giữ kết quả chi tiết trong báo cáo, query/checksum trong manifest.

File này theo dõi tiến độ; danh sách việc dự kiến không tự cấp quyền thực hiện các bước chưa được duyệt.
