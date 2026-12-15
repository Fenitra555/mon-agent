# Architecture actuelle (0.5.1)

Ce document décrit uniquement ce qui existe. La cible est dans ROADMAP.md.

## Environnement

Debian 13 PRoot sur Android (Linux Installer), Python 3.13,
openai 3.68.0, httpx 0.29.0, httpx2 2.18.1, python-dotenv 1.2.4,
unittest, Git.

Note PRoot : `/etc/resolv.conf` doit exister (ou être fourni par
Linux Installer) pour que `curl`, `pip` et les SDK fonctionnent.

## Modules

| Module | Rôle |
|---|---|
| agent.py | Interface CLI (`/status`, `/test`, `/reload`, `/task`, `/clear`, `/help`, `/exit`) |
| config.py | `reload_env()`, 6 fournisseurs, modèles préférés nettoyés après benchmark |
| core/orchestrator.py | Dialogue, outils, historique, rollback en cas d'erreur |
| core/provider_manager.py | `TASK_LEVEL`, `_build_pairs()`, fallback par modèle et par fournisseur |
| core/model_router.py | Choix explicable des modèles par niveau (1–4) depuis `docs/benchmarks/latest.json` |
| core/skill_manager.py | Découverte et validation des skills |
| core/capability_router.py | Choix lexical des skills |
| core/skill_context.py | Ajout des skills au contexte (jamais dans l'historique) |
| tools/policy.py | Permissions : chemins et commandes en liste blanche |
| tools/filesystem.py | Lecture, écriture, sauvegarde, rotation (50/projet), `list_backups`, `restore_file` |
| tools/terminal.py | Commandes en liste blanche, confirmation, sortie bornée (100 Ko / 8000 car.) |
| tools/tool_manager.py | Distribution des outils et masquage des clés |
| benchmarks/dataset.py | 10 tâches réalistes et évaluateurs |
| scripts/benchmark.py | Runner CLI du benchmark |
| scripts/create_sandbox.py | Projet factice `bac-a-sable` |

## Détection de tâche et routage

1. `detect_task()` normalise (NFKD, minuscules, sans accents), tokenise
   `[a-z0-9]+` et gère les pluriels simples (`mot`, `mots`, `motes`).
   `api` dans `rapidement` ne déclenche plus `coding`.
2. `TASK_LEVEL` mappe la tâche vers un niveau :
   `fast -> 1`, `general -> 2`, `coding -> 2`, `reasoning -> 3`.
3. `ModelRouter.route(level)` lit `docs/benchmarks/latest.json` et
   retient les modèles dont le taux de réussite global et celui du
   niveau demandé dépassent les seuils (L1 70 %, L2 85 %, L3 90 %,
   L4 100 %), triés par taux décroissant puis latence croissante.
4. `_build_pairs(task)` construit la liste ordonnée `(fournisseur, modèle)` :
   - d'abord les candidats du routeur présents dans `preferred` et actifs ;
   - puis, en secours, tous les autres modèles `preferred` des fournisseurs actifs.
   Conséquence : un modèle 9/10 qui échoue à une tâche de niveau 2
   (ex. Cohere sur `math_linear`) est écarté de la priorité L2 par le
   filtre de niveau, puis réintégré en secours.

## Fournisseurs actifs (vérifiés le 15/12/2026)

| Fournisseur | Modèle(s) retenu(s) | Benchmark |
|---|---|---|
| Groq | `openai/gpt-oss-120b`, `openai/gpt-oss-20b` | 10/10 (1140 ms), 8/10 (1154 ms) |
| OpenRouter | `openai/gpt-oss-120b` | 10/10 (2113 ms) |
| NVIDIA | `NVIDIA_MODEL` (ex. `nvidia/nemotron-3.5-super-vl-120b-a12b`) | 10/10 (4151 ms) |
| Cohere | `command-a-03-2025` | 9/10 (1746 ms) |
| Gemini | `gemini-3.5-flash-lite` | 9/10 (2634 ms) |
| Cloudflare Workers AI | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 9/10 (3069 ms) |

Modèles retirés après benchmark : `@cf/zai-org/glm-4.7-flash` (3/10),
`command-r-plus-08-2024` (lenteur/timeout), `meta-llama/llama-3.3-70b-instruct:free`
(404 devenu payant), `nvidia/nemotron-3.5-bolt-e4b` (400),
`meta/llama-3.3-70b-instruct` et `meta/llama-3.1-8b-instruct` (410).

## Gestion des clés et du quota

- `config.reload_env()` recharge `.env` à chaud (ajout/modification/suppression).
  Une clé absente désactive proprement le fournisseur.
- `/reload` dans `agent.py` recharge `.env`, les fournisseurs et le routeur.
- Les clés API sont masquées avant tout renvoi au modèle.
- Attention quota gratuit : `/test` consomme 1 appel par fournisseur
  (6 appels) ; le benchmark complet consomme 130 appels. En cas de quota
  faible, ne pas lancer `/test` ni `scripts/benchmark.py` : le routage
  local reste fonctionnel sur `latest.json`.

## Limites actuelles

10 cycles d'outils, 10 appels d'outils, 40 messages d'historique,
4096 tokens de réponse.
- Pas encore d'orchestration multi-sous-tâches (étape 0.7).
- `ModelRouter` ne prend pas encore en compte le coût/budget par appel
  ni un quota restant dynamique.
- Évaluateurs du benchmark heuristiques (`math_linear` sensible au
  markdown, `reasoning_compare` sensible à `O(N log N)` en majuscules).
- Terminal non isolé au niveau OS (PRoot), mais liste blanche + confirmation.
