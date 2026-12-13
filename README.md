# Agrometrics

## Microclimate-Driven Crop Disease Severity Assessment and Outbreak Progression Forecasting

Agrometrics is a software-centric agricultural intelligence platform that estimates crop disease pressure from microclimate telemetry and forecasts how disease severity may progress over time.

Instead of waiting for visible leaf symptoms, Agrometrics combines temperature, relative humidity, soil moisture, leaf wetness, disease-favorable exposure, vapor-pressure deficit, growing degree days, and crop stage to provide earlier field intelligence.

Built as an IIIT Bhubaneswar B.Tech project, the platform combines data engineering, epidemiological feature engineering, multi-task deep learning, temporal forecasting, REST microservices, GIS visualization, and Docker deployment.

---

## What the platform predicts

1. **Severity Index** — continuous estimated disease severity from `0–100%`.
2. **Ordinal Risk Rating** — `Low`, `Moderate`, `High`, or `Critical`.
3. **Progression Velocity** — estimated rate of severity change over the forecast window.

```text
Microclimate telemetry → Epidemiological features → Multi-task inference
       → Severity + risk + velocity → Prescriptive field advisory
```

## Core capabilities

- Downloads hourly historical weather from Open-Meteo.
- Validates and harmonizes telemetry from raw CSV sources.
- Provides a deterministic synthetic fallback when external data is unavailable.
- Applies rolling median filtering and cubic-spline hourly alignment.
- Computes THDI, VPD, GDD, PRW, severity, risk, and progression velocity.
- Trains a shared PyTorch multi-task neural network.
- Trains a seven-day LSTM using 168 hourly observations.
- Benchmarks Decision Tree, Random Forest, XGBoost, and PyTorch models.
- Exports the trained model to ONNX and applies INT8 dynamic quantization.
- Exposes Flask inference endpoints.
- Persists farm and prediction data with Spring Boot, JPA, and PostgreSQL.
- Fetches seven-day GPS weather forecasts through Open-Meteo.
- Provides a React dashboard with gauges, charts, advisories, and Leaflet GIS maps.
- Runs as a four-service Docker Compose application.

---

## Architecture

```text
React Dashboard :3000
        │
Spring Boot Core :8080 ─── PostgreSQL :5432
        │
Flask ML API :5000
        │
PyTorch / ONNX + engineered telemetry
```

| Service | Technology | Port | Responsibility |
|---|---|---:|---|
| Frontend | React, Vite, Tailwind, Recharts, React-Leaflet | 3000 | Dashboard and field interaction |
| Backend | Java 17, Spring Boot, Spring Data JPA | 8080 | APIs, persistence, forecasts, advisory logic |
| ML service | Python, Flask, PyTorch, ONNX Runtime | 5000 | Feature transformation and inference |
| Database | PostgreSQL 16 | 5432 | Plots, telemetry, and prediction history |

### Runtime architecture

```mermaid
flowchart LR
    UI[React Dashboard\nVite + Tailwind + Leaflet] -->|REST / JSON| API[Spring Boot Core\nValidation + JPA]
    API --> DB[(PostgreSQL)]
    API -->|Telemetry / forecast context| ML[Flask ML Service]
    ML --> MODEL[PyTorch Multi-task Model]
    ML --> ONNX[Quantized ONNX Runtime]
    API --> WEATHER[Open-Meteo Forecast API]
    WEATHER --> API
```

### Prediction lifecycle

```mermaid
sequenceDiagram
    participant User as Grower / Researcher
    participant UI as React Dashboard
    participant API as Spring Boot
    participant Weather as Open-Meteo
    participant ML as Flask ML Service
    participant DB as PostgreSQL

    User->>UI: Enter telemetry or GPS coordinates
    UI->>API: Submit observation / forecast request
    API->>Weather: Request hourly weather when GPS is used
    Weather-->>API: Seven-day hourly telemetry
    API->>ML: Send engineered telemetry context
    ML-->>API: Severity, risk, velocity, confidence
    API->>DB: Store prediction record
    API-->>UI: Prediction and prescriptive advisory
    UI-->>User: Gauge, trajectory, map, and action card
```

