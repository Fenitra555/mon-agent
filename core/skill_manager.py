"""Dynamic skill discovery, validation and loading for MonAgent."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

logger = logging.getLogger("MonAgent.Skills")

SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MAX_SKILL_SIZE = 64 * 1024

REQUIRED_FIELDS = ("name", "description", "version")


class SkillError(Exception):
    """Base exception for skill management errors."""


class SkillNotFoundError(SkillError):
    """Raised when a skill does not exist or is unavailable."""


class SkillManager:
    """Discover, validate, load and manage local skills."""

    def __init__(self, skills_dir: str | Path | None = None):
        if skills_dir is None:
            skills_dir = Path(__file__).resolve().parent.parent / "skills"

        self.skills_dir = Path(skills_dir).expanduser().resolve()
        self._skills: dict[str, dict[str, Any]] = {}
        self._invalid_skills: dict[str, str] = {}
        self._disabled: set[str] = set()

        self.discover_skills()

    def _safe_skill_path(self, name: str) -> Path:
        if not isinstance(name, str) or not SKILL_NAME_PATTERN.fullmatch(name):
            raise SkillError(f"Nom de skill invalide : {name!r}")

        path = self.skills_dir / name

        if path.is_symlink():
            raise SkillError("Les liens symboliques ne sont pas autorisés.")

        resolved = path.resolve()

        if resolved.parent != self.skills_dir:
            raise SkillError("Chemin de skill hors du répertoire autorisé.")

        if not resolved.is_dir():
            raise SkillNotFoundError(f"Skill introuvable : {name}")

        return resolved

    def _parse_skill_file(self, path: Path) -> dict[str, Any]:
        if path.is_symlink():
            raise SkillError("SKILL.md ne peut pas être un lien symbolique.")

        resolved = path.resolve()

        if resolved.parent != path.parent.resolve():
            raise SkillError("Fichier situé hors du dossier du skill.")

        if not resolved.is_file():
            raise SkillError("Fichier SKILL.md absent.")

        if resolved.stat().st_size > MAX_SKILL_SIZE:
            raise SkillError(
                f"SKILL.md dépasse la limite de {MAX_SKILL_SIZE} octets."
            )

        content = resolved.read_text(encoding="utf-8")
        lines = content.splitlines()

        if not lines or lines[0].strip() != "---":
            raise SkillError("Frontmatter YAML absent ou mal délimité.")

        closing_index = None

        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                closing_index = index
                break

        if closing_index is None:
            raise SkillError("Fin du frontmatter introuvable.")

        metadata: dict[str, str] = {}

        for line in lines[1:closing_index]:
            if not line.strip() or line.lstrip().startswith("#"):
                continue

            if ":" not in line:
                raise SkillError(f"Métadonnée invalide : {line!r}")

            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()

            if not re.fullmatch(r"[a-z][a-z0-9_-]*", key):
                raise SkillError(f"Clé de métadonnée invalide : {key!r}")

            if key in metadata:
                raise SkillError(f"Métadonnée dupliquée : {key}")

            metadata[key] = value

        for field in REQUIRED_FIELDS:
            if not metadata.get(field, "").strip():
                raise SkillError(f"Métadonnée obligatoire absente : {field}")

        instructions = "\n".join(lines[closing_index + 1:]).strip()

        if not instructions:
            raise SkillError("Le contenu du skill est vide.")

        tags = [
            tag.strip()
            for tag in metadata.get("tags", "").split(",")
            if tag.strip()
        ]

        return {
            "name": metadata["name"].strip(),
            "description": metadata["description"].strip(),
            "version": metadata["version"].strip(),
            "tags": tags,
            "instructions": instructions,
        }

    def validate_skill(self, name: str) -> dict[str, Any]:
        """Validate one skill without loading it into the active catalog."""
        try:
            directory = self._safe_skill_path(name)
            data = self._parse_skill_file(directory / "SKILL.md")

            if data["name"] != name:
                raise SkillError(
                    "Le nom déclaré dans SKILL.md ne correspond pas au dossier."
                )

            return {
                "valid": True,
                "name": name,
                "metadata": {
                    key: value
                    for key, value in data.items()
                    if key != "instructions"
                },
                "error": None,
            }

        except (SkillError, OSError, UnicodeError) as exc:
            return {
                "valid": False,
                "name": name,
                "metadata": None,
                "error": str(exc),
            }

    def discover_skills(self) -> list[dict[str, Any]]:
        """Discover direct child directories containing valid skills."""
        self._skills.clear()
        self._invalid_skills.clear()

        if not self.skills_dir.exists():
            logger.warning("Répertoire de skills absent : %s", self.skills_dir)
            return []

        if not self.skills_dir.is_dir():
            logger.error("Le chemin des skills n'est pas un répertoire.")
            return []

        try:
            entries = sorted(self.skills_dir.iterdir(), key=lambda p: p.name)
        except OSError as exc:
            logger.error("Impossible de parcourir les skills : %s", exc)
            return []

        for directory in entries:
            name = directory.name

            if name.startswith(".") or not directory.is_dir():
                continue

            try:
                if directory.is_symlink():
                    raise SkillError("Répertoire symbolique non autorisé.")

                if not SKILL_NAME_PATTERN.fullmatch(name):
                    raise SkillError("Nom de dossier non conforme.")

                safe_directory = self._safe_skill_path(name)
                data = self._parse_skill_file(
                    safe_directory / "SKILL.md"
                )

                if data["name"] != name:
                    raise SkillError(
                        "Le nom déclaré ne correspond pas au dossier."
                    )

                self._skills[name] = {
                    key: value
                    for key, value in data.items()
                    if key != "instructions"
                }

            except (SkillError, OSError, UnicodeError) as exc:
                self._invalid_skills[name] = str(exc)
                logger.warning("Skill ignoré (%s) : %s", name, exc)

        logger.info(
            "Découverte terminée : %d valide(s), %d invalide(s).",
            len(self._skills),
            len(self._invalid_skills),
        )

        return self.get_skill_catalog()

    def get_skill_catalog(self) -> list[dict[str, Any]]:
        """Return metadata only, never the full instruction contents."""
        catalog = []

        for name, metadata in sorted(self._skills.items()):
            item = dict(metadata)
            item["enabled"] = name not in self._disabled
            catalog.append(item)

        return catalog

    def get_invalid_skills(self) -> dict[str, str]:
        """Return discovered skills that failed validation."""
        return dict(self._invalid_skills)

    def load_skill(self, name: str) -> dict[str, Any]:
        """Load full instructions for one valid and enabled skill."""
        if name in self._disabled:
            raise SkillError(f"Le skill '{name}' est désactivé.")

        if name not in self._skills:
            raise SkillNotFoundError(f"Skill indisponible : {name}")

        directory = self._safe_skill_path(name)
        data = self._parse_skill_file(directory / "SKILL.md")

        if data["name"] != name:
            raise SkillError("Le nom du skill a changé depuis sa découverte.")

        return data

    def disable_skill(self, name: str) -> bool:
        """Disable a discovered skill in memory."""
        if name not in self._skills:
            raise SkillNotFoundError(f"Skill inconnu : {name}")

        self._disabled.add(name)
        return True

    def enable_skill(self, name: str) -> bool:
        """Enable a discovered skill in memory."""
        if name not in self._skills:
            raise SkillNotFoundError(f"Skill inconnu : {name}")

        self._disabled.discard(name)
        return True

    def is_enabled(self, name: str) -> bool:
        return name in self._skills and name not in self._disabled
