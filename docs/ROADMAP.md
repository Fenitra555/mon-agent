# MonAgent : suite du travail (0.2)

Une étape à la fois : correction, tests, documentation, commit.

## 1. Confort d'utilisation
- Indiquer au modèle les commandes permises (ls -R est refusé).
- Ne plus demander « Souhaitez-vous ? » : l'outil confirme déjà.
- Empêcher qu'un collage de plusieurs lignes devienne plusieurs demandes.
Fait quand : une analyse de projet ne demande que les confirmations o/N.

## 2. Travailler par projet
- Choisir le projet au lancement, sans donner accès à tout ~/projects.
- En attendant : MONAGENT_WORKSPACE=~/projects/nom python agent.py
Fait quand : git status et les tests marchent dans le projet choisi.

## 3. Sécurité
- Policy Engine unique pour les permissions.
- Sauvegarde avant chaque écriture.
- Limiter la sortie des commandes pendant la capture.
- Isoler réellement l'exécution des tests.
Fait quand : des tests d'attaque couvrent chaque point.

## 4. Fiabilité
- Réduire les gros fichiers envoyés au modèle (quotas).
- Mieux distinguer les erreurs des fournisseurs.
- Corriger detect_task (« rapidement » contient « api »).
- Ajouter un second modèle Gemini.
Fait quand : chaque cas a son test.
