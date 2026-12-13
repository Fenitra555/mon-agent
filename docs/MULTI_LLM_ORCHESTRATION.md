MonAgent — Architecture cible de l'orchestration multi-LLM

Document de conception — Version 1.0
Date : 13 décembre 2026
Statut : Proposition architecturale — À valider avant développement

---

1. Vision du projet

MonAgent a pour objectif de devenir un orchestrateur intelligent multi-LLM capable de coordonner plusieurs fournisseurs et modèles d'intelligence artificielle pour réaliser des tâches complexes de développement logiciel.

Il ne doit pas être un simple client permettant de sélectionner manuellement un modèle.

Son rôle sera de :

- Comprendre une demande complexe.
- La décomposer en sous-tâches indépendantes ou dépendantes.
- Identifier les compétences nécessaires.
- Sélectionner le modèle le plus adapté à chaque sous-tâche.
- Distribuer le travail entre plusieurs modèles.
- Contrôler les résultats.
- Réunir les contributions.
- Exécuter les opérations autorisées.
- Présenter un résultat final cohérent et vérifiable.

Le principe fondamental est :

Utiliser le modèle adapté à la tâche, et non systématiquement le modèle le plus puissant.

L'intelligence globale de MonAgent doit provenir de la coordination des modèles, de la qualité de ses outils et de ses mécanismes de validation.

2. Objectifs principaux

2.1 Orchestration multi-modèles

MonAgent devra pouvoir utiliser plusieurs modèles au cours d'une même demande.

Exemple :

Pour créer une application web avec une API Python, une interface TypeScript et une base de données :

1. Un modèle analyse la demande.
2. Un modèle planifie l'architecture.
3. Un modèle spécialisé développe l'API.
4. Un autre développe l'interface.
5. Un modèle économique génère les tests simples.
6. Un modèle spécialisé examine la sécurité.
7. Un modèle performant analyse les problèmes complexes.
8. L'orchestrateur consolide et vérifie les résultats.

Ces opérations pourront être parallélisées lorsque leurs dépendances le permettent.

2.2 Optimisation des ressources

Le système devra éviter de gaspiller les quotas des modèles les plus performants.

Les décisions de routage devront tenir compte de :

- La complexité de la tâche.
- La spécialisation du modèle.
- Les performances mesurées.
- Les quotas disponibles.
- La latence.
- La disponibilité du fournisseur.
- Les limites de contexte.
- Les conditions de gratuité ou de facturation.

Un modèle économique performant sur une tâche simple devra être préféré à un modèle plus coûteux lorsque la différence de qualité n'est pas significative.

2.3 Fiabilité

MonAgent devra savoir :

- Détecter les fournisseurs indisponibles.
- Réessayer de manière contrôlée.
- Utiliser un fournisseur alternatif.
- Détecter les réponses invalides.
- Éviter les boucles d'appels.
- Limiter les appels globaux et par sous-tâche.
- Conserver les résultats intermédiaires.
- Signaler les tâches inachevées.

Aucun résultat ne devra être présenté comme validé lorsqu'il ne l'a pas été.

3. Architecture fonctionnelle cible

L'architecture devra progressivement intégrer les composants suivants.

3.1 Orchestrator

Responsabilité : coordination générale.

Fonctions :

- Recevoir la demande utilisateur.
- Construire le plan d'exécution.
- Décomposer les tâches.
- Gérer les dépendances.
- Distribuer les sous-tâches.
- Suivre leur progression.
- Consolider les résultats.
- Produire la réponse finale.

L'orchestrateur ne doit pas être responsable de toutes les décisions techniques de routage ou de sécurité.

3.2 Capability Router

Responsabilité : identifier les compétences nécessaires.

Exemples :

- python-development
- rust-development
- web-development
- database-engineering
- security-engineering
- debugging
- testing
- documentation
- software-architecture

Il devra pouvoir identifier plusieurs compétences pour une même demande.

3.3 Model Router — Nouveau composant proposé

Fichier cible : "core/model_router.py"

Responsabilité : sélectionner le modèle adapté à chaque sous-tâche.

Critères :

- Compétences mesurées.
- Complexité.
- Qualité des résultats précédents.
- Disponibilité.
- Quotas.
- Latence.
- Limites de contexte.
- Coût.

Le Model Router devra retourner un choix explicable, et non une sélection arbitraire.

Il devra également pouvoir proposer un modèle de remplacement.

3.4 Provider Manager

Responsabilité : gestion des fournisseurs et de leurs modèles.

Fonctions :

- Connexion aux API.
- Authentification.
- Configuration des modèles.
- Gestion des erreurs.
- Vérification de disponibilité.
- Gestion des quotas lorsque les données sont disponibles.
- Normalisation des réponses.

Il faudra distinguer clairement :

