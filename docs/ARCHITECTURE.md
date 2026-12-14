# Architecture actuelle (0.4.0)

Ce document décrit uniquement ce qui existe. La cible est dans ROADMAP.md.

## Environnement

Debian 13 PRoot sur Android (Linux Installer), Python 3.13,
openai 3.68.0, httpx 0.29.0, httpx2 2.18.1, python-dotenv 1.2.4,
unittest, Git.

Note PRoot : le résolveur DNS doit être présent dans `/etc/resolv.conf`
(ou fourni par Linux Installer) pour que `curl`, `pip` et les SDK
fonctionnent.

## Modules

| Module | Rôle |
|---|---|
| agent.py | Interface CLI et commandes `/status`, `/test`, `/reload`, `/task`, `/clear`, `/help`, `/exit` |
| config.py | Chargement dynamique de `.env` via `reload_env()`, description des 6 fournisseurs, `get_system_status()` |
| core/orchestrator.py | Dialogue, outils, historique, réduction des tours, rollback en cas d'erreur |
| core/provider_manager.py | Ordre des fournisseurs par tâche (`TASK_ROUTING`) et fallback |
| core/skill_manager.py | Découverte et validation des skills |
| core/capability_router.py | Choix lexical des skills |
| core/skill_context.py | Ajout des skills au contexte (jamais dans l'historique) |
| tools/policy.py | Permissions : chemins et commandes en liste blanche |
| tools/filesystem.py | Lecture, écriture, sauvegarde avant écrasement, rotation (50/projet), liste et restauration |
| tools/terminal.py | Commandes en liste blanche, confirmation, sortie bornée |
| tools/tool_manager.py | Distribution des outils et masquage des clés |
| scripts/create_sandbox.py | Projet factice `bac-a-sable` pour les essais |

## Détection de tâche

`detect_task()` normalise le texte (NFKD, minuscules, suppression des
accents), tokenise avec `[a-z0-9]+`, puis compare les mots avec des
frontières de mots et des pluriels simples (`mot`, `mots`, `motes`).
Cela évite les faux positifs du type `api` dans `rapidement`.

Catégories : `coding`, `reasoning`, `fast`, `general`.

## Déroulement d'une demande

1. `detect_task()` choisit la catégorie (ou `/task` l'impose).
2. `load_skills()` ajoute les skills utiles au message système,
   uniquement pour l'envoi, jamais dans l'historique.
3. `ProviderManager.get_candidates(task)` ordonne les fournisseurs
   actifs selon `TASK_ROUTING`, puis complète avec les autres actifs.
4. Fallback :
   - `401` / `403` (clé invalide) : arrêt des modèles du fournisseur,
     passage au fournisseur suivant ;
   - `400` / `404` / `429` / `5xx` / timeout / réseau : passage au
     modèle suivant, puis au fournisseur suivant.
5. Outils exécutés après contrôles de politique et confirmation
   utilisateur (`o/N`). Chaque `tool_call` reçoit une réponse, même
   en cas de refus ou de limite.
6. Historique réduit par tours entiers ; en cas d'erreur fournisseur,
   l'historique est restauré à son état précédent.

## Gestion des clés

- `config.reload_env()` recharge `.env` à chaud : ajout, modification
  ou suppression d'une clé. Une clé absente désactive simplement le
  fournisseur concerné (`enabled=False`), sans exception.
- Cloudflare exige `CLOUDFLARE_API_TOKEN` et `CLOUDFLARE_ACCOUNT_ID`.
- NVIDIA lit `NVIDIA_MODEL` et `NVIDIA_FAST_MODEL` depuis `.env`,
  puis complète avec deux modèles par défaut.
- `tools/tool_manager.py` masque les valeurs d'environnement sensibles
  (`*_API_KEY`, `*_TOKEN`, `*_ACCOUNT_ID`) dans les résultats renvoyés
  au modèle.

## Limites

10 cycles d'outils, 10 appels d'outils, 40 messages d'historique,
4096 tokens de réponse.

## Fournisseurs (vérifiés le 14/12/2026)

- Groq : `openai/gpt-oss-120b`, `openai/gpt-oss-20b`.
- Gemini : `gemini-3.5-flash-lite`.
- Cloudflare Workers AI : `@cf/zai-org/glm-4.7-flash`,
  `@cf/meta/llama-3.3-70b-instruct-fp8-fast`.
- Cohere : `command-a-03-2025`, `command-r-plus-08-2024`.
- OpenRouter : `openai/gpt-oss-120b`,
  `meta-llama/llama-3.3-70b-instruct:free`.
- NVIDIA : `NVIDIA_MODEL`, `NVIDIA_FAST_MODEL` (lus depuis `.env`),
  puis `meta/llama-3.3-70b-instruct`,
  `meta/llama-3.1-8b-instruct`.

Retirés ou remplacés : GitHub Models (service retiré).

## Faiblesses connues

- Policy Engine minimal (chemins et commandes, pas d'isolation OS).
- Terminal contrôlé mais non isolé ; sortie redirigée vers un fichier
  temporaire et lue de façon bornée.
- Sauvegardes : rotation (50/projet), liste et restauration disponibles.
- Pas encore de `core/model_router.py` (0.6) : le routage est par
  fournisseur et non par modèle, coût ou latence.
- `NVIDIA_FAST_MODEL` est chargé dans la liste `preferred` mais n'est
  pas encore différencié par tâche.
- Détection de tâche heuristique lexicale.
