# Rà soát 9 cụm cờ khoảng cách

Cập nhật: 18/12/2026  
Trạng thái: **đã kiểm tra 16 cờ với raw OSM; đã phóng to 8 vị trí thuộc 5 cụm taxiway còn mở; giữ nguyên dữ liệu và Physical Graph V1**.

## Cách đọc kết quả

CSV nguồn có 16 cờ `EE_CANDIDATE` (đầu–đầu) hoặc `EL_CANDIDATE` (đầu–đường), tất cả cách nhau 1,118–4,340 m. Đây là khoảng cách hình học, **không xác nhận hai đường nối nhau trong khai thác**. Kiểm tra dùng [raw snapshot](../../data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json), [CSV cờ](../../results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv) và OSM node ID của từng Way. Tọa độ/khoảng cách đo trong EPSG:32648.

Chín cụm được gom sơ bộ khi hai cờ dùng chung Way hoặc điểm đo cách nhau không quá 25 m. Way chung có thể kéo một cụm qua nhiều vị trí xa nhau: **9 cụm là đơn vị rà soát, không phải 9 điểm duy nhất**. Đặc biệt cụm 3 có ba vị trí, cụm 8 có hai vị trí.

| Cụm | Cờ và khoảng cách | Kiểm tra raw OSM | Kết luận hiện tại |
| ---: | --- | --- | --- |
| **1** | F0001, F0003: cùng một vị trí, 4,340 m | `V8` (`1468291518`) và hai Way `W11` (`1468291522`, `621721270`). F0001 không có node chung; F0003 có một node chung trong cặp Way, nhưng hai điểm được đo vẫn cách 4,340 m. | Cần xác minh hình học `V8`–`W11`; không tự nối. Hai cờ ở cùng vị trí, không đếm thành hai điểm lỗi. |
| **2** | F0002: 3,784 m | `621721173` và `621721176` đều là `parking_position`, đều thiếu `ref` và không có node chung. | Đây là QC của lớp parking; **không phải điểm đứt taxiway** và không tạo edge Physical Graph. |
| **3** | F0004: 3,104 m; F0007: 3,325 m; F0008: 3,519 m; F0010: 1,234 m | Năm Way taxiway: `621721754`, `1471637368`, `1468053105`, `1468053106` (`S5`), `1149145066` (`S4`). F0004 và F0010 cùng vị trí (tâm điểm đo cách 1,4 m). F0007 cách đó khoảng 52 m. F0008 cách F0007 khoảng 293 m. F0004 và F0008 có node chung trong từng cặp Way; F0007/F0010 không. | **Ba vị trí cần xem riêng**, dù cùng cụm theo Way. Chưa có căn cứ snap/nối tại các khoảng cách 1,2–3,5 m. |
| **4** | F0005: 3,905 m | Taxiway `V2` (`1312681930`) gần parking position `621721254`; không có node chung. | Giữ để tham khảo kết nối taxiway–parking; parking không phải edge graph V1. |
| **5** | F0006, F0012, F0013: cùng một vị trí, 4,222 m | Bốn Way taxiway `S6` (`1371038666`), `S7` (`1468291539`), `P6` (`37378234`), `P5` (`621721259`). F0006 có một node chung trong cặp Way; F0012/F0013 không có. | Một vị trí phát sinh ba cờ. Cần xác minh cách các nét vẽ gặp nhau, không tạo ba kết nối suy đoán. |
| **6** | F0009: 3,467 m | Hai Way `P9`: `1468291537` có `disused=yes`, `1468291538` không; không có node chung. | Không nối Way đã ngừng sử dụng vào graph V1. Giữ cờ trong QC nguồn. |
| **7** | F0011: 3,674 m | Taxiway `P5` (`37377806`) và `P4` (`1149145069`) có một node chung trong cặp Way, nhưng điểm gần đang xét chưa được biểu diễn bằng cùng một OSM node ID. | Giữ cờ để xác minh vị trí gần này; node chung ở cặp Way không tự chứng minh kết nối tại chính điểm đo. |
| **8** | F0014: 2,102 m; F0015: 3,672 m | Ba Way taxiway thiếu `ref`: `621721263`, `621721264`, `621721265`; từng cặp không có node chung. Hai tâm điểm đo cách nhau khoảng 51 m. | **Hai vị trí cần xem riêng**; chưa đủ bằng chứng nối hoặc gán mã taxiway. |
| **9** | F0016: 1,118 m | `S10` (`621721271`) có `disused=yes`, gần `P9` (`621721273`); không có node chung. | Không nối Way đã ngừng sử dụng vào graph V1. Giữ cờ trong QC nguồn. |

