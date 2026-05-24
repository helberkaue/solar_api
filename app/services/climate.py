import httpx
from datetime import date
from app.models import ClimateData

async def fetch_climate(lat: float, lon: float, data: date) -> ClimateData:
    hoje = date.today()

    if data < hoje:
        base_url = "https://archive-api.open-meteo.com/v1/archive"
    else:
        base_url = "https://api.open-meteo.com/v1/forecast"

    daily_vars = ",".join([
        "sunshine_duration",
        "precipitation_sum",
        "cloud_cover_mean",
        "temperature_2m_max",
        "temperature_2m_min",
        "wind_speed_10m_max",
        "shortwave_radiation_sum",
    ])

    url = (
        f"{base_url}"
        f"?latitude={lat}&longitude={lon}"
        f"&daily={daily_vars}"
        f"&timezone=auto"
        f"&start_date={data.isoformat()}&end_date={data.isoformat()}"
    )

    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=10)
        if response.status_code != 200:
            print(f"OPEN-METEO ERRO: {response.text}")
            response.raise_for_status()

    d = response.json()["daily"]

    return ClimateData(
        sunshine_hours=round(d["sunshine_duration"][0] / 3600, 2),
        cloud_cover_pct=d["cloud_cover_mean"][0],
        precipitation_mm=d["precipitation_sum"][0],
        temp_max=d["temperature_2m_max"][0],
        temp_min=d["temperature_2m_min"][0],
        wind_speed_kmh=d["wind_speed_10m_max"][0],
        radiation_mj_m2=d.get("shortwave_radiation_sum", [None])[0],
    )