---

## Repository structure

```text
Agrometics/
├── data-pipeline/       ingestion, preprocessing, features, tests
├── ml-service/          PyTorch models, training, Flask API, ONNX
├── backend-core/        Spring Boot domain, repositories, services, REST
├── frontend-ui/         React dashboard, branding, maps, charts
├── scripts/             integration smoke test
├── docker-compose.yml
├── .env.example
└── README.md
```

Important generated artifacts are stored under `data-pipeline/processed/` and `ml-service/weights/`.

---

## Data pipeline

### Acquire telemetry

```powershell
python data-pipeline/ingest.py --download
```

The current pipeline produces 6,552 validated hourly observations for representative agricultural locations including Habiganj, Narrabri, and Dapoli.

Telemetry schema:

```text
timestamp, location, latitude, longitude, crop
temperature_c, relative_humidity_pct, soil_moisture_pct
leaf_wetness_hours, source
```

### Preprocess

```powershell
python data-pipeline/preprocess.py
```

Processing includes five-observation rolling median filtering, one-hour alignment, cubic-spline interpolation, and physical-bound clipping.

### Engineer features and split data

```powershell
python data-pipeline/features.py
```

This creates `features.csv`, `train.csv`, `val.csv`, `test.csv`, and `scaler.pkl` with a `70% / 15% / 15%` split.

### Data-to-model pipeline

```mermaid
flowchart TD
    RAW[Open-Meteo archive or raw CSVs] --> INGEST[Ingestion + schema validation]
    INGEST --> CLEAN[Rolling median filtering]
    CLEAN --> ALIGN[Cubic-spline hourly alignment]
    ALIGN --> FEATURES[THDI + VPD + GDD + PRW]
    FEATURES --> SPLIT[70 / 15 / 15 split + MinMax scaler]
    SPLIT --> TRAIN[Train dense multi-task model]
    SPLIT --> LSTM[Train 168-hour LSTM model]
    TRAIN --> BENCH[Benchmark + ONNX export]
    LSTM --> DEPLOY[Inference deployment]
    BENCH --> DEPLOY
```

Features include:

- **THDI:** 72-hour count where temperature is `20–28°C` and RH is at least `85%`.
- **VPD:** Tetens saturated vapor pressure and vapor-pressure deficit.
- **GDD:** cumulative growing degree days above `10°C`.
- **PRW:** phenological risk weight bounded to `[0.1, 1.0]`.

---

## Machine learning

### Dense multi-task model

```text
8 input features → 128 → 64 → 32
```

The network contains a shared encoder plus three heads: severity sigmoid scaled to `0–100`, four-class risk logits, and a linear velocity projection.

Training uses AdamW, gradient clipping, early stopping, and learnable homoscedastic uncertainty weighting across MSE, Cross-Entropy, and Smooth L1 losses.

```powershell
python ml-service/train.py --epochs 40 --patience 8
```

### Seven-day LSTM

The temporal extension consumes `168 hourly observations × 8 features`.

```powershell
python ml-service/train_lstm.py --epochs 8
```

### Benchmark and ONNX

```powershell
python ml-service/benchmark.py
python ml-service/export_onnx.py
```

Outputs include `benchmark_results.json`, `agrometrics_multitask.onnx`, and `agrometrics_quantized.onnx`.

---

## ML API

### Health

```http
GET http://localhost:5000/health
```

### Prediction

```http
POST http://localhost:5000/predict
Content-Type: application/json

{
  "temperature_c": 25,
  "relative_humidity_pct": 88,
  "soil_moisture_pct": 55,
  "leaf_wetness_hours": 6,
  "crop_stage": "flowering"
}
```

Example response:

