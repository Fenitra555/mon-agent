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

### Audit transversal initial — Compléments

#### Orchestrateur
- La limite MAX_HISTORY_MESSAGES n'est pas appliquée.
- Les tool calls sont associés à leurs identifiants.
- Les arguments JSON sont décodés, sans validation
  complète des paramètres par l'exécuteur.
- La limite porte sur les cycles, pas sur le nombre total
  d'appels d'outils.
- Les réponses vides doivent être mieux contrôlées.
- Le rollback de l'historique n'annule pas les effets
  déjà produits par les outils.

#### ProviderManager
- Le fallback parcourt les modèles puis les fournisseurs.
- Toutes les exceptions déclenchent actuellement une nouvelle
  tentative, sans distinction suffisante.
- Les capacités de tool calling des modèles ne sont pas
  explicitement vérifiées.
- Les quatre catégories de tâches utilisent le même ordre.
- Les réponses sans choix sont rejetées.

#### Gestion des outils
- Trois outils sont déclarés : run_terminal, read_file
  et write_file.
- Le gestionnaire central ne valide pas intégralement
  les arguments reçus.
- Les permissions ne sont pas centralisées dans un Policy Engine.
- Le filesystem limite les opérations au projet et protège
  certains noms de fichiers sensibles.
- Les écritures ne disposent pas encore de sauvegarde automatique.
- Le terminal utilise shell=False, une liste autorisée,
  une confirmation et un délai maximal.
- La limitation de sortie intervient après la capture
  complète des sorties du processus.
- La liste des commandes ne suffit pas à garantir
  l'isolation des opérations.

#### Interface CLI
- L'injection des outils et des providers est présente.
- Les commandes /help, /status, /test, /clear et /task
  sont implémentées.
- /test annonce cinq API alors que trois providers
  sont configurés.
- Certaines erreurs internes sont affichées directement.
- Les interruptions clavier sont gérées, mais ne peuvent
  pas annuler les effets déjà produits par un outil.

#### Conclusion de l'audit initial
Les composants principaux existent, mais les contrats
entre orchestration, providers et outils doivent être
renforcés avant l'extension des fonctionnalités.

Aucune correction de code n'est incluse dans cet audit.
Les constats doivent être confirmés par des tests ciblés
avant toute modification.

#### Règle documentaire
Chaque correction doit être accompagnée de :
- Tests avant et après correction.
- Résultats observés.
- Mise à jour de WORKLOG.md.
- Mise à jour de PROJECT_STATE.md si l'état du projet change.
- Commit Git après validation.


### Test ciblé ORC — Limite globale des outils

- Test : test_multiple_tool_calls_per_round.
- Limite configurée : MAX_TOOL_ROUNDS = 10.
- Appels demandés par cycle : 3.
- Appels réellement exécutés : 30.
- Résultat : échec du test (30 > 10).
- Défaut confirmé : la limite porte sur les cycles,
  pas sur le nombre total d'appels individuels.
- Aucune correction du code source appliquée.


### Test ciblé ORC — Limite de l'historique

- Test : test_history_limit.
- Limite configurée : MAX_HISTORY_MESSAGES = 40.
- Messages conservés après 45 échanges simulés : 91.
- Résultat : échec du test (91 > 40).
- Défaut confirmé : la limite de l'historique n'est
  pas appliquée par l'orchestrateur.
- Aucune correction du code source appliquée.

## 13 décembre 2026 : finalisation 0.1

- Limites d'appels d'outils et d'historique corrigées.
- Terminal en liste blanche, chemins protégés, aperçu avant écriture.
- Modèles mis à jour (gemini-3.8-flash retiré : délai dépassé).
- Clés API : nouveaux fournisseurs pris en compte, saut sur erreur 401.
- Skills facultatifs branchés.
- Journaux nettoyés.
- Espace de travail séparé, clés retirées des commandes et masquées.
- 43 tests réussis, pip-audit sans alerte.

## 13 décembre 2026 : workspace par défaut

- Racine de travail modifiée : ~/mon-agent-workspace -> ~/projects.
- Vérification : ROOT_DIR correspond à /home/user/projects.
- Vérification : accès à la racine et résolution des trois sous-dossiers.
- Aucun contenu du dossier projects modifié ou supprimé.
- Protections des chemins conservées.

## 13 décembre 2026 : documentation de l'architecture multi-LLM

- Création de docs/MULTI_LLM_ORCHESTRATION.md.
- Document de conception version 1.0.
- Description de l'architecture cible et des composants proposés.
- Définition des critères de sélection des fournisseurs.
- Documentation du routage par capacités et de la décomposition des tâches.
- Définition des benchmarks internes et de la validation multi-modèles.
- Documentation des budgets, quotas, garde-fous et mécanismes de sécurité.
- Présentation d'une feuille de route en huit phases.
- Mise à jour de PROJECT_STATE.md.
- Aucun code applicatif modifié.
- Aucun fournisseur supplémentaire intégré.
- Développement de l'architecture cible non commencé.
