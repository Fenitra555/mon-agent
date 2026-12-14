# Journal des versions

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
