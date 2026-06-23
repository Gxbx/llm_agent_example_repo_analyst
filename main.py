import argparse
from agent import run_repo_analyst_agent, save_report


def main():
    parser = argparse.ArgumentParser(
        description="Repo Analyst Agent - Analiza repositorios con IA generativa."
    )

    parser.add_argument(
        "--repo",
        required=True,
        help="Ruta del repositorio a analizar."
    )

    parser.add_argument(
        "--task",
        required=True,
        help="Necesidad funcional o pregunta técnica."
    )

    parser.add_argument(
        "--output",
        default="outputs/repo_analysis.md",
        help="Ruta donde se guardará el reporte."
    )

    args = parser.parse_args()

    print("Analizando repositorio...")
    print(f"Repo: {args.repo}")
    print(f"Tarea: {args.task}")

    report = run_repo_analyst_agent(
        repo_path=args.repo,
        task=args.task
    )

    output_path = save_report(report, args.output)

    print("\n=== REPORTE GENERADO ===\n")
    print(report)

    print(f"\nReporte guardado en: {output_path}")


if __name__ == "__main__":
    main()