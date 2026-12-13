"""Skills facultatifs : ajoutés au contexte seulement s'ils sont utiles."""
import logging

from core.capability_router import CapabilityRouter
from core.skill_manager import SkillManager

logger = logging.getLogger("MonAgent.Skills")
MAX_CHARS = 10_000  # pour ménager les quotas des fournisseurs


def load_skills(query, skills_dir=None):
    """Retourne (noms, texte). Ne fait jamais échouer l'agent."""
    names, blocks, size = [], [], 0
    try:
        # Relu à chaque demande : ajout ou retrait sans redémarrer.
        manager = SkillManager(skills_dir)
        route = CapabilityRouter(manager).route_many(query, top_k=2)

        for name in route["selected"]:
            try:
                text = manager.load_skill(name)["instructions"]
            except Exception as error:
                logger.warning("Skill ignoré (%s) : %s", name, error)
                continue
            if size + len(text) > MAX_CHARS:
                logger.warning("Skill trop long, ignoré : %s", name)
                continue
            names.append(name)
            blocks.append(f"## Skill : {name}\n{text}")
            size += len(text)
    except Exception:
        logger.exception("Skills indisponibles")

    return names, "\n\n".join(blocks)
