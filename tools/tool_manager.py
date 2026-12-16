import logging
import os

from tools.filesystem import (
    list_backups,
    read_file,
    restore_file,
    write_file,
)
from tools.terminal import run_terminal


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_terminal",
            "description": (
                "Exécute une commande dans le projet. Permis : pwd, ls (-lah), "
                "cat, head, tail, grep (sans -r), find (-name, -type, "
                "-maxdepth), wc, mkdir, touch, git status|diff|log, "
                "python -m unittest (seulement si l'utilisateur l'a activé). Pas de ls -R : find . -maxdepth 2. "
                "Une confirmation utilisateur est obligatoire."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "Commande à exécuter."
                    }
                },
                "required": ["command"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Lit un fichier texte situé dans le projet. "
                "Les fichiers contenant des secrets sont protégés."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin relatif du fichier."
                    }
                },
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": (
                "Écrit un fichier texte dans le projet après confirmation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin relatif du fichier."
                    },
                    "content": {
                        "type": "string",
                        "description": "Contenu complet du fichier."
                    },
                },
                "required": ["path", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_backups",
            "description": (
                "Liste les sauvegardes disponibles pour un fichier "
                "du projet. Retourne les identifiants de sauvegarde."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin relatif du fichier."
                    }
                },
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "restore_file",
            "description": (
                "Restaure un fichier depuis une sauvegarde après "
                "confirmation. Sans identifiant, restaure la plus récente."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin relatif du fichier."
                    },
                    "stamp": {
                        "type": "string",
                        "description": "Identifiant de sauvegarde (optionnel)."
                    },
                },
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
]


logger = logging.getLogger("MonAgent.Actions")


def execute_tool(name, args):
    """Exécute l'outil puis masque les clés avant envoi au modèle."""
    # La cible est tracée, jamais le contenu lu ou écrit.
    target = args.get("path") or args.get("command") or ""
    logger.info("Outil %s : %r", name, target)
    result = str(_dispatch(name, args))
    for key, value in os.environ.items():
        if (key.endswith(("_API_KEY", "_TOKEN", "_ACCOUNT_ID"))
                and len(value) >= 8):
            result = result.replace(value, "[MASQUÉ]")
    return result


def _dispatch(name, args):
    """Point d'entrée unique pour tous les outils."""

    if name == "list_backups":
        return list_backups(args.get("path", ""))

    if name == "restore_file":
        return restore_file(args.get("path", ""), args.get("stamp"))

    if name == "run_terminal":
        return run_terminal(args.get("command", ""))

    if name == "read_file":
        return read_file(args.get("path", ""))

    if name == "write_file":
        return write_file(
            args.get("path", ""),
            args.get("content", ""),
        )

    return f"Erreur : outil inconnu ({name})."