- Le fournisseur.
- Le point d'accès API.
- Le modèle.
- La famille de modèles.
- Le niveau de performance.
- Les capacités réellement disponibles.

3.5 Skill Manager

Responsabilité : fournir les instructions et connaissances spécialisées.

Les skills ne doivent pas exécuter eux-mêmes des actions système.

Exemples :

- Python Developer.
- Rust Developer.
- Web Developer.
- Security Engineering.
- Software Engineering.

3.6 Policy Engine — Composant cible

Responsabilité : contrôle des permissions.

Il devra déterminer :

- Quelles actions sont autorisées.
- Quels fichiers sont accessibles.
- Quelles opérations nécessitent confirmation.
- Quelles actions doivent être refusées.
- Quels modèles peuvent demander certaines opérations.

Le LLM ne doit jamais pouvoir modifier ses propres permissions.

3.7 Execution Engine — Composant cible

Responsabilité : exécution contrôlée des opérations.

Il devra encadrer :

- Le terminal.
- Les opérations sur les fichiers.
- Les tests.
- Les outils de développement.
- Les processus de validation.

L'isolation réelle des processus devra être étudiée séparément. Une simple liste blanche de commandes ne constitue pas une isolation complète.

3.8 Learning Manager — Évolution future

Responsabilité : amélioration contrôlée des capacités de MonAgent.

Il pourra enregistrer :

- Les performances des modèles.
- Les erreurs récurrentes.
- Les résultats des benchmarks.
- Les stratégies de routage efficaces.
- Les préférences de configuration validées.

Toute modification de configuration ou de comportement devra rester contrôlée et réversible.

3.9 History Manager

Responsabilité : gestion du contexte et de l'historique.

Il devra permettre :

- De conserver le contexte utile.
- De limiter la consommation de tokens.
- De séparer les conversations des sous-tâches.
- De conserver les résultats intermédiaires.
- D'éviter de transmettre inutilement tout l'historique à chaque modèle.

4. Pool de fournisseurs LLM

4.1 Objectif

Faire évoluer le système actuel de trois fournisseurs opérationnels vers un pool cible de dix fournisseurs ou points d'accès API.

Fournisseurs actuellement intégrés :

- Groq.
- Google Gemini.
- Cloudflare Workers AI.

Candidats à évaluer :

- OpenRouter.
- Cohere.
- Z.ai.
- SenseNova.
- Autres fournisseurs répondant aux critères.

Cette liste est provisoire. Aucun candidat ne sera considéré comme validé avant vérification.

4.2 Critères obligatoires

Chaque fournisseur devra être évalué selon les critères suivants :

1. API accessible et documentée.
2. Offre gratuite réellement exploitable.
3. Absence de carte bancaire obligatoire pour le parcours gratuit retenu.
4. Quotas et limitations documentés.
5. Modèles encore disponibles.
6. Compatibilité technique avec MonAgent.
7. Performances suffisantes.
8. Conditions d'utilisation compatibles avec le projet.
9. Disponibilité raisonnablement prévisible.
10. Solution de remplacement en cas d'indisponibilité.

Une offre de crédits temporaires ne sera pas assimilée à une offre gratuite durable.

La disponibilité future ne peut jamais être garantie. Les fournisseurs devront donc être réévalués périodiquement.

4.3 Diversité des modèles

Le nombre de fournisseurs ne doit pas être confondu avec le nombre d'intelligences indépendantes.

MonAgent devra identifier :

- Les modèles provenant de familles différentes.
- Les modèles distribués par plusieurs fournisseurs.
- Les modèles utilisant une infrastructure commune.
- Les éventuelles dépendances entre fournisseurs.

L'objectif est de réduire les dépendances communes et de favoriser la diversité réelle.

5. Classification des modèles

Les modèles seront classés selon leurs capacités mesurées.

Tier 1 — Tâches simples

Exemples :

- Résumés courts.
- Documentation simple.
- Classification.
- Extraction d'informations.
- Génération de petits tests.
- Reformulation.

Tier 2 — Développement courant

Exemples :

- Fonctions Python.
- Composants web.
- Scripts.
- Tests unitaires.
- Corrections simples.
- Documentation technique.

Tier 3 — Raisonnement avancé

Exemples :

- Architecture logicielle.
- Débogage complexe.
- Analyse de dépendances.
- Refactorisation importante.
- Résolution de problèmes multi-étapes.

Tier 4 — Expertise et validation

Exemples :

- Revue indépendante de code.
- Analyse de sécurité approfondie.
- Validation architecturale.
- Arbitrage entre plusieurs solutions.
- Vérification de résultats complexes.

Les niveaux ne seront pas déterminés uniquement par la réputation des modèles. Ils devront être établis à partir des résultats des benchmarks MonAgent.

Un même modèle pourra appartenir à plusieurs catégories selon la tâche.

6. Décomposition et distribution des tâches

