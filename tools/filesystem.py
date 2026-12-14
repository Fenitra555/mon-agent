import difflib
import logging
import shutil
from datetime import datetime

from tools.console import confirm
from tools.policy import AGENT_DIR, ROOT_DIR, resolve_safe_path

logger = logging.getLogger("MonAgent.Actions")
BACKUP_DIR = AGENT_DIR / "backups"  # hors de portée des outils


def backup(target):
    """Copie l'ancienne version avant de l'écraser."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    copy = BACKUP_DIR / ROOT_DIR.name / stamp / target.relative_to(ROOT_DIR)
    copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target, copy)
    logger.info("Sauvegarde : %s", copy)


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
        ended = before.endswith("\n")
        if before and ended != content.endswith("\n"):
            print("[!] Saut de ligne final",
                  "supprimé" if ended else "ajouté")

        if not confirm("Autoriser cette écriture ? (o/N) "):
            return "Écriture refusée par l'utilisateur."

        if target.exists():
            backup(target)  # si elle échoue, rien n'est écrit

        target.write_text(content, encoding="utf-8")
        logger.info("Écriture : %s", target)
        return "Succès : fichier écrit."

    except Exception as error:
        return f"Erreur d'écriture : {error}"
