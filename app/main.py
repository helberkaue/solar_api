from fastapi import FastAPI, HTTPException
from app.models import SolarInput, SolarResponse, SolarEstimate
from app.services.climate import fetch_climate
from app.services.ai import analyze_solar

app = FastAPI(
    title="Solar API",
    description="Previsão de geração solar",
    version="0.1.0",
)

TARIFA_KWH = 0.75
FATOR_CO2  = 0.0816

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/solar/forecast", response_model=SolarResponse)
async def solar_forecast(body: SolarInput):
    try:
        clima = await fetch_climate(body.latitude, body.longitude, body.data)
    except Exception as e:
        print(f"Erro ao buscar clima: {e}")
        raise HTTPException(status_code=502, detail=f"Erro ao buscar clima: {e}")

    potencia_kwp  = (body.potencia_wp * body.num_placas) / 1000
    eficiencia    = body.eficiencia_pct / 100
    fator_nuvens = 1 - (clima.cloud_cover_pct / 100) * 0.65
    fator_temp = 1 - max(0, (clima.temp_max - 25) * 0.004)
    hsp = round(clima.sunshine_hours * fator_nuvens, 2)
    energia_kwh = round(potencia_kwp * hsp * eficiencia * fator_temp, 2)
    economia      = round(energia_kwh * TARIFA_KWH, 2)
    co2           = round(energia_kwh * FATOR_CO2, 3)

    estimativa = SolarEstimate(
        energia_kwh=energia_kwh,
        economia_brl=economia,
        co2_evitado_kg=co2,
        hsp=hsp,
    )

    try:
        analise = await analyze_solar(body, clima, estimativa)
    except Exception as e:
        print(f"Erro na análise IA: {e}")
        raise HTTPException(status_code=502, detail=f"Erro na análise IA: {e}")

    return SolarResponse(
        input=body,
        clima=clima,
        estimativa=estimativa,
        analise_ia=analise,
    )