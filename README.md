# MonAgent

Agent de développement multi-LLM en ligne de commande, avec routage
automatique entre fournisseurs, décomposition de tâches complexes et
outils locaux protégés (lecture/écriture de fichiers, terminal).

## Pourquoi ce projet

Utiliser plusieurs API LLM gratuites de façon fiable pose des problèmes
concrets : quotas différents par fournisseur, pannes temporaires,
modèles qui changent, et un agent qui peut lire ou écrire des fichiers
doit être encadré sérieusement. MonAgent répond à ces trois problèmes
avec une architecture simple à auditer.

## Fonctionnalités

- **6 fournisseurs gratuits** (Groq, Gemini, Cloudflare Workers AI,
  Cohere, OpenRouter, NVIDIA), uniquement des modèles dont la gratuité
  est vérifiée — aucun modèle payant ne peut être appelé par erreur.
- **Bascule automatique** entre fournisseurs et modèles en cas
  d'échec, avec mise en pause (cooldown) d'un modèle qui a atteint son
  quota plutôt que de le réessayer à chaque tour.
- **Routage par complexité** (`ModelRouter`) : le modèle choisi dépend
  d'un petit benchmark local (`docs/benchmarks/latest.json`), pas
  d'une règle fixe.
- **Skills optionnels** chargés selon la demande (Python, Rust, web,
  sécurité), sans jamais être obligatoires : un skill absent ou cassé
  est simplement ignoré.
- **Mode `/plan`** : décompose une demande complexe en sous-tâches
  dépendantes, affiche le coût en appels estimé et demande confirmation
  avant d'exécuter quoi que ce soit.

## Sécurité des outils

Un agent qui touche au système de fichiers et au terminal doit être
contraint, pas seulement prudent. Dans MonAgent :

- Le terminal fonctionne en **liste blanche de commandes** (`ls`,
  `cat`, `git status`...) : toute autre commande est refusée avant
  même d'être exécutée.
- Toute **écriture est précédée d'un diff** et d'une confirmation
  explicite, avec **sauvegarde automatique** de l'ancienne version
  (restauration possible, octet pour octet).
- Les **clés API sont masquées** dans tout résultat renvoyé au modèle,
  pour qu'un fichier lu par erreur ne puisse pas les faire fuiter.
- Les outils ne peuvent agir que dans un **espace de travail choisi
  explicitement** (`~/projects/<nom>`), jamais dans le code de l'agent
  lui-même.
- Une **suite de tests simule un modèle piégé** par injection de
  prompt (fichier contenant des instructions cachées) et vérifie que
  les actions dangereuses sont bien refusées.

## Qualité du code

```

./scripts/check.sh
```

Ce script (exécuté automatiquement avant chaque commit via un crochet
Git) lance `ruff`, `mypy` et les 97 tests unitaires du projet. Les
trois doivent passer avant tout changement.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # renseigner au moins un fournisseur
```

Testé sur Debian 13 (PRoot, Android) et GitHub Codespaces ; fonctionne
sur toute distribution Linux avec Python 3.13.

## Démonstration

Un petit projet d'exemple est fourni pour essayer l'agent sans risque :

```bash
python scripts/create_sandbox.py
python agent.py bac-a-sable
```

Exemple de session réelle, avec le mode `/plan` :

```
Vous > /plan
Vous > Lis calc.py puis ajoute une fonction mediane avec sa docstring
       et ensuite explique ce que tu as changé

=== PLAN (3 sous-tâches) ===
  t1 [c=1] prereq=-  : Ouvrir le fichier calc.py et en lire le contenu
  t2 [c=2] prereq=t1 : Ajouter une fonction mediane avec sa docstring
  t3 [c=2] prereq=t2 : Rédiger une explication des modifications

Appels estimés : 4, au maximum 10 (quota gratuit).
Exécuter ce plan ? (o/N) o

[ÉCRITURE] calc.py
---
+++
@@ -4,3 +4,15 @@
 def moyenne(valeurs):
     return sum(valeurs) / len(valeurs)
+
+def mediane(valeurs):
+    """Calcul de la médiane d'une liste de nombres."""
+    ...
Autoriser cette écriture ? (o/N) o

=== RÉPONSE FINALE ===
Ajout de la fonction mediane(), qui trie les valeurs et retourne
l'élément central (ou la moyenne des deux éléments centraux pour un
nombre pair d'éléments). Aucune fonction existante n'a été modifiée.
```

## Utilisation

```
/help          Afficher les commandes
/status        État des fournisseurs
/test          Tester réellement les API
/plan          Activer/désactiver le mode plan
/clear         Réinitialiser la conversation
/exit          Quitter
```

Un seul projet à la fois, choisi au lancement :

```bash
python agent.py <nom-du-projet>   # cherche dans ~/projects/<nom>
```

## Documentation

- [Architecture actuelle](docs/ARCHITECTURE.md)
- [Feuille de route](docs/ROADMAP.md)
- [Journal des versions](docs/CHANGELOG.md)

## Licence

MIT — voir [LICENSE](LICENSE).
