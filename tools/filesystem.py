import difflib
import logging
import shutil
from datetime import datetime

from tools.console import confirm
from tools.policy import AGENT_DIR, ROOT_DIR, resolve_safe_path

logger = logging.getLogger("MonAgent.Actions")
BACKUP_DIR = AGENT_DIR / "backups"  # hors de portée des outils
MAX_BACKUPS_PER_PROJECT = 50
MAX_FILE_BYTES = 100_000


def _prune_project_backups(project_name: str) -> None:
    """Ne conserve que les MAX_BACKUPS_PER_PROJECT plus récentes."""
    project_dir = BACKUP_DIR / project_name
    if not project_dir.is_dir():
        return
    stamps = sorted(
        (p for p in project_dir.iterdir() if p.is_dir()),
        key=lambda p: p.name,
        reverse=True,
    )
    for old in stamps[MAX_BACKUPS_PER_PROJECT:]:
        shutil.rmtree(old, ignore_errors=True)
        logger.info("Ancienne sauvegarde supprimée : %s", old)


def backup(target):
    """Copie l'ancienne version avant de l'écraser."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    copy = BACKUP_DIR / ROOT_DIR.name / stamp / target.relative_to(ROOT_DIR)
    copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target, copy)
    _prune_project_backups(ROOT_DIR.name)
    logger.info("Sauvegarde : %s", copy)


def _available_backups(target):
    project_dir = BACKUP_DIR / ROOT_DIR.name
    if not project_dir.is_dir():
        return []
    rel = target.relative_to(ROOT_DIR)
    found = []
    for stamp_dir in sorted(project_dir.iterdir()):
        if not stamp_dir.is_dir():
            continue
        candidate = stamp_dir / rel
        if candidate.is_file():
            found.append(stamp_dir.name)
    return found


def list_backups(path):
    try:
        target = resolve_safe_path(path)
        found = _available_backups(target)
        if not found:
            return "Aucune sauvegarde pour ce fichier."
        return "\n".join(found)
    except Exception as error:
        return f"Erreur : {error}"


def restore_file(path, stamp=None):
    try:
        target = resolve_safe_path(path)
        if target.exists() and not target.is_file():
            return "Erreur : la cible n'est pas un fichier."

        found = _available_backups(target)
        if not found:
            return "Erreur : aucune sauvegarde disponible."

        if stamp is None:
            chosen = found[-1]
        elif stamp in found:
            chosen = stamp
        else:
            return f"Erreur : sauvegarde inconnue ({stamp})."

        source = (
            BACKUP_DIR / ROOT_DIR.name / chosen
            / target.relative_to(ROOT_DIR)
        )
        data = source.read_bytes()  # copie exacte, octet pour octet
        content = data.decode("utf-8", errors="replace")  # aperçu seulement

        if len(data) > MAX_FILE_BYTES:
            return "Erreur : sauvegarde trop volumineuse."

        before = (
            target.read_text(encoding="utf-8", errors="replace")
            if target.exists() else ""
        )
        print(f"\n[RESTAURATION] {target.relative_to(ROOT_DIR)} <- {chosen}")
        for line in difflib.unified_diff(
            before.splitlines(), content.splitlines(), lineterm=""
        ):
            print(repr(line)[1:-1])

        if not confirm("Autoriser cette restauration ? (o/N) "):
            return "Restauration refusée par l'utilisateur."

        if target.exists():
            backup(target)

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        logger.info("Restauration : %s depuis %s", target, chosen)
        return f"Succès : fichier restauré depuis {chosen}."

    except Exception as error:
        return f"Erreur de restauration : {error}"


def read_file(path):
    try:
        target = resolve_safe_path(path)

        if not target.is_file():
            return "Erreur : fichier introuvable ou invalide."

        if target.stat().st_size > MAX_FILE_BYTES:
            return "Erreur : fichier trop volumineux (100 Ko maximum)."

        return target.read_text(encoding="utf-8")

    except Exception as error:
        return f"Erreur de lecture : {error}"


def write_file(path, content):
    try:
        target = resolve_safe_path(path)

        if target.exists() and not target.is_file():
            return "Erreur : la cible n'est pas un fichier."

        if len(content.encode("utf-8")) > MAX_FILE_BYTES:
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
