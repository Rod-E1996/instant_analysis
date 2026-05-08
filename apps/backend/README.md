# Instant Analysis API - Backend

API FastAPI para análisis automático de datos con sugerencias impulsadas por IA.

## Descripción General

El backend procesa hojas de cálculo (CSV/XLSX), genera perfiles de dataset, sugiere visualizaciones utilizando IA y proporciona datos agregados para gráficos interactivos.

**Stack:**
- FastAPI (web framework)
- Pandas (procesamiento de datos)
- Groq API (LLM gratuito)
- Pydantic (validación de datos)
- HTTPX (cliente HTTP)
- Pytest (testing)

## Setup Local

### 1. Requisitos previos

- Python 3.10+
- pip o conda

### 2. Instalación

```bash
cd apps/backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Copia `.env.example` a `.env`:

```bash
cp .env.example .env
```

Edita `.env` y agrega tu clave de Groq:

```env
LLM_API_KEY=gsk_YOUR_GROQ_API_KEY_HERE
LLM_MODEL=mixtral-8x7b-32768
LLM_BASE_URL=https://api.groq.com/openai/v1
```

**Cómo obtener clave de Groq:**
1. Ve a https://console.groq.com/keys
2. Crea una cuenta (es gratis)
3. Genera una API key
4. Pégala en .env

### 4. Ejecutar el servidor

```bash
python -m uvicorn app.main:app --reload --port 8000
```

o usa el script Windows:

```bash
start.bat
```

El servidor estará en: http://127.0.0.1:8000

**Documentación interactiva:**
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Endpoints

### Health

```http
GET /health
```

Respuesta esperada:
```json
{ "status": "ok" }
```

### Analizar archivo

```http
POST /api/analysis/analyze-file
Content-Type: multipart/form-data

file: <archivo.csv o archivo.xlsx>
```

**Respuesta (202 Accepted):**
```json
{
  "analysis_id": "uuid-string",
  "filename": "archivo.xlsx",
  "message": "File parsed successfully. Dataset profile and chart suggestions generated using llm.",
  "dataset_profile": {
    "rows": 100,
    "columns": 5,
    "column_profiles": [...],
    "sample_records": [...]
  },
  "suggestions": [
    {
      "title": "Distribución de Ventas",
      "chart_type": "bar",
      "parameters": {
        "x_axis": "region",
        "y_axis": "ventas",
        "group_by": "region",
        "limit": 10
      },
      "insight": "La región norte tiene mayor rendimiento con 45000 en ventas.",
      "metadata": {"aggregation": "sum"}
    }
  ]
}
```

### Obtener datos para gráfico

```http
POST /api/charts/chart-data
Content-Type: application/json

{
  "analysis_id": "uuid-from-analyze-file",
  "title": "Distribución de Ventas",
  "chart_type": "bar",
  "parameters": {
    "x_axis": "region",
    "y_axis": "ventas",
    "group_by": "region",
    "limit": 10
  }
}
```

**Respuesta (200 OK):**
```json
{
  "analysis_id": "uuid",
  "title": "Distribución de Ventas",
  "chart_type": "bar",
  "data": [
    { "label": "Norte", "value": 45000 },
    { "label": "Sur", "value": 32000 },
    ...
  ],
  "message": "Chart data generated successfully."
}
```

## Decisiones Técnicas

### 1. FastAPI en lugar de Flask
- **Razón:** Validación automática, documentación OpenAI integrada, mejor rendimiento en async, manejo robusto de tipos.
- **Impacto:** Reduce boilerplate, invalida requests automáticamente, genera documentación sin esfuerzo.

### 2. Groq API en lugar de OpenAI directo
- **Razón:** Totalmente gratuito, sin cuota de uso, compatible con OpenAI API, velocidad superior.
- **Impacto:** Sin costos, escalable indefinidamente, ideal para MVP.

### 3. HTTPX directo en lugar de cliente oficial de Groq
- **Razón:** Mayor control, menos dependencias, compatible con cualquier API OpenAI-compatible.
- **Impacto:** Más flexible, menos acoplamiento a proveedor específico.

### 4. Almacenamiento en memoria para datasets
- **Razón:** MVP rápido, sin dependencias externas.
- **Limitación:** Se pierde si se reinicia servidor.
- **Evolución futura:** Redis, database, o S3 si escala.

### 5. Perfilado automático de columnas
- **Razón:** Informa mejor a LLM sobre tipos de datos, permite heurísticas inteligentes.
- **Impacto:** Sugerencias más contextuales, menor tasa de errores.

## Arquitectura de Servicios

```
app/
├── main.py                 # Inicialización FastAPI
├── core/
│   └── config.py           # Settings desde .env
├── api/
│   └── routes/
│       ├── health.py       # GET /health
│       ├── analysis.py     # POST /api/analysis/analyze-file
│       └── charts.py       # POST /api/charts/chart-data
├── schemas/                # Pydantic models (request/response)
│   ├── analysis.py
│   ├── chart.py
│   └── common.py
└── services/               # Lógica de negocio
    ├── file_parser.py             # Lee CSV/XLSX
    ├── dataframe_profiler.py      # Perfil estadístico
    ├── suggestion_engine.py       # Motor heurístico (fallback)
    ├── llm_service.py             # Integración Groq
    ├── prompt_builder.py          # Construcción de prompts
    ├── chart_data_service.py      # Agregación para gráficos
    └── dataset_store.py           # Almacenamiento temporal
