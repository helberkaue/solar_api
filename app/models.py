from pydantic import BaseModel, Field
from datetime import date

class SolarInput(BaseModel):
    latitude: float = Field(..., example=-9.665)
    longitude: float = Field(..., example=-35.735)
    potencia_wp: float = Field(..., description="Potência de cada placa em Wp", example=550)
    num_placas: int = Field(..., description="Número de placas", example=10)
    eficiencia_pct: float = Field(default=80.0, description="Eficiência do sistema em %")
    inclinacao_graus: float = Field(default=20.0, description="Inclinação dos painéis em graus")
    data: date = Field(default_factory=date.today, example="2026-05-24")

class ClimateData(BaseModel):
    sunshine_hours: float
    cloud_cover_pct: float
    precipitation_mm: float
    temp_max: float
    temp_min: float
    wind_speed_kmh: float
    radiation_mj_m2: float | None

class SolarEstimate(BaseModel):
    energia_kwh: float
    economia_brl: float
    co2_evitado_kg: float
    hsp: float

class SolarResponse(BaseModel):
    input: SolarInput
    clima: ClimateData
    estimativa: SolarEstimate
    analise_ia: str