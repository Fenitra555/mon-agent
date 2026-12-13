# MonAgent : état du projet (13 décembre 2026)

## Version 0.1

- agent.py : CLI. config.py : réglages et fournisseurs.
- core/ : orchestrator, provider_manager, skill_manager,
  capability_router, skill_context.
- tools/ : tool_manager, filesystem, terminal.
- Workspace par défaut : ~/projects. MONAGENT_WORKSPACE permet de le remplacer.
- Limites : 10 cycles et 10 appels d'outils, 40 messages d'historique.
- Fournisseurs : Groq, Gemini, Cloudflare (testés le 13/12/2026).
- 43 tests réussis. pip-audit : aucune vulnérabilité connue.

## Pour la 0.2

- Policy Engine et Execution Engine séparés.
- Isolation réelle de l'exécution du code.
- Sauvegarde avant écriture, limite de sortie pendant la capture.
- Fallback : distinguer davantage les erreurs (seul 401 est traité).
- Routage par tâche (identique aujourd'hui) et detect_task trop
  approximatif (« rapidement » contient « api »).
- Second modèle Gemini.

## Règles

Une étape à la fois, tests, documentation, commit. Aucun secret versionné.
Le LLM ne modifie pas seul ses permissions.

## Architecture cible multi-LLM

- Document de référence : MULTI_LLM_ORCHESTRATION.md (version 1.0).
- Statut : proposition architecturale validée, développement non commencé.
- Objectif : faire évoluer MonAgent vers un orchestrateur multi-LLM.
- Routage futur par sous-tâche selon les capacités mesurées des modèles.
- Décomposition des demandes, gestion des dépendances et parallélisation.
- Validation indépendante et consolidation des résultats.
- Sélection progressive de fournisseurs selon les critères documentés.
- Policy Engine et Execution Engine prévus pour renforcer les garde-fous.
- Benchmark interne prévu avant le routage automatique avancé.
- La feuille de route comporte huit phases, de l'audit initial à l'amélioration contrôlée.
