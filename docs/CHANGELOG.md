# Journal des versions

## 0.6.0 - 2026-12-15

- `core/subtask.py` : `Subtask` (id, description, skill, prerequisites,
  complexity 1–4, budget, state, model, result, error) et `Plan`
  (validation + tri topologique).
- `core/history_manager.py` : historique séparé par sous-tâche.
- `core/planner.py` : `build_plan()` (JSON LLM + fallback sur plan
  trivial), `parse_plan_json`, `fallback_plan`.
- `core/orchestrator.py` : `plan_and_execute()` (décomposition +
  exécution séquentielle par ordre topologique), `_run_subtask()`
  (messages isolés, résultat des prérequis injecté, complexité passée
  au router).
- `core/provider_manager.py` : `_build_pairs()` accepte un niveau
  entier 1–4 (utilisé par les sous-tâches).
- `agent.py` : commande `/plan` (bascule mode plan).
- Tests : `test_subtask.py`, `test_planner.py`,
  `test_orchestrator_plan.py`.
- MVP : sous-tâches purement textuelles (pas d'outils par sous-tâche
  pour l'instant, voir ROADMAP 0.7).


## 0.5.3 - 2026-12-15

- **Retour à la config cloud-only** : suppression de
  `core/local_server.py`, `tests/test_local_server.py`,
  `tests/test_free_models.py`, `tests/test_provider_lifecycle.py`
  (expérience llama.cpp abandonnée, appareil trop limité).
- `core/provider_manager.py` : `LocalServerManager`, `_is_local_provider`,
  `_prepare_provider` retirés. `close()` conserve uniquement la
  fermeture des clients HTTP.
- `core/model_router.py` : `DEFAULT_ROUTING` OpenRouter restauré à
  `openai/gpt-oss-120b` (le `:free` était en 404).
- `config.py` : OpenRouter `preferred = ['openai/gpt-oss-120b']` ;
  `preferred_env` restauré pour NVIDIA (`NVIDIA_MODEL`).
- `tests/test_tools.py` : `test_large_output_is_bounded` réduit
  (200 octets, seuils patchés à 100/50) au lieu de 100 Ko.


## 0.5.2 - 2026-12-15

- Documentation consolidée : `ARCHITECTURE.md` (v0.5.1, routeur par
  niveau, 6 fournisseurs/7 modèles, quota), `ROADMAP.md` (0.5 et 0.6
  marqués faits), `README.md`, `docs/benchmarks/2026-12-15.md`.
- `tests/test_backups.py` : `test_rotation_keeps_last_n` patche
  `MAX_BACKUPS_PER_PROJECT` à 5 (suite de tests accélérée sous PRoot).
- Vérifications locales uniquement (aucun appel API consommé).


## 0.5.1 - 2026-12-15

- `core/provider_manager.py` : intégration du `ModelRouter`
  (`TASK_LEVEL = {fast:1, general:2, coding:2, reasoning:3}`).
  L'ordre (provider, model) est calculé par le routeur à partir
  du benchmark `docs/benchmarks/latest.json` ; fallback sur les
  `preferred` de chaque fournisseur si le routeur ne propose rien.
  `refresh()` recrée le routeur.
- `tests/test_providers.py` : classe `TestRouterIntegration`
  (création, refresh, filtrage des modèles morts, respect de l'ordre).
- `TASK_ROUTING` statique retiré.


## 0.5.0 - 2026-12-15

- `benchmarks/dataset.py` : 10 tâches réalistes (Python, SQL, web,
  Rust, sécurité, raisonnement).
- `scripts/benchmark.py` : runner CLI (par fournisseur/modèle/tâche),
  rapport JSON dans `docs/benchmarks/`.
- `docs/benchmarks/2026-12-15.md` : synthèse mesurée.
- `config.py` : modèles morts retirés (OpenRouter free 404, NVIDIA
  400/410, Cloudflare glm-4.7-flash, Cohere command-r-plus) ;
  `NVIDIA_FAST_MODEL` retiré de `preferred_env`.
- `core/provider_manager.py` : `TASK_ROUTING` réordonné selon le
  benchmark (Groq en tête partout, Cohere avant OpenRouter pour `fast`).
- `core/model_router.py` + `tests/test_model_router.py` : niveau 1–4,
  seuils, tri pass rate/latence, fallback, `explain()`.


## 0.4.1 - 2026-12-14

- `tools/filesystem.py` : rotation des sauvegardes
  (`MAX_BACKUPS_PER_PROJECT = 50`), `list_backups()` et
  `restore_file()` (diff, confirmation, sauvegarde de l'état courant
  avant écrasement).
- `tools/terminal.py` : sortie redirigée vers un fichier temporaire et
  lue de façon bornée (`MAX_OUTPUT_BYTES = 100_000`,
  `MAX_OUTPUT_CHARS = 8_000`) ; notices de troncature et de limitation
  conservées en fin de sortie.
- `tools/tool_manager.py` : outils `list_backups` et `restore_file`
  exposés au modèle.
- Tests : `tests/test_backups.py` (rotation, liste, restauration,
  refus, identifiant inconnu) et `test_large_output_is_bounded` dans
  `tests/test_tools.py`.
- Documentation : ARCHITECTURE, ROADMAP (0.3 complété), README.


## 0.4.0 - 2026-12-14

- `config.py` : chargement dynamique de `.env` via `reload_env()`,
  suppression propre des clés retirées, ajout de Cohere, OpenRouter
  et NVIDIA (en plus de Groq, Gemini, Cloudflare).
- `core/provider_manager.py` : `TASK_ROUTING` par tâche, fallback
  étendu (401/403 arrêt du fournisseur ; 400/404/429/5xx/timeout
  passage au modèle ou fournisseur suivant), `status_code` conservé
  dans `last_errors`.
- `core/orchestrator.py` : `detect_task()` normalise (NFKD),
  tokenise et gère frontières de mots et pluriels simples.
  `rapidement` n'est plus classé `coding`.
- `agent.py` : commande `/reload` pour recharger `.env` et les
  fournisseurs à chaud ; version 0.4.0.
- Tests : ajout de `test_task_detection_word_boundaries_and_plurals`,
  `test_reload_env_removes_deleted_key`, `test_404_skips_to_next_model`.
  Suite complète : 53 tests.
- Environnement : résolveur DNS `/etc/resolv.conf` rétabli et `httpx`
  installé dans le venv (hors code, nécessaire sous PRoot).


## 0.3

- Permissions regroupées dans tools/policy.py.
- Sauvegarde dans backups/ avant d'écraser un fichier.
- Commandes, refus et écritures tracés dans logs/agent.log.
- Tests lancés par l'agent désactivés par défaut.
- Aperçu : signale le saut de ligne final ajouté ou supprimé.
- Projet factice : scripts/create_sandbox.py.
- Isolation réelle des processus : reportée.

## 0.2 (en cours)

- Choix du projet au lancement : python agent.py <nom>.
- Collage de plusieurs lignes regroupé en une demande.
- Saisie en attente effacée avant chaque confirmation.
- Commandes permises indiquées au modèle.

## 0.1.0 (décembre 2026)

- Audit : 17 tests initiaux, puis deux défauts confirmés
  (91 messages pour 40, 30 appels d'outils pour 10) et corrigés.
- Terminal en liste blanche, chemins protégés, aperçu avant écriture.
- Espace de travail séparé du code de l'agent.
- Clés retirées de l'environnement des commandes et masquées.
- Modèles mis à jour ; fallback amélioré sur erreur 401.
- Skills facultatifs branchés.
- Journaux et aide de la CLI corrigés.
- 43 tests réussis ; pip-audit sans vulnérabilité connue.
- Premier essai réel sur un projet (hala).

## 15 décembre 2026 (après la v0.5.2)

- Un modèle en quota dépassé (429) est mis en pause, selon retry-after.
- Chaque appel d'outil est tracé dans logs/agent.log (cible, pas contenu).
- Fichiers : core/provider_manager.py, tools/tool_manager.py,
  tests/test_quota_logs.py.

## 16 décembre 2026

- Planificateur : les sous-tâches indépendantes ne sont plus rejetées.
- Quota : le compteur mensuel survit au changement de jour.
- Orchestrateur : doublon de _run_subtask et plan_and_execute supprimé.
- Routeur : OpenRouter ne propose plus qu'un modèle gratuit.

- Retour à la configuration cloud : fournisseur local retiré.
- NVIDIA_MODEL n'ajoute plus de modèle ; OpenRouter : modèle gratuit rétabli.

## Mode /plan amélioré

- Sous-tâches avec outils (confirmations habituelles), budget d'appels.
- Réponse finale réunie (1 appel seulement s'il y a plusieurs résultats).
- Coût annoncé avant exécution, confirmation o/N ; 3 sous-tâches au plus.
- Demande simple : pas d'appel de planification (needs_plan).
- Tests à écrire : outils en sous-tâche, synthèse, needs_plan, budget.

- /plan : chaque sous-tâche ne traite que sa mission (constaté : l'écriture
  avait lieu dès la première). La synthèse ne recopie plus le code.

- Qualité : ruff et mypy configurés (pyproject.toml) ; typage de config,
  quota, routeur et orchestrateur ; subprocess.run avec check=False explicite.

- scripts/check.sh : ruff, mypy et tests ; exécuté avant chaque commit.
