# Repo Analyst Report

## 1. Resumen ejecutivo

El repositorio parece ser una plataforma MLOps para predicción de incumplimiento crediticio en microcrédito, con pipeline de datos medallón, entrenamiento de modelos, API, dashboard y despliegue en Docker/Kubernetes.  
La evidencia es bastante clara porque `README.md`, `docker-compose.yml`, `Makefile` y `requirements.txt` describen explícitamente ese flujo.  
También hay señales fuertes de componentes de serving (`fastapi`, `streamlit`) y de orquestación/operación (`mlflow`, `prefect`, `k8s`).  
No se observa todavía el árbol completo de `src/`, así que la estructura interna del código sólo puede inferirse parcialmente.  
Para la tarea de login social, no hay evidencia de autenticación existente; por tanto, la identificación de candidatos es necesariamente preliminar.  

## 2. Stack principal detectado

| Elemento | Hallazgo | Evidencia | Nivel de certeza |
|---|---|---|---|
| Lenguaje principal | Python | `pyproject.toml` con `requires-python = ">=3.11"` y `requirements.txt` | Alta |
| Framework API | FastAPI + Uvicorn | `requirements.txt`; `docker-compose.yml` ejecuta `uvicorn credit_risk.api.main:app` | Alta |
| UI / dashboard | Streamlit | `requirements.txt`; `docker-compose.yml` usa `streamlit run dashboard/app.py` y `dashboard/chat_app.py` | Alta |
| ML / entrenamiento tabular | scikit-learn, XGBoost, LightGBM, CatBoost, SHAP | `requirements.txt`; `README.md` describe entrenamiento y explicabilidad | Alta |
| MLOps / tracking | MLflow | `docker-compose.yml` levanta `mlflow`; `README.md` lo menciona; `mlruns/` existe | Alta |
| Orquestación / workflows | Prefect | `requirements.txt` incluye `prefect`; el `Makefile` invoca pipelines por módulos | Media |
| Persistencia local de datos | Parquet, CSV, DuckDB, PyArrow, Polars, pandas | `requirements.txt`; árbol muestra `data/lake/*.parquet`, `models/*.csv`, `*.parquet` | Alta |
| Object storage compatible S3 | MinIO / S3 | `.env.example` y `docker-compose.yml` con `S3_*` y servicio `minio` | Alta |
| Contenerización | Docker / Docker Compose | `Dockerfile`, `docker-compose.yml`, `Makefile` | Alta |
| Despliegue Kubernetes | Manifiestos K8s | carpeta `k8s/` y `k8s/README.md` | Alta |
| Testing | pytest | `pytest.ini`, `requirements.txt`, carpeta `tests/` | Alta |

## 3. Estructura del proyecto

### Raíz del repositorio
- **Configuración y ejecución**: `Dockerfile`, `docker-compose.yml`, `Makefile`, `.env.example`, `pyproject.toml`, `requirements.txt`, `pytest.ini`.
- **Documentación**: `README.md`, `docs/`, `k8s/README.md`, `CODEX_PROJECT_INSTRUCTIONS.md`.
- **Datos y artefactos**: `data/`, `models/`, `mlruns/`.

### Carpetas principales observadas
- **`dashboard/`**  
  Contiene `app.py` y `chat_app.py`. Por nombre y el `docker-compose.yml`, parece albergar la UI principal y una UI de chat/consulta.
- **`configs/`**  
  Configuración del pipeline/modelo: `model.yaml`, `paths.yaml`, `table_registry.yaml`. Probablemente define rutas, tablas, features y parámetros de entrenamiento.
- **`data/`**  
  - `raw/`: archivos TXT fuente del banco.
  - `reports/`: reportes derivados del profiling.
  - `lake/`: estructura tipo medallón (`bronze/`, y por README también `silver/`, `gold/`).
- **`docs/`**  
  Documentación de avance y optimización.
- **`k8s/`**  
  Manifiestos de despliegue de ConfigMap, MLflow, API, dashboard, chat y jobs batch.
- **`notebooks/`**  
  Exploración y análisis de datos/modelo; útil para investigación pero no para runtime.
- **`tests/`**  
  Suite de pruebas por dominios: API, batch scoring, validación gold, tuning, interpretabilidad, IO, métricas, monitoring, profiling, features temporales, threshold validation, training.
