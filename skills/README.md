# MonAgent Skills

Ce répertoire contient les compétences spécialisées
que MonAgent peut charger dynamiquement.

## Structure

Chaque compétence possède son propre dossier :

skills/
 nom-du-skill/
    └── SKILL.md

## Convention SKILL.md

Chaque fichier commence par des métadonnées :

---
name: identifiant-du-skill
description: Description de la compétence
version: 1.0.0
tags: tag1, tag2, tag3
---

Le reste du fichier contient les instructions du skill.

## Principes

- Un skill représente une expertise.
- Un skill ne constitue pas un outil exécutable.
- Les outils restent gérés par tools/.
- Les instructions sont chargées uniquement lorsque
  la compétence est nécessaire.
- Les skills doivent respecter les permissions
  et les règles de sécurité de MonAgent.
