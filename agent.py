from pathlib import Path

from llm_client import ask_llm
from repo_tools import collect_repo_context
from prompts import SYSTEM_PROMPT, build_repo_analysis_prompt


def run_repo_analyst_agent(repo_path: str, task: str) -> str:
    """
    Ejecuta el flujo completo del Repo Analyst Agent.

    Entrada:
    - ruta del repositorio
    - necesidad funcional o pregunta técnica

    Proceso:
    - listar archivos
    - detectar stack
    - leer README/configs
    - buscar candidatos
    - generar reporte con IA generativa

    Salida:
    - reporte Markdown
    """

    context = collect_repo_context(repo_path, task)
    prompt = build_repo_analysis_prompt(task, context)

    report = ask_llm(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt
    )

    return report


def save_report(report: str, output_path: str = "outputs/repo_analysis.md") -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    return str(output)