```json
{
  "severity_pct": 96.786,
  "risk_class": 2,
  "risk_label": "high",
  "velocity": 21.158,
  "confidence": 0.9975
}
```

Feature engineering and scaling are performed inside the service. Optional telemetry history can be supplied for a more complete exposure calculation.

---

## Spring Boot API

```http
POST /api/v1/predict/manual
GET  /api/v1/history
GET  /api/v1/predict/forecast?lat=24.3745&lon=91.4156&cropStage=flowering
```

The forecast endpoint retrieves seven days of hourly weather from Open-Meteo, transforms it into telemetry history, and routes the latest context to Flask.

Risk levels map to practical advisory tiers: routine monitoring, increased scouting and drainage, targeted treatment and row isolation, or emergency containment.

---

## Frontend dashboard

The dashboard includes IIT Bhubaneswar branding, an India-focused agri-tech theme, crop-field visual background, manual telemetry entry, severity gauge, seven-day chart, prescriptive cards, clickable sidebar navigation, and a Leaflet map with risk-colored farm plots.

Run locally:

```powershell
cd frontend-ui
npm install
npm run dev
```

Production build:

```powershell
npm run build
```

---

## Docker deployment

```powershell
docker compose up --build -d
docker compose ps
```

Open:

- Dashboard: [http://localhost:3000](http://localhost:3000)
- ML health: [http://localhost:5000/health](http://localhost:5000/health)
- Backend history: [http://localhost:8080/api/v1/history](http://localhost:8080/api/v1/history)

Stop the platform:

```powershell
docker compose down
```

Reset the database volume only when intentionally required:

```powershell
docker compose down -v
```

---

## End-to-end verification

With Docker services running:

```powershell
python scripts/integration_smoke.py
```

The smoke test verifies Flask health, prediction structure, Spring Boot history, and frontend availability. The current local deployment has passed the ML, backend, frontend, Docker, and integration checks.

Verification summary:

| Layer | Result |
|---|---|
| Data pipeline | Tests passed |
| Dense PyTorch model | Shape, range, and loss tests passed |
| LSTM model | 168-step sequence tests passed |
| Benchmarking | Four model families evaluated |
| ONNX Runtime | Quantized model loaded successfully |
| Flask API | Contract tests passed |
| Spring Boot | Context and service tests passed |
| React | Production build passed |
| Docker | Compose and live startup verified |
| Integration | ML, backend, and frontend smoke test passed |

---

## Configuration

```powershell
Copy-Item .env.example .env
```

Important variables include `OPEN_METEO_ARCHIVE_URL`, `AGROMETRICS_START_DATE`, `AGROMETRICS_END_DATE`, `AGROMETRICS_RANDOM_SEED`, `SPRING_DATASOURCE_URL`, `SPRING_DATASOURCE_USERNAME`, `SPRING_DATASOURCE_PASSWORD`, and `ML_SERVICE_URL`.

---

## Responsible use

Agrometrics produces decision-support estimates, not definitive disease diagnoses. Predictions should be combined with field scouting, local disease knowledge, crop-stage observations, extension recommendations, product labels, and local agricultural regulations.

Any fungicide recommendation must follow local registration, label directions, pre-harvest intervals, resistance-management requirements, worker-safety rules, and professional agronomic guidance.

---

## Academic contribution

Agrometrics demonstrates a complete applied AI and full-stack system rather than an isolated notebook. Its central contribution is reducing the incubation reality gap between environmental disease pressure and visible symptom-based diagnosis through domain features, multi-task learning, temporal modeling, uncertainty weighting, quantized deployment, weather integration, prescriptive mapping, and GIS visualization.

## Project identity

**Project:** Agrometrics  
**Institution:** Indian Institute of Technology Bhubaneswar  
**Project type:** B.Tech Project / Applied AI and Full-Stack Systems  
**Focus:** Agricultural microclimate intelligence, disease severity assessment, and outbreak progression forecasting

## License

Add the license selected by the authors before public release. Until then, all rights are reserved by the project authors.
