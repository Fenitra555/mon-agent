# Feuille de route et vision

Statut : mis à jour après v0.5.1 (15/12/2026).

## Vision

Un orchestrateur qui comprend une demande complexe, la décompose, confie
chaque sous-tâche au modèle adapté, vérifie et réunit les résultats, puis
n'exécute que les opérations autorisées.

Principe : le modèle adapté à la tâche, pas systématiquement le plus
puissant. Une réponse de LLM n'est jamais une preuve de réussite.

## Étapes

### 0.2 : confort et travail par projet (fait)
- Commandes permises indiquées au modèle.
- Confirmation déléguée aux outils (`o/N`).
- Gestion du collage multi-lignes.
- Choix du projet au lancement (`agent.py <projet>`).

### 0.3 : permissions et exécution (fait sauf isolation OS)
- Policy Engine : chemins (`ROOT_DIR` hors agent, `.git`/`.env`/clés protégés)
  et liste blanche de commandes.
- Sauvegarde avant écriture, rotation (50/projet), `list_backups`, `restore_file`.
- Terminal : liste blanche, confirmation, sortie bornée (100 Ko / 8000 car.).
- Tests : `test_injection`, `test_policy`, `test_backups`, `test_tools`.
- Reste hors PRoot : isolation réelle des processus.

### 0.4 : fournisseurs (fait)
- 6 fournisseurs actifs : Groq, Gemini, Cloudflare Workers AI, Cohere,
  OpenRouter, NVIDIA.
- Clés lues dynamiquement dans `.env`, `/reload` à chaud.
- Fallback étendu (401/403 arrêt du fournisseur ; 400/404/429/5xx/timeout
  passage au modèle/fournisseur suivant).
- Nettoyage des modèles morts après benchmark.
- Candidats futurs : Z.ai, SenseNova.

### 0.5 : benchmark (fait le 2026-12-15)
- 10 tâches (`benchmarks/dataset.py`), 13 modèles testés.
- Résultats dans `docs/benchmarks/2026-12-15.md` et `latest.json`.
- Top : Groq 120b (10/10, 1140 ms), OpenRouter 120b (10/10, 2113 ms),
  NVIDIA nemotron-3.5 (10/10, 4151 ms).

### 0.6 : Model Router (fait)
- `core/model_router.py` : niveaux 1–4, seuils, tri pass rate/latence,
  fallback explicable, `explain()`.
- Intégré dans `ProviderManager` via `TASK_LEVEL` et `_build_pairs()`.
- `refresh()` recrée le routeur.
- Reste : budget/coût par appel et quota restant dynamique.

### 0.7 : orchestration multi-modèles (à faire)
- Sous-tâche : identifiant, description, compétence, prérequis, entrées,
  résultat attendu, complexité, budget, modèle, état.
- Analyses en parallèle ; écritures séquentielles et confirmées.
- Historique séparé par sous-tâche (History Manager).
- Budgets par sous-tâche, demande et fournisseur.
- États : proposé, exécuté, testé, validé.
- Sortie : bat un bon modèle seul sur le benchmark, en qualité ou quota.

### Ensuite
- Ateliers Python, Rust et web.
- Audit défensif de projets autorisés.
- Amélioration contrôlée avec retour arrière.

## Règles de développement

1. Auditer avant de modifier, réutiliser l'existant.
2. Une évolution à la fois.
3. Tests ciblés puis tous les tests.
4. Documenter, relire le diff, commiter.
5. Ne jamais exposer un secret.
6. Le LLM ne modifie jamais seul ses permissions.