ID trong bảng là phần số của `way/<ID>`. Với các cặp có node chung, cờ vẫn được ghi vì **hai điểm của phép đo gần nhau không có chung node ID tại chính vị trí cần xem**. Không được suy từ “có node chung ở đâu đó trên cặp Way” thành “đã nối đúng tại điểm cờ”.

## Quyết định và việc còn chờ

- **Cụm 2, 4, 6, 9:** không dùng các cờ này làm lý do tạo kết nối taxiway–taxiway. Cụm 2 là parking–parking; cụm 4 là taxiway–parking; cụm 6 và 9 có Way `disused` nằm ngoài graph V1.
- **Cụm 1, 3, 5, 7, 8:** cần đối chiếu vị trí trên bản đồ chi tiết và nguồn chính thức trước khi quyết định nối, giữ tách hoặc sửa OSM. Trong đó cụm 3 gồm ba vị trí, cụm 8 gồm hai vị trí.
- Sơ đồ GMC/AIP hiện có hỗ trợ đối chiếu mã/tên và khu vực, nhưng không gắn OSM ID hay đủ tọa độ để xác nhận từng khoảng cách nhỏ ở bảng này. [Nguồn GMC/AIP](SOURCE_REFERENCES.md) và [đối chiếu designation](OSM_AIP_CROSSCHECK.md) là tài liệu tham khảo; kết luận kết nối vẫn cần bằng chứng vị trí cụ thể.
- **Không** snap, gộp, xóa Way, sửa cờ hoặc thay đổi Physical Graph V1 theo bảng này. Các edge `review_only` vẫn giữ trạng thái hiện tại. Nếu nhóm xác nhận thay đổi topology, tạo graph phiên bản mới và ghi bằng chứng riêng.

[Bản đồ EDA proximity](../../results/vvnb_spatial/maps/vvnb_eda_proximity_20261215_v1.png) chỉ minh họa ứng viên gần nhất của từng loại EE/EL, không hiển thị đủ các vị trí nêu trên.

## Phóng to 5 cụm taxiway còn mở

[Mở ảnh 8 vị trí](../../results/vvnb_spatial/maps/vvnb_proximity_review_20261218_v1.png) · [Script vẽ lại từ raw và CSV cờ](../../src/preprocessing/vvnb_spatial/plot_proximity.py)

Ảnh dùng EPSG:32648. Nét xám là taxiway khác; nét màu là Way trong cờ; ô vuông là đỉnh nguồn; vòng tròn rỗng là đầu/cuối Way; dấu × và nét đứt là cặp điểm đo khoảng cách. Tên `3a/3b/3c` và `8a/8b` chỉ là tên khung hình, không thêm cờ mới. Lệnh tạo lại: `.venv-eda/bin/python -m src.preprocessing.vvnb_spatial.plot_proximity`.

