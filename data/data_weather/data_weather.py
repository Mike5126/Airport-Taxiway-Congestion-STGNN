
import requests
import pandas as pd
import numpy as np
import json

# ==========================================
# 1. CAU HINH
# ==========================================

STATION = "VVNB"
LATITUDE = 21.2212
LONGITUDE = 105.8072

TIMEZONE = "Asia/Ho_Chi_Minh"
START_DATE = "2026-09-01"

NOW = pd.Timestamp.now(tz=TIMEZONE)
END_DATE = NOW.strftime("%Y-%m-%d")

URL = (
    "https://historical-forecast-api.open-meteo.com"
    "/v1/forecast"
)

# ==========================================
# 2. CAC BIEN DU LIEU 15 PHUT
# ==========================================

variables_15min = [
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "apparent_temperature",
    "precipitation",
    "rain",
    "visibility",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "wind_speed_80m",
    "wind_direction_80m",
    "weather_code",
    "cape",
    "lightning_potential",
    "freezing_level_height",
    "sunshine_duration",
    "shortwave_radiation",
    "direct_radiation",
    "diffuse_radiation",
    "is_day"
]

# ==========================================
# 3. CAC BIEN BO SUNG THEO GIO
# ==========================================

variables_hourly = [
    "pressure_msl",
    "surface_pressure",
    "cloud_cover",
    "cloud_cover_low",
    "cloud_cover_mid",
    "cloud_cover_high",
    "precipitation_probability",
    "showers",
    "wet_bulb_temperature_2m",
    "vapour_pressure_deficit",
    "boundary_layer_height",
    "convective_inhibition",
    "lifted_index"
]

# ==========================================
# 4. THAM SO API
# ==========================================

params = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_date": START_DATE,
    "end_date": END_DATE,
    "minutely_15": ",".join(variables_15min),
    "hourly": ",".join(variables_hourly),
    "timezone": TIMEZONE,
    "temperature_unit": "celsius",
    "wind_speed_unit": "ms",
    "precipitation_unit": "mm"
}

# ==========================================
# 5. TAI DU LIEU
# ==========================================

response = requests.get(
    URL,
    params=params,
    timeout=180
)

if not response.ok:
    raise RuntimeError(response.text)

data = response.json()

if "minutely_15" not in data:
    raise ValueError("Khong co du lieu 15 phut")

