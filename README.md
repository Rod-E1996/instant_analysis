# Analisis al Instante

Aplicacion full-stack para convertir archivos CSV/XLSX en dashboards con sugerencias de visualizacion impulsadas por IA.

## Stack

- Frontend: React + Vite + TypeScript + Recharts
- Backend: FastAPI + Pandas + Pydantic + HTTPX
- IA: Groq API (OpenAI-compatible)

## Estructura del Monorepo

```text
instant_analysis/
	apps/
		frontend/
		backend/
	docs/
	packages/
	sample_data/
```

## Setup Local

### 1) Clonar e instalar dependencias backend

```bash
cd apps/backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
# source venv/bin/activate
pip install -r requirements.txt
```

### 2) Configurar variables backend

```bash
cd apps/backend
copy .env.example .env
```

Edita el archivo `.env` y define al menos:

```env
LLM_API_KEY=TU_GROQ_KEY
LLM_MODEL=groq/compound
LLM_BASE_URL=https://api.groq.com/openai/v1
```

### 3) Levantar backend

```bash
cd apps/backend
python -m uvicorn app.main:app --reload --port 8000
```

Documentacion API:

- http://127.0.0.1:8000/docs

### 4) Configurar frontend

```bash
cd apps/frontend
npm install
```

Opcionalmente crea `apps/frontend/.env` con:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 5) Levantar frontend

```bash
cd apps/frontend
npm run dev
```

## Flujo de Uso

1. Subir archivo `.csv` o `.xlsx`.
2. Backend analiza el dataset y genera sugerencias (LLM con fallback heuristico).
3. Frontend muestra tarjetas de analisis.
4. Al agregar una tarjeta, frontend pide datos agregados a `chart-data`.
5. Se renderiza el grafico en el dashboard.

## Endpoints Principales

- `POST /api/analysis/analyze-file`
	- Input: archivo en `multipart/form-data` (`file`).
	- Output: `analysis_id`, `dataset_profile`, `suggestions`.

- `POST /api/charts/chart-data`
	- Input: `analysis_id`, `chart_type`, `parameters`.
	- Output: datos agregados listos para graficar.

## Decisiones Tecnicas

1. FastAPI para contratos claros y validacion automatica.
2. Pandas para parseo y agregaciones rapidas de CSV/XLSX.
3. Groq para IA sin costo en prototipo.
4. Fallback heuristico cuando falla LLM para no romper UX.
5. `chart-data` devuelve datos agregados y evita exponer dataset crudo en cliente.

## Enfoque de Prompt Engineering

El prompt obliga salida JSON estructurada y restringe:

1. Numero de sugerencias (3 a 5).
2. Tipos de grafico permitidos (`bar`, `line`, `pie`, `scatter`).
3. Campos requeridos (`title`, `chart_type`, `parameters`, `insight`, `metadata`).
4. Insight breve y util en espanol.

Referencia: [apps/backend/app/services/prompt_builder.py](apps/backend/app/services/prompt_builder.py)

## Pruebas

```bash
cd apps/backend
pytest app/tests/ -v
```
