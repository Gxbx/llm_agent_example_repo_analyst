from pathlib import Path
from typing import List, Dict


IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "coverage",
    "target",
    "bin",
    "obj"
}

IMPORTANT_FILES = {
    "README.md",
    "AGENTS.md",
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "poetry.lock",
    "Pipfile",
    "pom.xml",
    "build.gradle",
    "settings.gradle",
    "go.mod",
    "Cargo.toml",
    "composer.json",
    "Dockerfile",
    "docker-compose.yml",
    "Makefile",
    ".env.example"
}


def should_ignore(path: Path) -> bool:
    return any(part in IGNORED_DIRS for part in path.parts)


def list_repo_files(repo_path: str, max_files: int = 300) -> List[str]:
    """
    Lista archivos relevantes del repositorio.
    Limita la cantidad para evitar exceso de contexto.
    """

    root = Path(repo_path).resolve()

    if not root.exists():
        raise FileNotFoundError(f"No existe la ruta: {repo_path}")

    files = []

    for path in root.rglob("*"):
        if path.is_dir():
            continue

        if should_ignore(path):
            continue

        relative = path.relative_to(root)
        files.append(str(relative))

        if len(files) >= max_files:
            break

    return files


def read_file_safely(repo_path: str, relative_path: str, max_chars: int = 8000) -> str:
    """
    Lee archivos dentro del repositorio.
    Evita leer archivos enormes o binarios.
    """

    root = Path(repo_path).resolve()
    file_path = (root / relative_path).resolve()

    if root not in file_path.parents and file_path != root:
        return f"ERROR: intento de lectura fuera del repositorio: {relative_path}"

    if not file_path.exists():
        return f"ERROR: archivo no encontrado: {relative_path}"

    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception as error:
        return f"ERROR leyendo {relative_path}: {error}"

    return content[:max_chars]


def build_tree(files: List[str], max_items: int = 120) -> str:
    """
    Crea una vista simple de árbol basada en rutas.
    """

    selected = files[:max_items]
    return "\n".join(f"- {file}" for file in selected)


def detect_stack(files: List[str]) -> Dict[str, str]:
    """
    Detecta stack probable a partir de archivos conocidos.
    No reemplaza el análisis del LLM, solo le da señales.
    """

    file_set = set(files)
    stack = {}

    if "package.json" in file_set:
        stack["ecosystem"] = "Node.js / JavaScript / TypeScript probable"

    if "requirements.txt" in file_set or "pyproject.toml" in file_set:
        stack["ecosystem"] = "Python probable"

    if "pom.xml" in file_set:
        stack["ecosystem"] = "Java / Maven probable"

    if "build.gradle" in file_set or "settings.gradle" in file_set:
        stack["ecosystem"] = "Java/Kotlin / Gradle probable"

    if "go.mod" in file_set:
        stack["ecosystem"] = "Go probable"

    if "Cargo.toml" in file_set:
        stack["ecosystem"] = "Rust probable"

    if "Dockerfile" in file_set:
        stack["container"] = "Docker detectado"

    if "docker-compose.yml" in file_set:
        stack["local_infra"] = "Docker Compose detectado"

    return stack


def find_important_files(files: List[str]) -> List[str]:
    """
    Selecciona archivos de alto valor para contexto inicial.
    """

    selected = []

    for file in files:
        name = Path(file).name

        if name in IMPORTANT_FILES:
            selected.append(file)

        if file.startswith(".github/workflows/"):
            selected.append(file)

        if file.startswith("docs/") and file.endswith(".md"):
            selected.append(file)

    return selected[:20]


def search_candidate_files(files: List[str], task: str) -> List[str]:
    """
    Busca archivos candidatos según palabras clave de la necesidad funcional.
    Es una heurística simple para orientar al LLM.
    """

    task_lower = task.lower()

    keywords = []

    if "login" in task_lower or "auth" in task_lower or "autentic" in task_lower:
        keywords.extend([
            "auth",
            "login",
            "user",
            "usuario",
            "session",
            "jwt",
            "oauth",
            "security"
        ])

    if "pago" in task_lower or "payment" in task_lower:
        keywords.extend([
            "payment",
            "pago",
            "invoice",
            "factura",
            "billing"
        ])

    if "email" in task_lower or "correo" in task_lower:
        keywords.extend([
            "email",
            "mail",
            "notification",
            "correo"
        ])

    if not keywords:
        keywords = [
            word.strip(".,:;()[]{}").lower()
            for word in task_lower.split()
            if len(word) > 4
        ]

    candidates = []

    for file in files:
        file_lower = file.lower()

        if any(keyword in file_lower for keyword in keywords):
            candidates.append(file)

    return candidates[:30]


def collect_repo_context(repo_path: str, task: str) -> Dict:
    """
    Construye el contexto base que luego será interpretado por IA generativa.
    """

    files = list_repo_files(repo_path)
    tree = build_tree(files)
    stack_signals = detect_stack(files)
    important_files = find_important_files(files)
    candidate_files = search_candidate_files(files, task)

    important_contents = {}

    for file in important_files[:10]:
        important_contents[file] = read_file_safely(repo_path, file, max_chars=5000)

    candidate_contents = {}

    for file in candidate_files[:10]:
        candidate_contents[file] = read_file_safely(repo_path, file, max_chars=5000)

    return {
        "files": files,
        "tree": tree,
        "stack_signals": stack_signals,
        "important_files": important_files,
        "important_contents": important_contents,
        "candidate_files": candidate_files,
        "candidate_contents": candidate_contents
    }