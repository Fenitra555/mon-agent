import os
import shlex
import subprocess
import sys

from tools.console import confirm
from tools.filesystem import ROOT_DIR, resolve_safe_path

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


def run_terminal(command):
    try:
        args = shlex.split(command)
        if not args:
            return "Erreur : commande vide."

        check_command(args)

        print(f"\n[TERMINAL] {command!r}")
        if not confirm("Autoriser cette commande ? (o/N) "):
            return "Commande refusée par l'utilisateur."

        if args[0] in ("python", "python3"):
            args[0] = sys.executable

        env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "TERM")
               if k in os.environ}

        result = subprocess.run(
            args, cwd=ROOT_DIR, capture_output=True, text=True,
            timeout=60, stdin=subprocess.DEVNULL, env=env,
        )
        output = result.stdout
        if result.stderr:
            output += "\n" + result.stderr

        return (
            f"Code de sortie : {result.returncode}\n"
            + (output[:8000] or "(Aucune sortie)")
        )

    except PermissionError as error:
        return f"Commande refusée : {error}"
    except subprocess.TimeoutExpired:
        return "Erreur : délai maximal dépassé."
    except Exception as error:
        return f"Erreur terminal : {type(error).__name__}: {error}"
