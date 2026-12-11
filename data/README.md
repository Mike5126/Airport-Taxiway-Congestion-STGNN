# Data Documentation

## 1. Dataset Overview

Dữ liệu phục vụ nghiên cứu phát hiện và dự báo ùn tắc đường lăn tại sân bay quốc tế Nội Bài bằng ST-GNN.

| Parameter | Value |
|---|---|
| Airport | Noi Bai International Airport (HAN / VVNB) |
| Study Period | 01/09/2026 – 30/11/2026 |
| Duration | 91 days |
| Timezone | UTC+7 |
| Aggregation Interval | 1 minute |
| Prediction Horizon | 5, 10, 15 minutes |

## 2. Dataset Download

Do dung lượng dữ liệu lớn, dataset đầy đủ được lưu trữ trên Google Drive thay vì GitHub.

**[Download Dataset – Google Drive](https://drive.google.com/drive/folders/1sL8L3Ecyk4LWoQ8bSa-UjDHJNm_H2ire?usp=sharing)**

## 3. Data Sources

| Dataset | Source | Description |
|---|---|---|
| Aircraft Ground Data | OpenSky Network | Vị trí và trạng thái máy bay mặt đất |
| Weather Data | IEM METAR | Dữ liệu khí tượng sân bay |
| Airport Map | OpenStreetMap / AIP | Mạng lưới đường lăn |
| Airborne Data | OpenSky Network | Dữ liệu máy bay tiếp cận, hướng mở rộng |

## 4. Directory Structure

```text
data/
├── raw/
│   ├── opensky/
│   │   ├── 2026-09/
│   │   ├── 2026-10/
│   │   └── 2026-11/
│   ├── weather/
│   ├── airport_map/
│   └── airborne/
├── interim/
├── processed/
├── sample/
└── README.md
```
