# Solar Forecast API

API para previsão de geração de energia solar com análise de IA.

## Instalação

```bash
git clone https://github.com/helberkaue/solar-api
cd solar-api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # preencha com sua chave
python run.py
```

## Uso

POST /solar/forecast
```json
{
  "latitude": -9.665,
  "longitude": -35.735,
  "potencia_wp": 700,
  "num_placas": 12,
  "eficiencia_pct": 80,
  "inclinacao_graus": 20,
  "data": "2026-05-24"
}
```