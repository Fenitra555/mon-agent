# MonAgent - Journal de développement

## Version cible
MVP v0.1

## Objectif
Construire un agent de développement logiciel multi-LLM,
modulaire, contrôlé, testable et documenté.

## Décisions d'architecture
- Conserver les modules existants et les consolider.
- Séparer providers, skills, tools, orchestration et politiques.
- Utiliser une validation humaine pour les opérations sensibles.
- Ne jamais laisser un LLM modifier seul ses permissions.
- Toute évolution doit être testée et documentée.
- Les nouvelles compétences nécessitent une validation humaine.

## Journal des étapes

### Phase 1 - Audit et stabilisation

#### Environnement
- Python : 3.13.5
- pip : 26.3.1
- OpenAI SDK : 3.68.0
- python-dotenv : 1.2.4
- requirements.txt créé.
- pip check : aucune dépendance cassée.
- Imports du projet : validés.

#### Modules audités
- agent.py
- config.py
- core/provider_manager.py
- core/orchestrator.py
- core/skill_manager.py
- core/capability_router.py
- tools/filesystem.py
- tools/terminal.py
- tools/tool_manager.py

#### Constats
- MAX_HISTORY_MESSAGES est déclaré mais non appliqué.
- Le Policy Engine n'existe pas encore.
- L'orchestrateur exécute directement les outils.
- Le routage des fournisseurs est statique.
- L'exécution terminal nécessite un contrôle renforcé.
- Les écritures de fichiers nécessitent une stratégie de sauvegarde.
- Aucun dépôt Git ni tests automatisés n'existait au début de l'audit.

#### Skills
- python-developer
- rust-developer
- web-developer
- software-engineering
- security-engineering

#### Tests
- Tests SkillManager et CapabilityRouter créés.
- Première exécution : 16 réussis, 1 échec.
- Échec identifié : fixture du test de sécurité ne contenait
  pas les tags français utilisés dans sa demande.
- Fixture corrigée.
- Nouvelle exécution : 17 tests réussis sur 17.
- SkillManager : 8/8 tests réussis.
- CapabilityRouter : 9/9 tests réussis.
- Phase de validation des tests fondamentaux réussie.

## Règle de progression
Une phase n'est considérée comme terminée qu'après :
1. Implémentation.
2. Tests automatisés.
3. Analyse des résultats.
4. Documentation.
5. Validation et versionnement Git.