- **`mlruns/`**  
  Tracking local de MLflow y artefactos de modelos.
- **`models/`**  
  Métricas y predicciones generadas por entrenamiento/scoring.
- **`src/`**  
  No aparece en el árbol resumido, pero el `Makefile`, `docker-compose.yml` y `pyproject.toml` sugieren que contiene el paquete principal `credit_risk`.

## 4. Puntos de entrada

### Ejecución / aplicación
- `uvicorn credit_risk.api.main:app`  
  Evidencia: `docker-compose.yml`, `Makefile`.
- `streamlit run dashboard/app.py`  
  Evidencia: `docker-compose.yml`, `Makefile`.
- `streamlit run dashboard/chat_app.py`  
  Evidencia: `docker-compose.yml`, `Makefile`.

### Pipelines / batch
- `python -m credit_risk.pipelines.run_all`  
  Evidencia: `docker-compose.yml`, `Makefile`.
- `python -m credit_risk.pipelines.ingest_bronze`
- `python -m credit_risk.pipelines.build_silver`
- `python -m credit_risk.pipelines.build_gold`
- `python -m credit_risk.training.train --config configs/model.yaml`
- `python -m credit_risk.training.tune --config configs/model.yaml`
- `python -m credit_risk.inference.batch_score --config configs/model.yaml --registry configs/table_registry.yaml`
- `python -m credit_risk.validation.thresholds --config configs/model.yaml`
- `python -m credit_risk.monitoring.drift --config configs/model.yaml`
- `python -m credit_risk.interpretability.explain --config configs/model.yaml`

### Configuración
- `.env` / `.env.example`
- `configs/model.yaml`
- `configs/paths.yaml`
- `configs/table_registry.yaml`

### Pruebas
- `pytest`  
  Evidencia: `Makefile`, `pytest.ini`, carpeta `tests/`.

### Despliegue
- `docker compose up ...`
- `kubectl apply -f k8s/...`
- `docker build -t credit-risk-mlops:local .`

## 5. Archivos candidatos para la necesidad solicitada

> Necesidad solicitada: agregar login social.  
> No hay evidencia de autenticación actual; por eso estos candidatos son inferidos a partir de puntos de entrada UI/API observados.

| Archivo | Por qué es candidato | Tipo de cambio esperado | Riesgo |
|---|---|---|---|
| `dashboard/app.py` | Es una entrada Streamlit principal; si el login social protege la UI, este suele ser el primer punto a intervenir | Integración de login antes de renderizar vistas, manejo de sesión/usuario | Medio |
| `dashboard/chat_app.py` | Otra UI separada expuesta por Streamlit; probablemente también deba quedar protegida | Misma lógica de autenticación o reutilización de sesión | Medio |
| `src/credit_risk/api/main.py` | La API es el backend expuesto por Uvicorn; login social puede requerir endpoints de auth o validación de sesión/token | Middleware, endpoints OAuth/callback, validación de tokens | Alto |
| `src/credit_risk/api/*` | Cualquier router/servicio de la API podría necesitar verificación de identidad/autorización | Guards de autorización y propagación de identidad | Alto |
| `docker-compose.yml` | Hay servicios expuestos por puertos; puede requerir variables de entorno, redirect URLs y secretos | Variables OAuth, puertos, URLs de callback, secretos | Medio |
| `.env.example` | Necesario para documentar nuevas credenciales/URLs de proveedor social | Nuevas variables de configuración | Bajo |
| `configs/*.yaml` | Si el login afecta acceso por rol o feature flags, podría requerir configuración centralizada | Parámetros de auth/roles/allowed providers | Medio |
| `k8s/20-api.yaml` | Si la API autentica por OIDC/OAuth, necesitará variables/secretos en K8s | Secrets, env vars, ingress/callback URLs | Alto |
| `k8s/30-dashboard.yaml` | Si el dashboard se protege, el despliegue debe reflejar nuevas variables | Secrets, env vars, configuración de sesión | Alto |
| `k8s/31-chat.yaml` | Igual que el dashboard, pero para el chat | Secrets, env vars, configuración de sesión | Alto |

## 6. Riesgos técnicos

