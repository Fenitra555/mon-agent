# Tests

    python -m unittest discover -s tests -v

43 tests : skills, routage, orchestrateur, outils, clés API et injection
de prompt (modèle simulé). Les Traceback affichés par les tests d'erreur
sont normaux.

Dépendances (CVE publiées seulement) :

    pip install pip-audit
    pip-audit -r requirements.txt