# Luu JSON goc
with open(
    "NoiBai_Weather_Raw.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(data, f, ensure_ascii=False)

# ==========================================
# 6. CHUYEN THANH DATAFRAME
# ==========================================

df_15min = pd.DataFrame(data["minutely_15"])
df_hourly = pd.DataFrame(data["hourly"])

for df in [df_15min, df_hourly]:

    df["time"] = (
        pd.to_datetime(df["time"])
        .dt.tz_localize(TIMEZONE)
    )

    df.sort_values("time", inplace=True)

# Luu moc thoi gian cua du lieu theo gio
df_hourly["hourly_source_time"] = (
    df_hourly["time"]
)

# ==========================================
# 7. GHEP DU LIEU 15 PHUT VA THEO GIO
# ==========================================

df = pd.merge_asof(
    df_15min,
    df_hourly,
    on="time",
    direction="backward",
    tolerance=pd.Timedelta("1h")
)

# Loai bo cac moc thoi gian tuong lai
df = df[df["time"] <= NOW].copy()

# ==========================================
# 8. BO SUNG THONG TIN
# ==========================================

df["station"] = STATION
df["latitude"] = LATITUDE
df["longitude"] = LONGITUDE

df["time_vietnam"] = df["time"]
df["time_utc"] = df["time"].dt.tz_convert("UTC")

df["date"] = df["time"].dt.date
df["hour"] = df["time"].dt.hour
df["minute"] = df["time"].dt.minute
df["day_of_week"] = df["time"].dt.dayofweek

df["source"] = "Open-Meteo Historical Forecast"

df["temporal_resolution_minutes"] = 15
df["is_interpolated_model_data"] = 1

# ==========================================
# 9. TAO CAC DAC TRUNG THOI TIET
# ==========================================

def binary_feature(series, condition):
    return (
        condition.astype("Int64")
        .where(series.notna(), pd.NA)
    )

# Co mua
df["is_rain"] = binary_feature(
    df["rain"],
    df["rain"] > 0
)

# Cuong do mua uoc tinh (mm/h)
df["rain_intensity_mmh"] = df["rain"] * 4

# Mua lon - nguong thu nghiem
df["is_heavy_rain"] = binary_feature(
    df["rain_intensity_mmh"],
    df["rain_intensity_mmh"] >= 10
)

# Tam nhin thap - nguong thu nghiem
df["is_low_visibility"] = binary_feature(
    df["visibility"],
    df["visibility"] < 1000
)

# Gio manh - nguong thu nghiem
df["is_strong_wind"] = binary_feature(
    df["wind_speed_10m"],
    df["wind_speed_10m"] >= 10
)

# Gio giat manh
df["is_strong_gust"] = binary_feature(
    df["wind_gusts_10m"],
    df["wind_gusts_10m"] >= 15
)

# Giong
df["is_thunderstorm"] = binary_feature(
    df["weather_code"],
    df["weather_code"].isin([95, 96, 99])
)

# Suong mu
df["is_fog"] = binary_feature(
    df["weather_code"],
    df["weather_code"].isin([45, 48])
)

# Chenh lech nhiet do va diem suong
df["dewpoint_depression"] = (
    df["temperature_2m"]
    - df["dew_point_2m"]
)

# Bieu dien huong gio theo sin/cos
wind_rad = np.deg2rad(
    df["wind_direction_10m"]
)

df["wind_direction_sin"] = np.sin(wind_rad)
df["wind_direction_cos"] = np.cos(wind_rad)

# ==========================================
# 10. GIAI MA MA THOI TIET WMO
# ==========================================

weather_mapping = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Light rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Light snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}

df["weather_description"] = (
    df["weather_code"].map(weather_mapping)
)

# ==========================================
# 11. KIEM TRA CHAT LUONG DU LIEU
# ==========================================

df = (
    df.drop_duplicates(subset=["time"])
    .sort_values("time")
    .reset_index(drop=True)
)

expected_time = pd.date_range(
    start=pd.Timestamp(
        START_DATE, tz=TIMEZONE
    ),
    end=NOW.floor("15min"),
    freq="15min"
)

missing_time = expected_time.difference(
    pd.DatetimeIndex(df["time"])
)

missing_report = pd.DataFrame({
    "column": df.columns,
    "missing_count": df.isna().sum().values,
    "missing_percent": (
        df.isna().mean() * 100
    ).round(2).values
})

# ==========================================
# 12. XUAT DATASET
# ==========================================

filename = "NoiBai_Weather_Detailed_15min.csv"

df.to_csv(
    filename,
    index=False,
    encoding="utf-8-sig"
)

missing_report.to_csv(
    "NoiBai_Weather_Missing_Report.csv",
    index=False,
    encoding="utf-8-sig"
)

# Luu thong tin don vi
units = {
    "minutely_15": data.get("minutely_15_units"),
    "hourly": data.get("hourly_units")
}

with open(
    "NoiBai_Weather_Units.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(units, f, ensure_ascii=False, indent=4)

# ==========================================
# 13. HIEN THI KET QUA
# ==========================================

print("=" * 60)
print("DATASET THOI TIET SAN BAY NOI BAI")
print("=" * 60)

print("San bay:", STATION)
print("So dong:", len(df))
print("So cot:", len(df.columns))
print("Bat dau:", df["time"].min())
print("Ket thuc:", df["time"].max())
print("So moc thoi gian bi thieu:", len(missing_time))
print("File:", filename)

print("\nTHONG KE DU LIEU THIEU")
display(missing_report)

print("\n20 BAN GHI DAU TIEN")
display(df.head(20))
