# Repo Analyst Agent

Herramienta de línea de comandos en Python que inspecciona un repositorio local, reúne señales técnicas relevantes y solicita a un modelo de OpenAI un reporte de análisis en Markdown. Su propósito es acelerar el entendimiento inicial de una base de código frente a una necesidad funcional o una pregunta técnica, sin modificar el repositorio analizado.

El resultado está orientado a una revisión rápida por parte de un desarrollador senior: resume el stack detectado, la estructura, posibles puntos de entrada, archivos candidatos, riesgos, plan de implementación y pruebas sugeridas.

> Estado actual: proyecto mínimo funcional. No incluye suite de pruebas, pipeline de CI/CD, empaquetado distribuible ni un archivo `.env.example`.

## Contenido

- [Qué hace](#qué-hace)
- [Arquitectura y flujo](#arquitectura-y-flujo)
- [Requisitos](#requisitos)
- [Instalación y configuración](#instalación-y-configuración)
- [Uso](#uso)
- [Salida generada](#salida-generada)
- [Cómo reúne el contexto](#cómo-reúne-el-contexto)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Configuración](#configuración)
- [Seguridad, privacidad y costes](#seguridad-privacidad-y-costes)
- [Limitaciones conocidas](#limitaciones-conocidas)
- [Validación y desarrollo](#validación-y-desarrollo)
- [Solución de problemas](#solución-de-problemas)
- [Mejoras recomendadas](#mejoras-recomendadas)

## Qué hace

Al ejecutar el comando, Repo Analyst Agent:

1. Recibe la ruta de un repositorio y una tarea o pregunta técnica.
2. Recorre sus archivos relevantes, omitiendo directorios generados o de dependencias conocidos.
3. Detecta señales básicas del ecosistema a partir de manifiestos, como `requirements.txt`, `package.json` o `pom.xml`.
4. Selecciona archivos de alto valor (README, manifiestos, archivos de contenedor, documentación, etc.) y archivos candidatos en función de palabras clave de la tarea.
5. Construye un prompt con la evidencia recolectada y lo envía al modelo configurado mediante la API de OpenAI Responses.
6. Imprime el reporte Markdown y lo guarda en la ruta solicitada.

No edita el repositorio objetivo. La única escritura que realiza la aplicación es el archivo de reporte indicado por `--output`.

## Arquitectura y flujo

```text
CLI (main.py)
    │
    ├─ valida argumentos: --repo, --task y --output
    ▼
Orquestación (agent.py)
    │
    ├─ collect_repo_context(repo, task)
    │      └─ Exploración y selección local (repo_tools.py)
    │
    ├─ build_repo_analysis_prompt(task, context)
    │      └─ Instrucciones y formato del reporte (prompts.py)
    │
    ├─ ask_llm(system_prompt, user_prompt)
    │      └─ OpenAI Responses API (llm_client.py)
    │
    └─ save_report(report, output)
           └─ Archivo Markdown
```

La separación actual se organiza por responsabilidad:

| Componente | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada CLI y lectura de argumentos. |
| `agent.py` | Orquesta la extracción de contexto, la generación del prompt, la llamada al modelo y el guardado. |
| `repo_tools.py` | Recorre el repositorio, excluye directorios, detecta señales de stack y selecciona archivos. |
| `prompts.py` | Define las reglas para el modelo y el formato del reporte esperado. |
| `llm_client.py` | Inicializa el cliente OpenAI, carga `.env` y ejecuta la petición al modelo. |

## Requisitos

- Python 3 instalado y disponible como `python`.
- Una cuenta de OpenAI con credenciales válidas para usar la API.
- Acceso de red a la API de OpenAI durante el análisis.
- Lectura local sobre el repositorio objetivo y escritura sobre la ruta de salida elegida.

Las dependencias directas declaradas son:

- `openai`: cliente para la API de OpenAI.
- `python-dotenv`: carga de variables desde `.env`.

No se declara una versión mínima de Python ni versiones fijas de dependencias en el repositorio actual. Para ejecuciones reproducibles, conviene fijarlas en un lockfile o en un `requirements.txt` con versiones.

## Instalación y configuración

Desde la raíz de este repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

En macOS o Linux, la activación habitual es:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Cree un archivo `.env` en la raíz del proyecto. No lo incorpore al control de versiones: ya está incluido en `.gitignore`.

```dotenv
OPENAI_API_KEY=tu_clave_de_api
# Opcional. Si se omite, se usa gpt-4.1-mini.
OPENAI_MODEL=gpt-4.1-mini
```

`OPENAI_API_KEY` es necesaria para que el SDK pueda autenticarse. `OPENAI_MODEL` es opcional; el valor por defecto definido en `llm_client.py` es `gpt-4.1-mini`.

## Uso

La interfaz requiere dos argumentos: la ruta del repositorio que se analizará y la necesidad técnica que debe orientar el análisis.

```powershell
python main.py --repo "C:\ruta\al\repositorio" --task "Necesito identificar dónde implementar autenticación por roles"
```

Por defecto, el reporte se escribe en `outputs/repo_analysis.md`.

```powershell
python main.py `
  --repo "C:\ruta\al\repositorio" `
  --task "Evaluar los archivos y riesgos para añadir autenticación por roles"
```

Para definir una ubicación de salida distinta:

```powershell
python main.py `
  --repo "C:\ruta\al\repositorio" `
  --task "Localizar el flujo de carga de archivos y proponer pruebas" `
  --output "outputs\analisis-carga-archivos.md"
```

En macOS o Linux:

```bash
python main.py \
  --repo /ruta/al/repositorio \
  --task "Localizar el flujo de carga de archivos y proponer pruebas" \
  --output outputs/analisis-carga-archivos.md
```

Use comillas cuando la ruta o la tarea contengan espacios. El directorio padre de la salida se crea automáticamente si no existe.

### Argumentos

| Argumento | Obligatorio | Valor por defecto | Descripción |
| --- | --- | --- | --- |
| `--repo` | Sí | — | Ruta del repositorio local que se inspeccionará. |
| `--task` | Sí | — | Necesidad funcional o pregunta técnica que guía la selección de archivos y el reporte. |
| `--output` | No | `outputs/repo_analysis.md` | Archivo Markdown en el que se guardará el resultado. |

Para consultar la ayuda integrada:

```powershell
python main.py --help
```

## Salida generada

El modelo recibe un formato de salida solicitado por `prompts.py`. Normalmente el reporte contiene:

1. Resumen ejecutivo.
2. Stack principal detectado, con evidencia y nivel de certeza.
3. Estructura del proyecto.
4. Puntos de entrada de aplicación, configuración, pruebas y despliegue.
5. Archivos candidatos para atender la necesidad indicada.
6. Riesgos técnicos clasificados por severidad.
7. Plan de implementación sugerido, sin escribir código.
8. Pruebas sugeridas: casos felices, borde, regresión y técnicas.
9. Preguntas de validación para el líder técnico o cliente.
10. Próximos pasos concretos.

El repositorio incluye un ejemplo de artefacto generado en [`outputs/repo_analysis.md`](outputs/repo_analysis.md). Es una muestra de formato, no una fuente de verdad sobre el repositorio analizado en ese momento.

## Cómo reúne el contexto

La recolección no pretende reemplazar un análisis completo del código; prepara contexto inicial para el modelo con límites explícitos.

### Directorios ignorados

`repo_tools.py` excluye, entre otros, los siguientes directorios durante el recorrido:

```text
.git, .venv, venv, node_modules, dist, build, .next, .nuxt,
__pycache__, .pytest_cache, .mypy_cache, coverage, target, bin, obj
```

Esto reduce ruido procedente de dependencias, archivos compilados y resultados generados. Puede dejar fuera código o configuración relevante si un proyecto lo almacena en uno de esos nombres.

### Límites de tamaño y selección

| Elemento | Límite actual | Comportamiento |
| --- | ---: | --- |
| Archivos inventariados | 300 | El recorrido se detiene al alcanzar este número. |
| Elementos del árbol incluido | 120 | El árbol del prompt toma los primeros archivos inventariados. |
| Archivos importantes | 20 | Se seleccionan por nombre conocido, documentación y workflows. |
| Contenido de archivos importantes | 10 archivos, 5.000 caracteres c/u | Se adjunta al prompt el prefijo de cada archivo seleccionado. |
| Archivos candidatos | 30 | Se seleccionan por coincidencia de palabras en su ruta. |
| Contenido de candidatos | 10 archivos, 5.000 caracteres c/u | Se adjunta al prompt el prefijo de cada candidato. |

Los archivos importantes se detectan mediante nombres como `README.md`, `AGENTS.md`, `requirements.txt`, `pyproject.toml`, `package.json`, `Dockerfile`, `docker-compose.yml`, `Makefile` y `.env.example`; también se consideran documentos bajo `docs/` y workflows bajo `.github/workflows/`.

La selección de candidatos se basa en palabras clave de la tarea y en coincidencias contra las rutas de archivo. Para tareas de autenticación, pago o correo existen conjuntos de palabras predefinidos; para el resto, se toman las palabras de más de cuatro caracteres de `--task`. Es una heurística de orientación, no una búsqueda semántica ni una garantía de cobertura.

## Estructura del proyecto

```text
repo-analyst-agent/
├── agent.py                    # Flujo de análisis y persistencia del reporte
├── llm_client.py               # Cliente OpenAI y lectura de variables de entorno
├── main.py                     # CLI
├── prompts.py                  # Prompt de sistema y plantilla de reporte
├── repo_tools.py               # Inspección local del repositorio
├── requirements.txt            # Dependencias Python
├── outputs/
│   └── repo_analysis.md        # Ejemplo / salida predeterminada
└── .gitignore                  # Exclusiones de Git, incluida .env
```

## Configuración

| Variable | Requerida | Valor predeterminado | Uso |
| --- | --- | --- | --- |
| `OPENAI_API_KEY` | Sí, en la práctica | — | Credencial que utiliza el cliente de OpenAI. |
| `OPENAI_MODEL` | No | `gpt-4.1-mini` | Identificador del modelo usado para generar el reporte. |

El módulo `llm_client.py` ejecuta `load_dotenv()` al importarse. Por ello, el archivo `.env` debe estar disponible en el directorio de trabajo desde el que se ejecuta el comando, normalmente la raíz de este proyecto.

## Seguridad, privacidad y costes

Antes de analizar un repositorio, tenga en cuenta que parte de su contenido se incorpora al prompt enviado a OpenAI:

- Los contenidos de los archivos importantes y candidatos seleccionados se envían al proveedor, truncados según los límites descritos arriba.
- El inventario y las rutas de archivos también se incorporan al contexto.
- `.env` no es un archivo importante por defecto, pero el recorrido puede incluir su nombre en el árbol si está dentro del repositorio objetivo. No coloque secretos en nombres de archivos ni analice repositorios que no puedan compartirse con el proveedor configurado.
- Revise el repositorio objetivo antes de ejecutarlo si contiene claves, datos personales, código regulado o información confidencial.
- Cada ejecución consume tokens y puede generar coste de API. El coste depende del modelo configurado y del contexto recolectado.

Medidas recomendadas:

1. Use una clave de API con controles de gasto y rotación adecuados.
2. Ejecute el agente sobre una copia saneada cuando el repositorio tenga información sensible.
3. Reduzca el contexto o implemente reglas de exclusión adicionales antes de usarlo con monorepos grandes.
4. Mantenga `.env` fuera de Git y no escriba claves en comandos, documentación o reportes.

## Limitaciones conocidas

- No hay pruebas automatizadas en este repositorio.
- No se observan archivos de CI/CD ni una configuración de despliegue de la herramienta.
- Las dependencias no están fijadas por versión; una actualización del SDK puede cambiar comportamientos.
- No se declara una versión mínima de Python.
- La detección de stack se basa solo en nombres de archivos conocidos y puede sobrescribir la señal `ecosystem` si hay varios manifiestos.
- El inventario se limita a los primeros 300 archivos encontrados; en repositorios grandes, archivos relevantes posteriores podrían no considerarse.
- El contenido se corta por caracteres y no existe una priorización semántica ni análisis de dependencias/importaciones.
- La heurística de archivos candidatos inspecciona rutas, no el contenido de los archivos.
- La aplicación no captura ni transforma errores de autenticación, red, límite de cuota o respuesta del proveedor; estos se propagan al usuario.
- No hay validación específica de que `--repo` sea un repositorio Git; basta con que la ruta exista.
- El reporte final es generado por un modelo y debe revisarse contra el código fuente antes de tomar decisiones de implementación.

## Validación y desarrollo

No existe un comando de pruebas declarado. Como comprobación mínima de sintaxis, puede analizar los módulos sin ejecutar llamadas de red:

```powershell
python -c "import ast, pathlib; [ast.parse(p.read_text(encoding='utf-8')) for p in pathlib.Path('.').glob('*.py')]; print('Sintaxis OK')"
```

Para una validación funcional controlada, ejecute el CLI contra un repositorio pequeño y no sensible. Verifique que:

1. Se muestra el repositorio y la tarea en consola.
2. Se crea el archivo indicado por `--output`.
3. El reporte contiene las diez secciones solicitadas.
4. Las rutas y conclusiones del reporte se corresponden con el repositorio objetivo.

Las contribuciones deberían añadir al menos:

- pruebas unitarias para `repo_tools.py` (exclusiones, límites, rutas fuera del repositorio y heurísticas);
- pruebas para la construcción del prompt;
- un cliente OpenAI inyectable o simulado para probar `agent.py` sin consumir API;
- un archivo `.env.example` sin secretos;
- versiones fijadas y, preferiblemente, un lockfile;
- linting, formateo y CI.

## Solución de problemas

### `ModuleNotFoundError` para `openai` o `dotenv`

Active el entorno virtual e instale las dependencias:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Error de autenticación, cuota o modelo al llamar a OpenAI

Compruebe que `OPENAI_API_KEY` está definida, que la cuenta tiene acceso al modelo de `OPENAI_MODEL` y que la red permite conectar con la API. Si no necesita un modelo distinto, elimine `OPENAI_MODEL` para usar el valor por defecto definido por el proyecto.

### `FileNotFoundError: No existe la ruta...`

Revise el valor de `--repo`. En PowerShell, use comillas para rutas con espacios.

### El reporte no identifica archivos relevantes

La selección actual es limitada y basada en nombres/rutas. Use una tarea más precisa, por ejemplo: `"identificar endpoints de autenticación y sus pruebas"`. Si no basta, amplíe las heurísticas de `search_candidate_files` o el número máximo de archivos tras evaluar el impacto en contexto, privacidad y coste.

### El reporte resulta incompleto en un monorepo

Analice el subproyecto concreto en lugar de la raíz del monorepo, o ajuste los límites de inventario y priorización en `repo_tools.py`.

## Mejoras recomendadas

En orden de impacto práctico:

1. Agregar `.env.example`, versiones de dependencias y una versión mínima de Python para facilitar instalaciones repetibles.
2. Incorporar pruebas unitarias y mocks del cliente LLM; actualmente no hay red de seguridad ante regresiones.
3. Añadir manejo de excepciones con mensajes de error claros para ruta inválida, API key ausente, cuotas y fallos de red.
4. Permitir reglas configurables de inclusión/exclusión y redactado de secretos antes de construir el prompt.
5. Reemplazar o complementar la selección por rutas con búsqueda de contenido, análisis de imports y priorización de puntos de entrada.
6. Añadir una opción `--dry-run` que muestre el contexto recolectado sin enviarlo a la API.
7. Establecer CI para ejecutar pruebas, formato y análisis estático en cada cambio.

## Licencia

Este repositorio no contiene un archivo de licencia. No asuma permisos de redistribución o uso distintos de los que determine su propietario hasta añadir una licencia explícita.