L'orchestrateur devra construire un plan avant de distribuer le travail.

Chaque sous-tâche devra posséder :

- Un identifiant.
- Une description.
- Une compétence requise.
- Des prérequis.
- Des entrées.
- Un résultat attendu.
- Un niveau de complexité.
- Un budget d'appels.
- Un modèle sélectionné.
- Un état d'exécution.
- Un résultat vérifiable.

Exemple de graphe de tâches

Demande : créer une application web sécurisée.

Tâches :

1. Analyse des exigences.
2. Définition de l'architecture.
3. Développement du backend Python.
4. Développement du frontend TypeScript.
5. Conception de la base de données.
6. Génération des tests.
7. Analyse de sécurité.
8. Intégration.
9. Validation finale.
10. Documentation.

Les tâches indépendantes pourront être exécutées en parallèle.

Les tâches dépendantes devront attendre les résultats nécessaires.

Le modèle chargé de la consolidation devra recevoir les résultats utiles, et non nécessairement l'intégralité des échanges précédents.

7. Benchmark interne

Aucun modèle ne sera sélectionné définitivement sans évaluation.

7.1 Domaines évalués

- Python et ses frameworks.
- Rust et son écosystème.
- HTML, CSS, JavaScript et TypeScript.
- Bases de données.
- Architecture logicielle.
- Débogage.
- Tests.
- Analyse de sécurité défensive.
- Raisonnement.
- Appels d'outils.

7.2 Indicateurs

Chaque modèle sera évalué sur :

- Exactitude.
- Respect des instructions.
- Qualité du code.
- Taux de réussite des tests.
- Capacité de raisonnement.
- Fiabilité des appels d'outils.
- Latence.
- Consommation de tokens.
- Résistance aux erreurs de contexte.

Les résultats devront être conservés pour permettre des comparaisons entre versions.

7.3 Évaluation réelle

Les benchmarks synthétiques ne suffisent pas.

MonAgent devra également utiliser des scénarios de développement représentatifs, avec des résultats attendus et des critères objectifs.

Les tests de sécurité seront réalisés exclusivement sur du code et des environnements autorisés.

8. Routage intelligent

Le routage devra suivre une logique de sélection multicritère.

Exemple :

- Une tâche documentaire simple : Tier 1.
- Une fonction Python classique : Tier 2.
- Une erreur complexe de concurrence Rust : Tier 3.
- Une revue architecturale importante : Tier 4.

Le modèle choisi devra être le moins coûteux en ressources parmi ceux qui satisfont le niveau de qualité attendu.

Le système devra également prévoir :

- Le changement de modèle si nécessaire.
- La détection d'un échec.
- Le recours à un second avis.
- La validation des résultats.
- L'arrêt des tentatives improductives.

Le routage ne doit pas multiplier les modèles pour des tâches simples sans bénéfice mesurable.

9. Validation et consolidation

Les réponses des modèles ne seront pas considérées automatiquement comme correctes.

Les mécanismes de validation devront inclure :

- Vérification du format des réponses.
- Tests automatisés.
- Analyse des modifications.
- Vérification des dépendances.
- Comparaison avec les exigences initiales.
- Revue indépendante lorsque nécessaire.

Pour le code, les résultats des tests devront avoir priorité sur les affirmations du modèle.

L'orchestrateur devra distinguer :

- Travail proposé.
- Travail exécuté.
- Travail testé.
- Travail validé.

10. Gestion des ressources et des quotas

Le système devra suivre les ressources consommées par fournisseur et par modèle.

Les informations utiles comprennent :

- Requêtes effectuées.
- Tokens consommés.
- Limites connues.
- Erreurs de quota.
- Temps de réponse.
- Disponibilité.

Des limites devront exister à plusieurs niveaux :

- Par appel.
- Par sous-tâche.
- Par demande utilisateur.
- Par fournisseur.
- Pour l'ensemble de l'orchestration.

Un budget global empêchera une décomposition excessive ou une boucle de consultation entre modèles.

11. Sécurité

La sécurité est une exigence transversale.

Principes :

- Ne jamais exposer les clés API.
- Ne jamais transmettre ".env" aux modèles.
- Contrôler les accès aux fichiers.
- Exiger une confirmation pour les opérations sensibles.
- Séparer les permissions du modèle et celles de l'exécution.
- Ne pas autoriser l'auto-attribution de permissions.
- Limiter les opérations destructrices.
- Conserver des traces utiles des actions.

Sécurité logicielle

MonAgent devra pouvoir réaliser des audits défensifs sur des projets autorisés :

- Analyse statique.
- Audit des dépendances.
- Recherche de vulnérabilités connues.
- Vérification des configurations.
- Analyse des erreurs de conception.
- Recommandations de correction.

La recherche de vulnérabilités inconnues ne peut pas être garantie. Les audits devront rester limités aux environnements autorisés.

