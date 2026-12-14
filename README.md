# MonAgent 0.1

Agent de développement logiciel multi-LLM en ligne de commande.

## Documentation

- [Architecture actuelle](docs/ARCHITECTURE.md)
- [Feuille de route et vision](docs/ROADMAP.md)
- [Journal des versions](docs/CHANGELOG.md)

## Installation

    python3 -m venv venv
    . venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env    # renseigner au moins un fournisseur
    python agent.py

## Utilisation

Commandes : /help, /status, /test, /clear,
/task auto|general|coding|reasoning|fast, /exit

Ouvrir un seul projet à la fois :

    python agent.py nom        # dossier ~/projects/nom

Sans nom de projet, les outils accèdent à tout ~/projects.
Après un collage de plusieurs lignes, valider par une ligne vide.

## Clés API

Elles restent dans .env (jamais versionné). Une clé absente désactive son
fournisseur. Redémarrer après modification. Un nouveau fournisseur
compatible OpenAI s'ajoute dans PROVIDERS (config.py).

## Skills (facultatifs)

Un dossier skills/<nom>/SKILL.md :

    ---
    name: <nom>
    description: une ligne décrivant quand l'utiliser
    tags: mot1, mot2
    ---
    Instructions.

tags est facultatif. Au plus 2 skills et 10 000 caractères par demande.
Un skill absent ou cassé est ignoré.

## Sécurité : à lire

- Commandes en liste blanche ; confirmation avant exécution et écriture.
- Les tests lancés par l'agent sont désactivés. Pour un projet de
  confiance : MONAGENT_ALLOW_TESTS=1 python agent.py nom
- Ce n'est PAS un bac à sable : les tests lancés par l'agent exécutent du
  code avec vos droits et peuvent lire vos fichiers, dont .env.
- Les fichiers lus sont envoyés au fournisseur LLM. Seuls .env, .git,
  *.pem et *.key sont bloqués : retirer les autres secrets du projet.
- Travailler sur une copie ou un dépôt Git propre.

## Projet d'essai

    python scripts/create_sandbox.py
    python agent.py bac-a-sable

## Tests

    python -m unittest discover -s tests -v

Les Traceback affichés par les tests d'erreur sont normaux.
Vulnérabilités publiées des dépendances :

    pip install pip-audit && pip-audit -r requirements.txt
