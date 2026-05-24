from openai import AsyncOpenAI
from app.models import ClimateData, SolarInput, SolarEstimate
from app.core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def analyze_solar(
    inp: SolarInput,
    clima: ClimateData,
    est: SolarEstimate,
) -> str:
    potencia_kwp = (inp.potencia_wp * inp.num_placas) / 1000

    if est.energia_kwh >= potencia_kwp * 4:
        classificacao = "excelente"
    elif est.energia_kwh >= potencia_kwp * 3:
        classificacao = "bom"
    elif est.energia_kwh >= potencia_kwp * 2:
        classificacao = "regular"
    else:
        classificacao = "ruim"

    if clima.precipitation_mm > 10:
        contexto_chuva = f"chuva intensa ({clima.precipitation_mm:.1f}mm)"
    elif clima.precipitation_mm > 0:
        contexto_chuva = f"chuva leve ({clima.precipitation_mm:.1f}mm)"
    else:
        contexto_chuva = "sem chuva"

    if clima.cloud_cover_pct > 70:
        contexto_nuvens = "céu muito nublado"
    elif clima.cloud_cover_pct > 40:
        contexto_nuvens = "parcialmente nublado"
    else:
        contexto_nuvens = "céu aberto"

    prompt = f"""Você é um especialista em energia solar fotovoltaica analisando um sistema real.

SISTEMA:
- {inp.num_placas} placas de {inp.potencia_wp}Wp = {potencia_kwp:.2f} kWp instalados
- Eficiência do inversor/cabeamento: {inp.eficiencia_pct}%
- Inclinação: {inp.inclinacao_graus}° | Localização: lat {inp.latitude}, lon {inp.longitude}
- Data consultada: {inp.data}

ESTIMATIVA:
- Geração calculada: {est.energia_kwh} kWh
- Referência do app de monitoramento: informe ao usuário que pode haver diferença de ±15% dependendo do inversor real

CLIMA DO DIA:
- Horas de sol efetivas: {clima.sunshine_hours}h
- Condição: {contexto_nuvens} ({clima.cloud_cover_pct:.0f}% cobertura)
- Precipitação: {contexto_chuva}
- Temperatura: {clima.temp_min}°C min / {clima.temp_max}°C max
- Vento: {clima.wind_speed_kmh:.0f} km/h
- Radiação solar: {clima.radiation_mj_m2 or 'N/D'} MJ/m²

RESULTADO:
- Geração: {est.energia_kwh} kWh (dia classificado como {classificacao.upper()})
- HSP efetiva: {est.hsp}h
- Economia: R$ {est.economia_brl}
- CO₂ evitado: {est.co2_evitado_kg} kg

Com base ESPECIFICAMENTE nesses números, responda em 3 partes curtas:

1. DIAGNÓSTICO: Por que esse dia foi {classificacao}? Cite os números reais (ex: "apenas {clima.sunshine_hours}h de sol com {clima.cloud_cover_pct:.0f}% de nuvens reduziu...").

2. IMPACTO FINANCEIRO: O que {est.energia_kwh} kWh significa na prática para esse sistema de {potencia_kwp:.1f} kWp? Compare com o potencial máximo do sistema.

3. RECOMENDAÇÃO: Uma ação concreta e específica para esse sistema nessa condição climática.

Seja direto, use os números reais, máximo 180 palavras. Não repita informações entre as seções."""

    response = await client.chat.completions.create(
        model="gpt-4o",
        max_tokens=512,
        temperature=0.7,
        messages=[
            {"role": "system", "content": "Você é um engenheiro especialista em sistemas fotovoltaicos. Suas análises são precisas, baseadas em dados reais e sempre trazem insights diferentes dependendo das condições do dia."},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content