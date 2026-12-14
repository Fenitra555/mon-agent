import logging
import os
import shlex
import subprocess
import sys

from tools.console import confirm
from tools.policy import ROOT_DIR, check_command

logger = logging.getLogger("MonAgent.Actions")


def run_terminal(command):
    try:
        args = shlex.split(command)
        if not args:
            return "Erreur : commande vide."

        check_command(args)

        logger.info("Commande proposée : %r", command)
        print(f"\n[TERMINAL] {command!r}")
        if not confirm("Autoriser cette commande ? (o/N) "):
            logger.info("Refus utilisateur : %r", command)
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
        logger.info("Refus politique : %r (%s)", command, error)
        return f"Commande refusée : {error}"
    except subprocess.TimeoutExpired:
        return "Erreur : délai maximal dépassé."
    except Exception as error:
        return f"Erreur terminal : {type(error).__name__}: {error}"