| Vị trí trên ảnh | Bằng chứng OSM tại điểm cờ | Đối chiếu GMC/AIP | Kết luận cho graph |
| --- | --- | --- | --- |
| **1** · F0001/F0003 | Hai cờ đo cùng cặp tọa độ đầu Way, cách 4,340 m. `V8` và `W11` được vẽ gần nhau; hai đầu được đo mang node ID khác nhau. | GMC thể hiện `V8`; AIP AD 2.8 ghi `W11` là taxilane. Nguồn này xác nhận tên, chưa xác nhận hai đầu Way phải nối. | **Chưa đủ bằng chứng** thêm node. Giữ cờ; xem `W11` theo đúng lớp taxilane khi đánh giá sử dụng sau này. |
| **3a** · F0004/F0010 | Hai cờ ở gần cùng một vị trí, nhưng là hai cặp Way khác nhau. F0004 đo đầu–đầu 3,104 m; F0010 đo đầu–đường 1,234 m. Đầu Way `1471637368` là node `13503987131`; điểm của Way `1468053106` không dùng node ID đó. | GMC thể hiện hành lang `S5` ở mức sơ đồ, không định vị các Way thiếu `ref` và điểm tách ở độ chính xác mét. | **Chưa đủ bằng chứng** chọn một trong hai cách nối; giữ tách. |
| **3b** · F0007 | Đầu Way thiếu `ref` `1468053105` (node `436334323`) cách đường `S5` 3,325 m; không có node chung trong cặp Way. | GMC thể hiện `S5`, không có OSM ID của nhánh thiếu `ref`. | **Chưa đủ bằng chứng** gán chức năng hoặc nối nhánh. |
| **3c** · F0008 | Đầu Way `S5` là node `436334319`, cách đường `S4` 3,519 m. Hai Way có node chung ở một vị trí khác trên cặp Way; điểm đang xét chưa có node chung tại đây. | GMC thể hiện riêng `S4` và `S5`, nhưng không mô tả chính xác nét vẽ nối tại điểm này. | **Giữ cờ**; node chung hiện có không chứng minh cần thêm node ở F0008. |
| **5** · F0006/F0012/F0013 | Cùng một đầu nguồn `436334334` xuất hiện trên ba Way `S6`, `P6`, `P5`; mỗi cờ đo khoảng 4,222 m tới đường `S7`. `S6` và `S7` cũng có node chung trong cặp Way, nhưng hai điểm đo cờ khác node ID. | GMC thể hiện `S6`, `S7`, `P5`, `P6` như các đường có tên; không phân giải cấu trúc node ở điểm đo. | **Một vị trí cần xác minh**, không suy ra ba kết nối mới. Giữ cờ. |
| **7** · F0011 | Đầu `P5` (node `436352370`) cách đường `P4` 3,674 m. Cặp Way có node chung ở chỗ khác; điểm F0011 chưa có node chung. | GMC có `P4` và `P5`, không chỉ rõ một điểm nối bổ sung tại vị trí OSM này. | **Giữ cờ**; không thêm kết nối chỉ vì hai tên xuất hiện cạnh nhau. |
| **8a** · F0014 | Đầu Way thiếu `ref` `621721263` cách đường thiếu `ref` `621721265` 2,102 m; hai Way không chung node. | Không có designation trên hai Way để đối chiếu chắc chắn với nét vẽ GMC. | **Chưa đủ bằng chứng** nối hoặc gán mã. |
| **8b** · F0015 | Đầu Way thiếu `ref` `621721264` cách đường thiếu `ref` `621721265` 3,672 m; hai Way không chung node. Vị trí này cách F0014 khoảng 51 m. | Cùng giới hạn với 8a; phải xem thành vị trí riêng. | **Chưa đủ bằng chứng** nối hoặc gán mã. |

### Giới hạn của đối chiếu chính thức