### Alto
- **No se observa ningún sistema de autenticación existente**: integrar login social desde cero puede afectar API, dashboard y despliegue.
- **Hay múltiples superficies expuestas**: API, dashboard y chat, cada una con su propio entrypoint.
- **No se ve el código de `src/`**: faltan detalles para saber si ya existe middleware, dependencias compartidas o patrón de sesiones.
- **Kubernetes y Docker Compose deberán alinearse**: cambiar auth implica secretos, URLs de callback y posiblemente proxy/ingress.

### Medio
- **Duplicación de lógica entre Streamlit apps**: `dashboard/app.py` y `dashboard/chat_app.py` podrían requerir la misma integración.
- **Dependencia fuerte de variables de entorno**: cambios de auth suelen introducir muchas variables nuevas.
- **Posible impacto en pruebas**: la suite actual está orientada a ML/data; faltan pruebas visibles de UI/auth.

### Bajo
- **Stack tecnológico base es relativamente estándar**: Python + FastAPI + Streamlit + Docker facilita integrar capas externas de auth.
- **El proyecto ya usa configuración centralizada**: `.env.example` y `configs/` ayudan a introducir parámetros sin dispersión.

## 7. Plan de implementación sugerido

1. Confirmar el flujo exacto de login social deseado: proveedor, alcance y qué componentes deben protegerse.
2. Identificar si la autenticación se aplicará sólo al dashboard/chat o también a la API.
3. Revisar el código real de `src/credit_risk/api/main.py` y de `dashboard/app.py` / `dashboard/chat_app.py` para ubicar puntos de integración.
4. Revisar `k8s/*.yaml` y `docker-compose.yml` para determinar dónde inyectar secretos, redirect URIs y variables de entorno.
5. Definir si el sistema usará OAuth/OIDC con sesión en frontend o validación de tokens en backend.
6. Establecer el modelo de autorización: acceso libre, por dominio, por rol, o por grupo.
7. Diseñar una estrategia única para las dos UIs Streamlit para evitar duplicación.
8. Preparar un plan de pruebas sobre login, logout, expiración de sesión y acceso no autorizado.

## 8. Pruebas sugeridas

### Casos felices
- Usuario inicia sesión con proveedor social válido y accede al dashboard.
- Usuario autenticado puede usar chat y API según permisos.
- La sesión persiste al navegar/refrescar dentro del tiempo esperado.

### Casos borde
- Usuario cancela el login en el proveedor.
- Token expirado o revocado.
- Correo/dominio no permitido.
- Callback URL incorrecta o ausente.
- Variables de entorno de auth faltantes.

### Regresión
- El pipeline de ML sigue funcionando sin auth.
- `make test`, `make api`, `make dashboard`, `make chat` siguen arrancando.
- Los healthchecks de Docker Compose continúan respondiendo.
- Despliegue en K8s sigue aplicando manifiestos sin romper variables existentes.

### Pruebas técnicas
- Validación de redirect/callback.
- Validación de estado de sesión.
- Validación de autorización por endpoint.
- Pruebas de integración entre frontend Streamlit y API.
- Pruebas de configuración en Docker Compose y Kubernetes.

## 9. Preguntas para validar con líder técnico o cliente

- ¿Qué proveedor social se requiere: Google, Microsoft, GitHub, otro?
- ¿El login debe proteger sólo la UI o también la API?
- ¿Se necesita soporte multi-tenant o solo usuarios internos?
- ¿Habrá control por dominio, por rol o por grupo?
- ¿Dónde se administrarán secretos y redirect URLs: Compose, K8s, ambos?
- ¿Se requiere SSO corporativo/OIDC en vez de login social público?
- ¿Qué experiencia de usuario se espera para logout y expiración de sesión?
- ¿El chat debe reutilizar la misma sesión que el dashboard?
- ¿Existen restricciones de seguridad/compliance sobre envío de datos a terceros?
- ¿Hay un proxy/ingress ya definido que pueda manejar callbacks OAuth?

## 10. Próximos pasos

1. Abrir y revisar `src/credit_risk/api/main.py`.
2. Revisar `dashboard/app.py` y `dashboard/chat_app.py`.
3. Revisar `k8s/20-api.yaml`, `k8s/30-dashboard.yaml` y `k8s/31-chat.yaml`.
4. Confirmar proveedor de autenticación y flujo OAuth/OIDC requerido.
5. Identificar variables de entorno nuevas y su lugar de almacenamiento.
6. Definir qué superficies deben quedar protegidas primero.
7. Mapear cambios necesarios en pruebas e integración sin tocar aún el código.