# MonAgent 0.1

Agent de développement multi-LLM en ligne de commande.

## Installation

    python -m venv venv
    . venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env    # puis renseigner au moins un fournisseur
    python agent.py

## Commandes

/help, /status, /test, /clear, /task auto|general|coding|reasoning|fast, /exit

## Clés API

Une clé absente désactive son fournisseur. Redémarrer après avoir
modifié .env. Un nouveau fournisseur compatible OpenAI s'ajoute dans
PROVIDERS (config.py).

## Espace de travail

Les outils n'accèdent qu'à ~/mon-agent-workspace (ou MONAGENT_WORKSPACE).
Y placer des COPIES de projets, sans secrets.

## Skills (facultatifs)

Un dossier skills/<nom>/SKILL.md :

    ---
    name: <nom>
    description: une ligne décrivant quand l'utiliser
    tags: mot1, mot2
    ---
    Instructions.

tags est facultatif. Au plus 2 skills par demande. Un skill cassé est ignoré.

## Sécurité

- Commandes en liste blanche, confirmation avant exécution et écriture.
- Ce n'est PAS un bac à sable : les tests lancés par l'agent exécutent du
  code avec vos droits et peuvent lire vos fichiers. Lire avant d'accepter.
- Les fichiers lus sont envoyés au fournisseur LLM.