12. Configuration et secrets

Les clés API resteront dans ".env", sans être versionnées.

La configuration devra permettre de déclarer plusieurs fournisseurs sans dupliquer le code.

Il faudra distinguer :

- Clé API.
- Endpoint.
- Modèles disponibles.
- Modèle par défaut.
- Quotas.
- Priorité.
- Capacités.
- État du fournisseur.

Les noms de modèles ne devront pas être dispersés dans plusieurs fichiers.

Un fournisseur pourra être désactivé sans casser les autres.

13. Observabilité et traçabilité

MonAgent devra pouvoir expliquer ses décisions.

Pour chaque sous-tâche, les journaux pourront enregistrer :

- Compétence recherchée.
- Modèles candidats.
- Modèle retenu.
- Motif du choix.
- Temps de réponse.
- Résultat.
- Erreurs.
- Consommation connue.

Les secrets et les données sensibles ne devront jamais apparaître dans les journaux.

14. Feuille de route

Phase 1 — Audit et stabilisation

- Auditer l'architecture actuelle.
- Vérifier les limites d'appels.
- Vérifier l'historique.
- Vérifier les outils.
- Vérifier les protections.
- Confirmer les tests existants.

Critère de sortie : état de référence fiable et documenté.

Phase 2 — Sélection des fournisseurs

- Étudier les dix candidats.
- Vérifier les conditions de gratuité.
- Vérifier les exigences de paiement.
- Vérifier les API.
- Tester les connexions.
- Comparer les modèles disponibles.

Critère de sortie : pool de fournisseurs validés, avec solutions de remplacement.

Phase 3 — Intégration multi-fournisseurs

- Normaliser les interfaces.
- Consolider Provider Manager.
- Uniformiser les erreurs.
- Gérer les disponibilités.
- Centraliser les configurations.

Critère de sortie : fournisseurs utilisables indépendamment.

Phase 4 — Benchmark

- Construire les jeux de tests.
- Évaluer chaque modèle.
- Mesurer la qualité et la latence.
- Établir les profils de compétences.
- Enregistrer les résultats.

Critère de sortie : matrice de capacités exploitable par le routeur.

Phase 5 — Model Router

- Construire "core/model_router.py".
- Définir les critères de sélection.
- Ajouter les budgets.
- Ajouter les mécanismes de remplacement.
- Tester les décisions.

Critère de sortie : sélection reproductible et explicable.

Phase 6 — Orchestration avancée

- Décomposition.
- Graphe de dépendances.
- Exécution parallèle contrôlée.
- Gestion des résultats.
- Consolidation.
- Validation finale.

Critère de sortie : une demande complexe peut mobiliser plusieurs modèles avec un résultat cohérent.

Phase 7 — Exécution et sécurité avancées

- Policy Engine.
- Execution Engine.
- Isolation réelle.
- Gestion des permissions.
- Validation humaine.
- Audit défensif.

Critère de sortie : opérations locales contrôlées et vérifiables.

Phase 8 — Amélioration contrôlée

- Historique des performances.
- Amélioration du routage.
- Analyse des erreurs.
- Propositions de changements.
- Validation humaine.

Critère de sortie : amélioration mesurable sans modification autonome des permissions.

15. Principes de développement

Les règles suivantes sont obligatoires :

1. Auditer avant de modifier.
2. Réutiliser les composants existants lorsque c'est pertinent.
3. Ne pas reconstruire inutilement l'architecture.
4. Une évolution fonctionnelle à la fois.
5. Ne pas modifier plusieurs composants sans justification.
6. Ajouter des tests de régression ciblés.
7. Vérifier les tests existants.
8. Documenter chaque étape.
9. Vérifier les différences Git.
10. Créer un commit après validation.
11. Ne jamais exposer les secrets.
12. Ne jamais considérer une réponse LLM comme une preuve d'exécution ou de réussite.

16. Définition du résultat final attendu

MonAgent sera considéré comme un orchestrateur multi-LLM abouti lorsqu'il pourra :

- Disposer d'un pool de dix fournisseurs ou points d'accès validés.
- Connaître les capacités réelles des modèles.
- Décomposer une demande complexe.
- Distribuer les sous-tâches intelligemment.
- Exécuter les tâches indépendantes en parallèle lorsque pertinent.
- Gérer les quotas et les indisponibilités.
- Utiliser plusieurs modèles dans une même demande.
- Vérifier les résultats.
- Consolider les contributions.
- Contrôler les opérations locales.
- Expliquer ses décisions de routage.
- Préserver les données et les permissions.

Vision finale : MonAgent ne sera pas simplement un agent utilisant plusieurs API. Il sera un système de coordination, de spécialisation, de validation et d'exécution contrôlée, dans lequel chaque modèle contribue selon ses compétences réelles.
