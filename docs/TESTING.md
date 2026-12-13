# Tests automatisés de MonAgent

## Environnement
Python 3.13+
Bibliothèque de test : unittest (standard library).

## Exécution de tous les tests

Depuis la racine du projet :

```bash
python -m unittest discover -s tests -v
````

### Exécution ciblée

SkillManager :

```bash
python -m unittest discover -s tests -p "test_skill_manager.py" -v
```

CapabilityRouter :

```bash
python -m unittest discover -s tests -p "test_capability_router.py" -v
```

### Isolation

Les tests utilisent tempfile et des répertoires temporaires. Ils ne doivent pas modifier les vrais skills du projet.

### Tests actuellement présents

### SkillManager

* Découverte d'un skill valide.

* Rejet d'un skill invalide.

* Chargement des instructions.

* Activation et désactivation.

* Gestion des skills inconnus.

* Rejet des noms de chemins invalides.

* Limite de taille.

* Correspondance nom du dossier / métadonnée.

### CapabilityRouter

* Routage Python.

* Routage Web.

* Routage sécurité.

* Capacité inconnue.

* Limite top_k.

* Exclusion des skills désactivés.

* Compatibilité de route().

* Validation de top_k.

* Chargement des skills sélectionnés.

### Historique des résultats

Première exécution :

* 17 tests exécutés.

* 16 réussis.

* 1 échec sur le routage sécurité.

* Cause : métadonnées de la fixture incomplètes par rapport aux termes français de la demande.

* Correction : ajout des tags français dans la fixture.

* Résultat après correction : 17 tests réussis sur 17.
* SkillManager : 8 tests réussis.
* CapabilityRouter : 9 tests réussis.
* Aucun échec.
