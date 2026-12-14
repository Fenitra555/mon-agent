# Architecture actuelle (0.1)

Ce document décrit uniquement ce qui existe. La cible est dans ROADMAP.md.

## Environnement

Debian 13 PRoot sur Android (Linux Installer), Python 3.13,
openai 3.68.0, python-dotenv 1.2.4, unittest, Git.

## Modules

| Module | Rôle |
|---|---|
| agent.py | Interface en ligne de commande |
| config.py | Réglages, fournisseurs, modèles |
| core/orchestrator.py | Dialogue, outils, historique |
| core/provider_manager.py | Fournisseurs et fallback |
| core/skill_manager.py | Découverte et validation des skills |
| core/capability_router.py | Choix lexical des skills |
| core/skill_context.py | Ajout des skills au contexte |
| tools/policy.py | Permissions : chemins et commandes |
| tools/filesystem.py | Lecture, écriture, sauvegarde |
| tools/terminal.py | Commandes en liste blanche |
| tools/tool_manager.py | Distribution des outils, masquage des clés |

## Déroulement d'une demande

1. Catégorie de tâche détectée par mots-clés.
2. Skills utiles ajoutés au message système (non conservés).
3. Appel du fournisseur, avec remplacement en cas d'échec.
4. Outils exécutés après contrôles et confirmations.
5. Historique réduit par tours entiers.

## Limites

10 cycles, 10 appels d'outils, 40 messages d'historique,
4096 tokens de réponse.

## Fournisseurs (vérifiés le 13/12/2026)

- Groq : gpt-oss-120b, gpt-oss-20b.
- Gemini : gemini-3.5-flash-lite.
- Cloudflare : glm-4.7-flash, llama-3.3-70b-instruct-fp8-fast.

Retirés : GitHub Models (service retiré), NVIDIA NIM (410 Gone).

## Faiblesses connues

- Policy Engine minimal (chemins et commandes).
- Terminal contrôlé mais non isolé.
- Sauvegardes sans nettoyage ni commande de restauration.
- Sortie des commandes limitée après capture.
- Même ordre de fournisseurs pour toutes les tâches.
- Fallback : seule l'erreur 401 a un traitement particulier.
- Détection de tâche approximative (« rapidement » contient « api »).
