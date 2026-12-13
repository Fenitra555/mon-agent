import difflib
import os
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent.parent

# Seul dossier accessible aux outils : l'espace de travail.
ROOT_DIR = Path(
    os.getenv("MONAGENT_WORKSPACE") or Path.home() / "mon-agent-workspace"
).expanduser().resolve()

if ROOT_DIR.is_relative_to(AGENT_DIR) or AGENT_DIR.is_relative_to(ROOT_DIR):
    raise RuntimeError("L'espace de travail doit être séparé de l'agent.")

ROOT_DIR.mkdir(parents=True, exist_ok=True)


def resolve_safe_path(path):
    """Refuse l'extérieur du projet, .git et les secrets."""
    root = ROOT_DIR.resolve()
    target = (root / path).resolve()  # suit les liens symboliques

    if not target.is_relative_to(root):
        raise PermissionError("Accès refusé : chemin hors du projet.")

    for part in (*target.relative_to(root).parts, Path(path).name):
        part = part.lower()
        if (part == ".git" or part == ".env" or part.startswith(".env.")
                or part.endswith((".pem", ".key"))):
            raise PermissionError(f"Accès protégé : {part}")

    return target


def read_file(path):
    try:
        target = resolve_safe_path(path)

        if not target.is_file():
            return "Erreur : fichier introuvable ou invalide."

        if target.stat().st_size > 100_000:
            return "Erreur : fichier trop volumineux (100 Ko maximum)."

        return target.read_text(encoding="utf-8")

    except Exception as error:
        return f"Erreur de lecture : {error}"


def write_file(path, content):
    try:
        target = resolve_safe_path(path)

        if target.exists() and not target.is_file():
            return "Erreur : la cible n'est pas un fichier."

        if len(content.encode("utf-8")) > 100_000:
            return "Erreur : contenu trop volumineux (100 Ko maximum)."

        if not target.parent.exists():
            return "Erreur : le dossier parent n'existe pas."

        print(f"\n[ÉCRITURE] {target.relative_to(ROOT_DIR)}")
        print(f"Taille : {len(content)} caractères")
        before = target.read_text(encoding="utf-8") if target.exists() else ""
        for line in difflib.unified_diff(
                before.splitlines(), content.splitlines(), lineterm=""):
            print(repr(line)[1:-1])

        confirm = input("Autoriser cette écriture ? (o/N) ")
        if confirm.strip().lower() != "o":
            return "Écriture refusée par l'utilisateur."

        target.write_text(content, encoding="utf-8")
        return "Succès : fichier écrit."

    except Exception as error:
        return f"Erreur d'écriture : {error}"
