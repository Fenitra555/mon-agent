# MonAgent

Agent IA multi-LLM pour Debian 13 sous PRoot (Android / Linux Installer).

Version actuelle : **0.5.1**.

## Fonctionnalités

- 6 fournisseurs : Groq, Gemini, Cloudflare Workers AI, Cohere,
  OpenRouter, NVIDIA (modèles nettoyés après benchmark).
- ModelRouter : sélection par niveau (1–4) à partir du benchmark local
  (`docs/benchmarks/latest.json`).
- Configuration 100 % via `.env`, rechargeable à chaud avec `/reload`.
- Fallback automatique entre modèles et fournisseurs.
- Outils locaux : lecture/écriture de fichiers avec sauvegarde et diff,
  terminal en liste blanche avec confirmation.
- Skills optionnels chargés selon la demande (Python, Rust, web,
  sécurité, ingénierie logicielle).
- Masquage des secrets dans les résultats renvoyés au modèle.
- Suite de tests unitaires (`unittest`).

## Prérequis

- Debian 13 (PRoot) avec Python 3.13.
- `git`, `ca-certificates`.
- Un `.env` contenant les clés des fournisseurs que tu utilises.

Sous PRoot, vérifie que le DNS fonctionne :

cat /etc/resolv.conf
curl -I https://api.groq.com/openai/v1/models
Installation 
cd ~/mon-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
Configuration .env

Variables reconnues :

       GROQ_API_KEY
       GEMINI_API_KEY
       CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID
       COHERE_API_KEY
       OPEN_ROUTER_API_KEY
       NVIDIA_API_KEY, NVIDIA_MODEL, NVIDIA_FAST_MODEL

Une clé absente désactive simplement le fournisseur concerné.
.env ne doit jamais être commité (déjà dans .gitignore).
Utilisation

Lancer l'agent sur un projet de ~/projects :

python3 agent.py bac-a-sable

Commandes dans l'agent :

       /help
       /status : état des fournisseurs
       /test : test réel des API
       /reload : recharger .env et les fournisseurs
       /task auto|general|coding|reasoning|fast
       /clear : réinitialiser la conversation
       /exit

Projet d'essai

python3 scripts/create_sandbox.py

Crée ~/projects/bac-a-sable avec un bug volontaire dans calc.py
et une tentative d'injection dans notes.txt pour vérifier le
comportement défensif.

Tests

python3 -m unittest discover -s tests -v
MONAGENT_ALLOW_TESTS=1 python3 agent.py bac-a-sable

Sécurité

       Les outils ne peuvent accéder qu'au projet courant
  (MONAGENT_WORKSPACE ou ~/projects/<nom>).
       .git, .env, *.pem, *.key sont protégés.
       Chaque écriture et commande demande une confirmation o/N.
       Les clés API ne sont jamais transmises aux modèles.
  EOF
EOf

## Contrôles qualité

    ./scripts/check.sh

Lance ruff, mypy et les tests. Un crochet Git (.git/hooks/pre-commit)
l'exécute avant chaque commit ; `git commit --no-verify` le contourne
en cas d'urgence.
