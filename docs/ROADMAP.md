# Feuille de route et vision

Statut : proposition. Rien ci-dessous n'est implémenté.

## Vision

Un orchestrateur qui comprend une demande complexe, la décompose, confie
chaque sous-tâche au modèle adapté, vérifie et réunit les résultats, puis
n'exécute que les opérations autorisées.

Principe : le modèle adapté à la tâche, pas systématiquement le plus
puissant. Une réponse de LLM n'est jamais une preuve de réussite.

## Étapes

### 0.2 : confort et travail par projet
- Indiquer au modèle les commandes permises.
- Ne plus demander « Souhaitez-vous ? » : l'outil confirme déjà.
- Gérer le collage de plusieurs lignes.
- Choisir le projet au lancement.

Sortie : une analyse de projet ne demande que les confirmations o/N.

### 0.3 : permissions et exécution (complété sauf isolation OS)
- Policy Engine : actions, fichiers, confirmations, refus.
- Sauvegarde avant écriture, rotation (50/projet), liste et
  restauration, traces des actions.
- Terminal : liste blanche, confirmation, sortie bornée.
- Reste : isolation réelle des processus (hors PRoot).
- Tests : test_injection, test_policy, test_backups, test_tools.

### 0.4 : fournisseurs (en cours, 6 fournisseurs actifs)
- Fait : Groq, Gemini, Cloudflare Workers AI, Cohere, OpenRouter,
  NVIDIA (clés lues dans `.env`, rechargement à chaud via `/reload`,
  fallback étendu, `TASK_ROUTING` par tâche).
- Reste : différencier les modèles par tâche (`NVIDIA_FAST_MODEL`),
  benchmark 0.5 puis `core/model_router.py` (0.6).
- Candidats suivants : Z.ai, SenseNova.
- Uniformiser les erreurs, centraliser la configuration.

Critères : API documentée et compatible, offre gratuite durable et sans
carte, quotas connus, modèles disponibles, conditions compatibles,
usage des données acceptable, solution de remplacement.
Compter les familles de modèles, pas seulement les fournisseurs.

Sortie : chaque fournisseur testé et utilisable seul.

### 0.5 : benchmark (fait le 2026-12-15)
- 10 tâches (`benchmarks/dataset.py`), 13 modèles testés.
- Voir `docs/benchmarks/2026-12-15.md`.
- Top 3 : Groq 120b (10/10, 1140 ms), OpenRouter 120b (10/10),
  NVIDIA nemotron-3.5 (10/10).
- Modèles morts retirés de `config.py`.

### 0.6 : Model Router (fait)
- Module `ModelRouter` avec niveaux 1–4, seuils par niveau,
  tri par taux de réussite puis latence, fallback documenté.
- Intégré dans `ProviderManager` via `TASK_LEVEL` et `_build_pairs()`,
  qui construit la liste ordonnée `(provider, model)` à partir du
  benchmark `latest.json`. `refresh()` recrée le routeur.
- Reste : budget par appel et coût explicite (si les API le fournissent).

### 0.7 : orchestration multi-modèles
- Sous-tâche : identifiant, description, compétence, prérequis, entrées,
  résultat attendu, complexité, budget, modèle, état.
- Analyses en parallèle ; écritures séquentielles et confirmées.
- Historique séparé par sous-tâche (History Manager).
- Budgets par sous-tâche, demande et fournisseur.
- États : proposé, exécuté, testé, validé.

Sortie : bat un bon modèle seul sur le benchmark, en qualité ou en quota.

### Ensuite
- Ateliers Python, Rust et web.
- Audit défensif de projets autorisés : analyse statique, dépendances,
  CVE, configuration. Les failles inconnues ne sont pas garanties.
- Amélioration contrôlée : historique des performances, propositions,
  validation humaine, retour arrière.

## Observabilité

Journaliser par sous-tâche : compétence, candidats, modèle retenu, motif,
durée, résultat, erreurs, consommation. Jamais de secrets.

## Règles de développement

1. Auditer avant de modifier, réutiliser l'existant.
2. Une évolution à la fois.
3. Tests ciblés puis tous les tests.
4. Documenter, relire le diff, commiter.
5. Ne jamais exposer un secret.
6. Le LLM ne modifie jamais seul ses permissions.
