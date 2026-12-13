import shlex
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

ALLOWED_COMMANDS = {
    "pwd", "ls", "tree", "cat", "head", "tail",
    "grep", "find", "wc", "file", "which",
    "python", "python3", "pytest",
    "git", "mkdir", "touch",
}


def run_terminal(command):
    try:
        args = shlex.split(command)

        if not args:
            return "Erreur : commande vide."

        executable = Path(args[0]).name

        if executable not in ALLOWED_COMMANDS:
            return f"Commande refusée : {executable}."

        if any(".." in arg for arg in args):
            return "Erreur : chemins relatifs interdits."

        if any(arg.startswith("/") for arg in args[1:]):
            return "Erreur : chemins absolus interdits."

        if any(
            Path(arg).name == ".env"
            or Path(arg).name.startswith(".env.")
            or Path(arg).name.endswith((".pem", ".key"))
            for arg in args[1:]
        ):
            return "Erreur : accès aux fichiers sensibles interdit."

        if any(
            any(char in arg for char in [";", "|", "&", "`", "$", "\n"])
            for arg in args
        ):
            return "Erreur : caractères de commande interdits."

        print(f"\n[TERMINAL] {command}")
        confirm = input("Autoriser cette commande ? (o/N) ")

        if confirm.strip().lower() != "o":
            return "Commande refusée par l'utilisateur."

        result = subprocess.run(
            args,
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=60,
            shell=False,
        )

        output = result.stdout
        if result.stderr:
            output += "\n" + result.stderr

        if not output.strip():
            output = "(Aucune sortie)"

        return (
            f"Code de sortie : {result.returncode}\n"
            + output[:8000]
        )

    except subprocess.TimeoutExpired:
        return "Erreur : délai maximal dépassé."

    except Exception as error:
        return f"Erreur terminal : {type(error).__name__}: {error}"
