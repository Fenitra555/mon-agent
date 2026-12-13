# MonAgent — État de référence du projet

Dernière mise à jour : 13 décembre 2026
Version cible : MVP v0.1
Branche Git : master

## 1. Vision du projet

MonAgent est un agent de développement logiciel multi-LLM.
Il doit pouvoir comprendre une demande, sélectionner plusieurs
compétences, planifier le travail et utiliser des outils contrôlés.

Objectifs :
- Fiabilité et modularité.
- Compatibilité Python, Rust et développement Web.
- Utilisation de plusieurs fournisseurs LLM.
- Exécution contrôlée des commandes et opérations fichiers.
- Tests automatisés et documentation.
- Sécurité logicielle défensive.
- Auto-amélioration avec validation humaine obligatoire.

## 2. Environnement technique

- Système : Debian 13 PRoot sous Termux / Android.
- Python : 3.13.5.
- pip : 26.3.1.
- OpenAI SDK : 3.68.0.
- python-dotenv : 1.2.4.
- Tests : unittest (bibliothèque standard).
- Gestion de versions : Git.

Dépendances directes dans requirements.txt :
- openai==3.68.0
- python-dotenv==1.2.4

Derniers contrôles connus :
- pip check : aucune dépendance cassée.
- Imports du projet : réussis.
- 17 tests automatisés réussis sur 17.

## 3. Fournisseurs LLM

Fournisseurs configurés :
- Groq.
- Gemini.
- Cloudflare Workers AI.

Tests de connexion antérieurs :
- Groq : HTTP 200.
- Gemini : HTTP 200.
- Cloudflare : HTTP 200.

Les connexions individuelles ont été vérifiées.
Le fonctionnement complet du fallback en conversation réelle
reste à valider.

Fournisseurs retirés :
- GitHub Models : service retiré.
- NVIDIA NIM : réponse 410 Gone.

Les identifiants API sont stockés dans .env.
Ce fichier ne doit jamais être affiché, versionné ou transmis.

## 4. Architecture réelle actuelle

### Racine
- agent.py : interface CLI.
- config.py : configuration générale et providers.
- requirements.txt : dépendances.

### core/
- orchestrator.py : orchestration des échanges et outils.
- provider_manager.py : gestion des fournisseurs LLM.
- skill_manager.py : découverte, validation et chargement des skills.
- capability_router.py : routage lexical des compétences.

### providers/
- __init__.py : package existant.
- Adaptateurs individuels à consolider si nécessaire.

### skills/
- python-developer/
- rust-developer/
- web-developer/
- software-engineering/
- security-engineering/

Les skills sont des fichiers d'instructions, pas des programmes
exécutables.

### tools/
- filesystem.py : opérations sur les fichiers.
- terminal.py : exécution contrôlée de commandes.
- tool_manager.py : déclaration et distribution des outils.

### tests/
- test_skill_manager.py
- test_capability_router.py

### docs/
- WORKLOG.md : journal de développement.
- TESTING.md : documentation des tests.
- PROJECT_STATE.md : document central de continuité.

### Autres dossiers
- backups/ : sauvegardes locales.
- logs/ : journaux.
- .git/ : historique Git.

## 5. État des fonctionnalités

| Fonctionnalité | État |
|---|---|
| Configuration multi-LLM | Présente |
| Connexions individuelles aux providers | Testées |
| Fallback multi-provider | À valider |
| SkillManager | Présent et testé |
| CapabilityRouter | Présent et testé |
| Routage multi-skills | Partiellement intégré |
| Orchestrateur | Présent, à stabiliser |
| Historique conversationnel | Présent, limites à corriger |
| Lecture de fichiers | Présente |
| Écriture de fichiers | Présente, protections à renforcer |
| Terminal contrôlé | Présent, restrictions à renforcer |
| Policy Engine indépendant | À construire |
| Execution Engine indépendant | À construire |
| Tests automatisés | 17 tests réussis |
| Audit de dépendances et CVE | À intégrer |
| Apprentissage contrôlé | À construire |

## 6. Résultats des tests

Commande générale :

    python -m unittest discover -s tests -v

Dernier résultat validé :
- SkillManager : 8/8.
- CapabilityRouter : 9/9.
- Total : 17/17.
- Aucun échec après correction de la fixture de sécurité.

Ne pas refaire ces tests sans raison technique.
Les nouveaux tests doivent couvrir les nouvelles fonctionnalités
et les régressions potentielles.

## 7. Constats techniques et risques ouverts

### Orchestrateur
- MAX_HISTORY_MESSAGES est déclaré mais son application
  effective reste à vérifier.
- Les appels d'outils sont exécutés directement.
- La gestion des identifiants de tool calls doit être testée.
- La gestion des réponses vides et des arguments invalides
  doit être testée.
- La limite des appels d'outils doit être examinée.
- Le rollback de l'historique doit être vérifié.

### ProviderManager
- Le routage des providers est actuellement statique.
- Les catégories de tâches utilisent le même ordre de providers.
- Les capacités spécifiques des modèles doivent être documentées.
- Le fallback et les erreurs non récupérables doivent être testés.

