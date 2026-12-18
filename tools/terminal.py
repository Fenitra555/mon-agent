import logging
import os
import shlex
import subprocess
import sys
import tempfile

from tools.console import confirm
from tools.policy import ROOT_DIR, check_command

logger = logging.getLogger("MonAgent.Actions")

MAX_OUTPUT_BYTES = 100_000
MAX_OUTPUT_CHARS = 8_000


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

        with tempfile.TemporaryFile(mode="w+b") as output:
            result = subprocess.run(
                args, check=False, cwd=ROOT_DIR,
                stdout=output, stderr=subprocess.STDOUT,
                timeout=60, stdin=subprocess.DEVNULL, env=env,
            )
            output.seek(0)
            data = output.read(MAX_OUTPUT_BYTES)
            truncated = bool(output.read(1))

        text = data.decode("utf-8", errors="replace")
        notices = []
        if truncated:
            notices.append(
                f"[... sortie tronquée à {MAX_OUTPUT_BYTES} octets ...]"
            )
        if len(text) > MAX_OUTPUT_CHARS:
            text = text[:MAX_OUTPUT_CHARS]
            notices.append(
                f"[... affichage limité à {MAX_OUTPUT_CHARS} caractères ...]"
            )
        if notices:
            text = text + "\n" + "\n".join(notices)

        return (
            f"Code de sortie : {result.returncode}\n"
            + (text or "(Aucune sortie)")
        )

    except PermissionError as error:
        logger.info("Refus politique : %r (%s)", command, error)
        return f"Commande refusée : {error}"
    except subprocess.TimeoutExpired:
        return "Erreur : délai maximal dépassé."
    except Exception as error:
        return f"Erreur terminal : {type(error).__name__}: {error}"