Đã xem lại [GMC Nội Bài thuộc gói eAIP 29/10/2026](https://aim.vatm.vn/images/stories/vnaic.vn/SanPhamDichVu/AIPVietNam/AIP/2026-10-29-AIRAC/graphics/218836) dưới dạng PDF tạm để kiểm tra; SHA256 `7186f3acfaf4ca6a62dbc25c4acaa3c6b3d23283caba3852fce596cc95282854` khớp metadata đã lưu. Chart thể hiện tên đường và bố cục tổng quan; không gắn OSM ID và không phải bản georeference để đo trực tiếp khoảng cách 1–4 m. Không lưu hoặc ghép ảnh chart vào project. AIP AD 2.8 hỗ trợ designation và taxilane `W11`, không giải quyết từng khoảng hở hình học này.

**Kết quả:** đã hoàn tất rà soát trực quan OSM cho cả 8 vị trí, nhưng **chưa xác nhận kết nối vận hành** cho vị trí nào. Tất cả cờ và trạng thái `review_only` hiện tại giữ nguyên. Nếu cần quyết định graph V2, nhóm phải có bản đồ có tọa độ/khảo sát vị trí chi tiết hơn hoặc xác nhận từ đơn vị quản lý; mỗi thay đổi phải kèm OSM ID, vị trí và lý do.

## Tọa độ để nhóm kiểm tra từng vị trí

Các tọa độ dưới đây là **tâm các cặp điểm đo trong CSV cờ**, được chuyển từ EPSG:32648 sang EPSG:4326. Chúng là điểm mở bản đồ để xem xét, **không phải node đề xuất để nối**. Liên kết OSM có thể hiển thị dữ liệu sống đã thay đổi sau snapshot 13/12/2026; khi kết luận phải đối chiếu lại với raw đã lưu.

| Vị trí | Vĩ độ | Kinh độ | Mở vị trí |
| --- | ---: | ---: | --- |
| 1 | 21.2141122 | 105.8151300 | [OSM](https://www.openstreetmap.org/?mlat=21.2141122&mlon=105.8151300#map=19/21.2141122/105.8151300) |
| 3a | 21.2185969 | 105.7996241 | [OSM](https://www.openstreetmap.org/?mlat=21.2185969&mlon=105.7996241#map=19/21.2185969/105.7996241) |
| 3b | 21.2181598 | 105.7998149 | [OSM](https://www.openstreetmap.org/?mlat=21.2181598&mlon=105.7998149#map=19/21.2181598/105.7998149) |
| 3c | 21.2208035 | 105.7997420 | [OSM](https://www.openstreetmap.org/?mlat=21.2208035&mlon=105.7997420#map=19/21.2208035/105.7997420) |
| 5 | 21.2186044 | 105.8073249 | [OSM](https://www.openstreetmap.org/?mlat=21.2186044&mlon=105.8073249#map=19/21.2186044/105.8073249) |
| 7 | 21.2218145 | 105.8044385 | [OSM](https://www.openstreetmap.org/?mlat=21.2218145&mlon=105.8044385#map=19/21.2218145/105.8044385) |
| 8a | 21.2157688 | 105.8112081 | [OSM](https://www.openstreetmap.org/?mlat=21.2157688&mlon=105.8112081#map=19/21.2157688/105.8112081) |
| 8b | 21.2155684 | 105.8107660 | [OSM](https://www.openstreetmap.org/?mlat=21.2155684&mlon=105.8107660#map=19/21.2155684/105.8107660) |

### Điều kiện để chốt từng vị trí

Với mỗi vị trí, nhóm cần ghi **nguồn và ngày của bằng chứng bổ sung**, đường/điểm thật sự có nối nhau hay không, mức chắc chắn và người xác nhận. Nếu chỉ có ảnh OSM hoặc sơ đồ GMC hiện tại, kết luận vẫn là `chưa đủ bằng chứng`. Nếu xác nhận có kết nối, phải xác định node/đoạn cụ thể và kiểm tra ảnh hưởng tới các edge hiện có trước khi tạo graph V2. Nếu xác nhận không nối, giữ hình học tách và ghi lý do để có thể xem xét bỏ cờ ở **phiên bản QC mới**; không sửa cờ của snapshot cũ.
