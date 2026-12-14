"""Politique unique : ce que les outils ont le droit de faire."""
import os
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent.parent

# Seul dossier accessible aux outils : l'espace de travail.
ROOT_DIR = Path(
    os.getenv("MONAGENT_WORKSPACE") or Path.home() / "projects"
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


# Commande -> lettres d'options autorisées.
FLAGS = {
    "pwd": "", "ls": "lah1tr", "cat": "n", "head": "n", "tail": "n",
    "grep": "nilwcvoEFH", "wc": "lwcm", "mkdir": "p", "touch": "",
}
FIND_FLAGS = {"-name", "-iname", "-type", "-maxdepth", "-path", "-not"}
GIT_COMMANDS = {"status", "diff", "log"}
GIT_FLAGS = {"--stat", "--oneline", "--cached", "--short", "-n"}
TEST_FLAGS = {"-s", "-p", "-k", "-v", "-q"}


def check_command(args):
    """Liste blanche : tout ce qui n'est pas prévu est refusé."""
    name, rest = args[0], args[1:]

    if name in ("python", "python3"):
        if rest[:2] != ["-m", "unittest"]:
            raise PermissionError("seul « python -m unittest » est permis")
        if os.getenv("MONAGENT_ALLOW_TESTS") != "1":
            raise PermissionError(
                "tests désactivés ; l'utilisateur doit relancer avec "
                "MONAGENT_ALLOW_TESTS=1"
            )
        rest, allowed = rest[2:], TEST_FLAGS.__contains__
    elif name == "git":
        if not rest or rest[0] not in GIT_COMMANDS:
            raise PermissionError("git : status, diff ou log seulement")
        rest, allowed = rest[1:], GIT_FLAGS.__contains__
    elif name == "find":
        allowed = FIND_FLAGS.__contains__
    elif name in FLAGS:
        def allowed(flag):
            letters = flag[1:]
            return letters.isdigit() or set(letters) <= set(FLAGS[name])
    else:
        raise PermissionError(f"commande non autorisée : {name}")

    for arg in rest:
        if arg.startswith("-"):
            if not allowed(arg):
                raise PermissionError(f"option non autorisée : {arg}")
        else:
            resolve_safe_path(arg)
