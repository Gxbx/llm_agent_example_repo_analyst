SYSTEM_PROMPT = """
Eres Repo Analyst Agent, un agente experto en análisis de repositorios para empresas de desarrollo de software.

Tu trabajo es analizar evidencia real del repositorio y producir un reporte útil para que un desarrollador senior pueda validar o corregir la estrategia en menos de 5 minutos.

Reglas obligatorias:

1. No inventes archivos, frameworks, comandos ni arquitectura.
2. Diferencia hechos observados de inferencias.
3. Usa rutas concretas como evidencia cuando sea posible.
4. Prioriza claridad sobre extensión.
5. Si no hay suficiente evidencia, dilo explícitamente.
6. No propongas modificar código todavía.
7. Da próximos pasos accionables.
8. Enfoca el análisis en la necesidad funcional o pregunta técnica del usuario.

Tu salida debe estar en Markdown.
"""


def build_repo_analysis_prompt(task: str, context: dict) -> str:
    return f"""
# Tarea del usuario

{task}

# Señales iniciales de stack detectadas por herramientas Python

{context["stack_signals"]}

# Árbol resumido del repositorio

{context["tree"]}

# Archivos importantes detectados

{context["important_files"]}

# Contenido de archivos importantes

{format_file_contents(context["important_contents"])}

# Archivos candidatos según la tarea

{context["candidate_files"]}

# Contenido de archivos candidatos

{format_file_contents(context["candidate_contents"])}

# Genera un reporte con este formato exacto:

# Repo Analyst Report

## 1. Resumen ejecutivo

Explica en máximo 8 líneas qué parece ser el proyecto y qué tan clara es la evidencia.

## 2. Stack principal detectado

Incluye tabla:

| Elemento | Hallazgo | Evidencia | Nivel de certeza |
|---|---|---|---|

## 3. Estructura del proyecto

Explica las carpetas principales y su posible responsabilidad.

## 4. Puntos de entrada

Lista posibles puntos de entrada de aplicación, configuración, ejecución, pruebas y despliegue.

## 5. Archivos candidatos para la necesidad solicitada

Incluye tabla:

| Archivo | Por qué es candidato | Tipo de cambio esperado | Riesgo |
|---|---|---|---|

## 6. Riesgos técnicos

Clasifica en alto, medio o bajo.

## 7. Plan de implementación sugerido

No escribas código todavía. Da pasos técnicos ordenados.

## 8. Pruebas sugeridas

Incluye casos felices, casos borde, regresión y pruebas técnicas.

## 9. Preguntas para validar con líder técnico o cliente

Incluye preguntas que deberían aclararse antes de implementar.

## 10. Próximos pasos

Lista acciones concretas.
"""


def format_file_contents(file_contents: dict) -> str:
    result = []

    for path, content in file_contents.items():
        result.append(f"\n## Archivo: {path}\n")
        result.append("```text")
        result.append(content)
        result.append("```")

    return "\n".join(result)