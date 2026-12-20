# ✈️ Pilot dữ liệu mặt đất Nội Bài — Tháng 8/2026

Ngày chuẩn bị: **14/12/2026**.

> 🟡 Đã chuẩn bị môi trường và kiểm tra offline; đang chờ người dùng đăng nhập để xác nhận quyền truy cập và độ phủ thực tế. Chưa tải dữ liệu OpenSky hoặc toàn tháng.

## ✅ Trạng thái chuẩn bị

- Môi trường riêng dùng Python 3.12; thư viện được khai báo trong [vvnb_ground.txt](../../requirements/vvnb_ground.txt).
- Đã kiểm tra chín cửa sổ giờ VN/UTC, điều kiện partition và schema CSV 15 cột kế thừa script gốc.
- Kiểm tra bằng dữ liệu giả: giữ timestamp phần lẻ, tốc độ cao/thiếu, thống kê gap và tương thích adapter SQLAlchemy.
- Đã mô phỏng cả ba tình huống: có dữ liệu, query rỗng và query lỗi. Kết quả kiểm tra chỉ tạo trong thư mục tạm; không phải bằng chứng độ phủ OpenSky.
- Checksum raw OSM vẫn khớp manifest. Script gốc chưa bị chỉnh sửa.

**Bước hiện tại:** người dùng chạy `--auth-only` bên dưới. Nếu PASS, chạy `--run`; sau đó đọc manifest để thảo luận trước khi tải cả tháng.

## 🎯 Phạm vi được duyệt

Bổ sung dữ liệu vị trí mặt đất **VVNB**, từ 01/08/2026 00:00 đến trước 01/09/2026 00:00, giờ Việt Nam. Toàn tháng gồm 744 khoảng giờ; chỉ thử 9 khoảng giờ trước.

| Ngày địa phương | Ba cửa sổ thử (UTC+7) |
| --- | --- |
| 05/08/2026 | 07:00–08:00 · 13:00–14:00 · 19:00–20:00 |
| 15/08/2026 | 07:00–08:00 · 13:00–14:00 · 19:00–20:00 |
| 25/08/2026 | 07:00–08:00 · 13:00–14:00 · 19:00–20:00 |

Nguồn: [OpenSky Historical/Trino](https://openskynetwork.github.io/opensky-api/trino.html), bảng `position_data4`, `surface=TRUE`. Mỗi truy vấn có partition `hour` và giới hạn thời gian một giờ; chạy tuần tự. Vùng truy vấn kế thừa script: latitude 21.19–21.25, longitude 105.76–105.85; chưa phải kiểm tra nằm trong polygon sân bay.

Script mới [pilot_august.py](../../src/collection/vvnb_ground/pilot_august.py) dùng lại hàm query, chuẩn bị DataFrame và ghi CSV từ [download_position_full_v2.py](../../src/collection/vvnb_ground/download_position_full_v2.py).

## ▶️ Người dùng chạy theo thứ tự

Môi trường riêng: Python 3.12. Thư viện được khai báo trong [vvnb_ground.txt](../../requirements/vvnb_ground.txt).

```bash
cd /Users/vientu/NCKH/Airport-Taxiway-Congestion-STGNN
python -m src.collection.vvnb_ground.pilot_august
```

Lệnh trên chỉ in kế hoạch, không đăng nhập hoặc gọi OpenSky. Tiếp theo kiểm tra quyền và schema:

```bash
python -m src.collection.vvnb_ground.pilot_august --auth-only
```

Nhập username/password trên Terminal. Nếu trình duyệt được mở để xác thực, dùng cùng tài khoản. Không nhập thông tin đăng nhập vào source code hoặc gửi trong chat. Tài khoản OpenSky thông thường chưa mặc định có quyền Historical/Trino.

Sau khi bước trên báo `PASS`, chạy pilot:

```bash
python -m src.collection.vvnb_ground.pilot_august --run
```

Mỗi lần chạy tạo một thư mục riêng trong `data/raw/vvnb/ground/pilot_aug2026/<session>/`, gồm tối đa 9 CSV từng giờ và `pilot_manifest.json`. Manifest ghi query, checksum, phiên bản thư viện, thời gian tải, thống kê và trạng thái từng giờ. Đây là CSV xuất các trường được chọn và thêm cột dẫn xuất, không phải raw message nguyên bản. Không sửa bộ raw OSM.

## 🔎 Cách quyết định bước tiếp theo

- **Lỗi kết nối/quyền/schema:** dừng pilot, khắc phục đúng lỗi trước; không coi là giờ không có máy bay.
- **Query thành công nhưng rỗng:** ghi `NO_OBSERVATIONS`; chưa kết luận sân bay không có hoạt động. Nếu cả 9 giờ rỗng, chưa chuyển sang tải cả tháng.
- **Có dữ liệu:** xem số bản ghi, ID phân biệt, thiếu tốc độ/hướng, bản ghi trùng và phân phối gap theo ID trong từng giờ. Không loại dữ liệu ở bước này.
- **Chỉ vài giờ có dữ liệu hoặc gap lớn:** đánh giá thêm có mục tiêu trước khi quyết định tải toàn tháng. Không lấy một giờ có dữ liệu làm bằng chứng đủ độ phủ.
- **Tài nguyên:** pilot ước tính dung lượng CSV và thời gian theo mẫu. Bộ tải tháng sẽ giữ cả CSV giờ và CSV gộp nên cần dự trù hai bản dữ liệu, cộng metadata; ước tính RAM DataFrame chưa bao gồm buffer của driver.

Sau pilot, đọc manifest và thống nhất khả năng sử dụng/dung lượng trước khi chạy 744 giờ. Chưa tự tải tháng hoặc push dữ liệu lên GitHub.

## ⚠️ Giới hạn cần nhớ

OpenSky ghi nhận thay đổi pipeline từ **13/08/2026 12:10 UTC** và **14/08/2026 08:10 UTC**; mẫu ngày 05 và 15 nằm ở hai phía của các mốc này. Cần ghi nhận khi so sánh dữ liệu, không tự sửa tốc độ hoặc kết quả để làm chúng đồng nhất.

`mintime` là thời gian nhận sớm nhất trong nhóm thông điệp, không phải lịch ghi đều hay thời gian phát chính xác. Số ID không tự xác nhận tất cả đối tượng là máy bay. SQL lọc latitude/longitude làm các hàng thiếu tọa độ không xuất hiện trong kết quả; tỷ lệ thiếu tọa độ bằng 0 không chứng minh nguồn đầy đủ.

Bản đồ OSM được thu ngày 13/12/2026, còn dữ liệu chuyển động là tháng 8/2026. Khi nhóm làm Map Matching sau này cần xem xét khác biệt thời điểm hạ tầng, không mặc định bản đồ tháng 12 phản ánh đúng tháng 8.