### Sécurité des outils
- Une politique de permissions indépendante est nécessaire.
- La confirmation humaine ne constitue pas à elle seule
  une sandbox.
- Les limites d'exécution, de sortie et de durée du terminal
  doivent être renforcées.
- Les écritures doivent disposer d'une stratégie de sauvegarde.
- Les chemins et liens symboliques doivent être contrôlés.

### Interface CLI
- La commande /test annonce actuellement cinq API alors que
  trois fournisseurs sont configurés.
- Les erreurs affichées doivent éviter toute divulgation sensible.

## 8. Architecture cible du MVP

Responsabilités à séparer :

- Orchestrator : compréhension et coordination.
- Capability Router : sélection de plusieurs skills.
- Provider Manager : sélection des modèles et fallback.
- Policy Engine : permissions et validations.
- Execution Engine : exécution contrôlée des outils.
- Learning Manager : propositions d'amélioration.
- History Manager : gestion du contexte et de l'historique.

Cette architecture est une cible. Elle ne doit pas être considérée
comme déjà implémentée.

## 9. Feuille de route

### Phase 1 — Audit et stabilisation
- Audit des modules existants.
- Tests du flux orchestrateur.
- Validation du fallback.
- Vérification de l'historique.
- Correction des problèmes identifiés.
- Documentation et validation Git.

### Phase 2 — Consolidation du cœur
- Stabilisation de l'orchestrateur.
- Intégration réelle du routage multi-skills.
- Gestion robuste des providers.
- Gestion de l'historique.
- Gestion cohérente des erreurs.

### Phase 3 — Exécution contrôlée
- Policy Engine.
- Execution Engine.
- Permissions explicites.
- Confirmation humaine.
- Journalisation et sauvegardes.
- Tests de sécurité des outils.

### Phase 4 — Atelier de développement
- Workflows Python et frameworks.
- Workflows Rust et Cargo.
- Workflows Web et TypeScript.
- Architecture, refactoring, documentation et tests.

### Phase 5 — Sécurité logicielle
- Analyse statique.
- Audit de dépendances.
- Vérification des CVE et avis de sécurité.
- Analyse défensive du code local ou autorisé.

### Phase 6 — Auto-amélioration
- Détection des lacunes.
- Propositions de nouveaux skills.
- Validation et tests.
- Approbation humaine.
- Versionnement et rollback.

## 10. Règles de développement

1. Conserver les modules existants et les consolider.
2. Ne pas modifier plusieurs composants simultanément sans audit.
3. Procéder par étapes courtes et vérifiables.
4. Exécuter les tests adaptés après chaque modification.
5. Documenter les décisions et résultats.
6. Faire un commit Git après chaque étape validée.
7. Ne jamais exposer les secrets.
8. Ne jamais laisser un LLM modifier seul ses permissions.
9. Toute amélioration de skill nécessite une validation humaine.
10. Limiter les audits de sécurité aux environnements locaux
    ou explicitement autorisés.

## 11. État Git

Branche : master

Commits de référence :
- 19975e2 docs: record successful baseline tests
- 917d2f9 chore: establish MonAgent MVP baseline

Dernier état connu : working tree propre.

## 12. Point de reprise exact

Phase actuelle : Phase 1 — Audit et stabilisation.

Prochaine tâche :
Auditer en détail core/orchestrator.py, sans le modifier.

Examiner :
- Format des messages envoyés aux modèles.
- Identifiants des tool calls et réponses de rôle tool.
- Gestion des erreurs et réponses vides.
- Arguments JSON invalides.
- Limites des appels d'outils.
- Application de MAX_HISTORY_MESSAGES.
- Cohérence du rollback de l'historique.

Après cet audit :
1. Identifier les défauts confirmés.
2. Définir les tests nécessaires.
3. Corriger un problème à la fois.
4. Valider les tests.
5. Documenter et committer.

Ne pas passer à la phase 2 avant validation de la phase 1.

## 13. Compléments de l'audit transversal initial

Les principaux modules ont été inspectés en lecture seule.

### Orchestrateur
- Historique non limité par MAX_HISTORY_MESSAGES.
- Validation des arguments d'outils à renforcer.
- Limite des cycles distincte d'une limite globale d'appels.
- Réponses vides à traiter explicitement.
- Rollback mémoire sans annulation des effets externes.

### Providers
- Fallback présent, mais toutes les exceptions sont traitées
  comme potentiellement récupérables.
- Capacités des modèles non déclarées explicitement.
- Routage identique pour toutes les catégories de tâches.
- Tests de fallback et de tool calling encore nécessaires.

### Outils
- Trois outils : run_terminal, read_file, write_file.
- Policy Engine indépendant absent.
- Sauvegardes automatiques des écritures absentes.
- Terminal contrôlé mais non isolé.
- Limitation de sortie effectuée après capture du processus.

### CLI
- Injection des outils fonctionnelle.
- Commandes principales présentes.
- Documentation de /test incohérente avec les trois providers.
- Affichage de certaines erreurs internes à améliorer.

### Prochaine étape
tablir et exécuter les tests ciblés de l'orchestrateur
et du ProviderManager avant de commencer les corrections.

Aucune correction de code issue de cet audit n'a encore
té appliquée.