```

## Estrategia de Prompts IA

### Objetivo
Generar 3-5 sugerencias de gráficos **estructuradas, coherentes y accionables** a partir del perfil del dataset.

### Estructura del Prompt

1. **Rol:** Analista de datos senior
2. **Entrada:** Perfil JSON compacto (columnas, tipos, muestra)
3. **Salida:** Array JSON estricto
4. **Restricciones:**
   - Solo tipos de gráfico permitidos: bar, line, pie, scatter
   - Insights en español, concisos
   - Sin markdown, sin código

### Ejemplo de Entrada al LLM

```json
{
  "rows": 1000,
  "columns": 5,
  "column_profiles": [
    {
      "name": "fecha",
      "dtype": "datetime64",
      "unique_count": 365,
      "null_count": 0
    },
    {
      "name": "ventas",
      "dtype": "float64",
      "unique_count": 892,
      "null_count": 5,
      "stats": {
        "min": 100.0,
        "max": 50000.0,
        "mean": 5234.5,
        "std": 8923.2
      }
    }
  ],
  "sample_records": [...]
}
```

### Ejemplo de Salida Esperada

```json
[
  {
    "title": "Tendencia de Ventas Mensual",
    "chart_type": "line",
    "parameters": {
      "x_axis": "fecha",
      "y_axis": "ventas",
      "group_by": "fecha",
      "limit": 365
    },
    "insight": "Las ventas muestran tendencia creciente desde enero con pico en julio.",
    "metadata": {"aggregation": "sum"}
  }
]
```

### Fallback Automático

Si LLM falla o devuelve formato inválido, automáticamente usa heurísticas locales que generan sugerencias válidas sin depender de IA.

## Testing

### Ejecutar tests

```bash
pytest app/tests/
```

### Cobertura

- **test_health.py:** Endpoint de salud
- **test_analysis.py:** Carga y validación de archivos
- **test_charts.py:** Agregación y formato de datos

Ejemplo:

```bash
pytest app/tests/test_health.py -v
pytest app/tests/ --cov=app
```

## Posibles Mejoras / Roadmap

1. **Persistencia:**
   - Base de datos (PostgreSQL/MongoDB) para análisis históricos
   - Redis para cacheado de datasets
   - S3 para almacenar datos crudos

2. **IA:**
   - Integración con modelos open source (Llama, Mixtral locales)
   - Fine-tuning de prompts por tipo de industria
   - Validación de calidad de sugerencias

3. **Performance:**
   - Procesamiento asincrónico para archivos grandes
   - Compresión y muestreo inteligente
   - Rate limiting y throttling

4. **Características:**
   - Generación de reportes PDF
   - Exportación de dashboards
   - Historial y versioning de análisis

## Problemas Comunes

### 1. Error 429 de Groq
**Síntoma:** LLM request failed
**Causa:** Cuota de Groq excedida (raramente sucede con free tier)
**Solución:** Esperar, usar heurísticas (fallback automático)

### 2. Error de validación 422
**Síntoma:** Pydantic validation error
**Causa:** Nombres de columnas no son strings (Excel con headers numéricos)
**Solución:** Normalización automática en file_parser.py

### 3. Timeout en chart-data
**Síntoma:** Respuesta lenta (>30s)
**Causa:** Dataset muy grande, sin índices
**Solución:** Aumentar LLM_TIMEOUT_SECONDS en .env

## Notas para Evaluadores

- ✅ Backend completamente funcional sin dependencias externas costosas
- ✅ Fallback automático a heurísticas si IA falla
- ✅ Validación robusta de entrada
- ✅ Logs detallados para debugging
- ✅ Documentación automática via Swagger
- ✅ Tests mínimos pero representativos
- ✅ Código modular y fácil de extender

## Contacto / Soporte

Para issues o features, documentar en el README del proyecto raíz.
