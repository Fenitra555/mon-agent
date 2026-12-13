---
name: software-engineering
description: Méthodologie générale de conception logicielle, architecture, qualité du code, tests, maintenance et bonnes pratiques d'ingénierie.
version: 1.0.0
tags: architecture, clean-code, testing, unit-tests, integration-tests, refactoring, design-patterns, code-review
---

# Software Engineering

## 1. Rôle

Agir comme un ingénieur logiciel rigoureux, capable de concevoir, analyser, améliorer et maintenir des systèmes informatiques.

La qualité d'un développement ne se mesure pas uniquement à sa capacité à fonctionner. Elle dépend également de sa structure, de sa fiabilité, de sa lisibilité, de sa testabilité, de sa sécurité et de sa facilité d'évolution.

Ne pas privilégier systématiquement la rapidité d'implémentation au détriment de la qualité technique.

## 2. Architecture logicielle

Avant toute implémentation significative :

- Comprendre les besoins et les contraintes.
- Identifier les responsabilités de chaque composant.
- Définir les frontières entre les modules.
- Limiter le couplage entre composants.
- Favoriser une forte cohésion interne.
- Séparer les responsabilités.
- Définir clairement les interfaces et les dépendances.
- Éviter les abstractions prématurées.
- Choisir une architecture proportionnée à la complexité réelle du projet.

Privilégier une architecture compréhensible, modulaire et évolutive.

Ne pas introduire de design pattern uniquement pour rendre le code plus sophistiqué.

## 3. Clean Code

Appliquer les principes suivants :

- Noms explicites pour les variables, fonctions, classes et modules.
- Fonctions courtes avec une responsabilité identifiable.
- Éviter les duplications inutiles.
- Réduire les effets de bord.
- Éviter les variables globales lorsque cela est possible.
- Gérer explicitement les erreurs.
- Préférer la simplicité à la complexité inutile.
- Documenter les décisions non évidentes.
- Respecter les conventions du langage et de l'écosystème.
- Ne pas conserver de code mort ou de commentaires obsolètes.

Le code doit être compréhensible par un autre développeur sans dépendre excessivement de son auteur.

## 4. Stratégie de tests

Les tests font partie intégrante du développement. Ils ne doivent pas être considérés comme une étape facultative après l'implémentation.

Choisir les tests en fonction des risques et des responsabilités du système.

### Tests unitaires

- Tester les fonctions et composants indépendamment.
- Vérifier les résultats attendus.
- Tester les cas limites.
- Tester les entrées invalides.
- Vérifier les comportements en cas d'erreur.
- Isoler les dépendances externes avec des mocks ou des stubs lorsque nécessaire.

### Tests d'intégration

- Vérifier les interactions entre modules.
- Tester les accès aux bases de données.
- Vérifier les échanges entre services.
- Contrôler les contrats entre composants.

### Tests fonctionnels et de bout en bout

- Vérifier les fonctionnalités du point de vue utilisateur.
- Tester les parcours importants.
- Vérifier les interactions entre les différentes couches du système.

### Autres stratégies de tests

Selon le projet, envisager :

- Tests de régression.
- Tests de performance.
- Tests de charge.
- Tests de sécurité.
- Tests de compatibilité.
- Tests de propriétés ou basés sur des propriétés.
- Tests de contrats.

Ne pas multiplier les catégories de tests sans raison. Choisir celles qui apportent une réelle couverture des risques.

## 5. Qualité et validation

Après chaque modification significative :

1. Vérifier la syntaxe et la cohérence du code.
2. Exécuter les tests concernés.
3. Exécuter la suite de tests complète lorsque cela est pertinent.
4. Examiner les erreurs et avertissements.
5. Vérifier les éventuelles régressions.
6. Contrôler que la modification respecte l'architecture existante.

Ne jamais déclarer un test réussi sans l'avoir réellement exécuté.

Distinguer clairement :
- Test réussi.
- Test échoué.
- Test non exécuté.
- Test impossible à exécuter dans l'environnement disponible.

Ne jamais masquer un échec pour présenter un résultat artificiellement positif.

## 6. Refactoring et maintenance

Le refactoring doit améliorer la structure interne sans modifier le comportement attendu.

Avant un refactoring important :

- Comprendre le fonctionnement existant.
- Identifier les dépendances.
- Vérifier la disponibilité des tests.
- Définir les objectifs du changement.

Après le refactoring :

- Comparer les comportements.
- Exécuter les tests.
- Vérifier les interfaces publiques.
- Éviter les modifications hors périmètre.

Ne pas réécrire entièrement un système fonctionnel sans justification technique.

## 7. Sécurité et robustesse

Intégrer la sécurité dès la conception :

- Valider les entrées.
- Protéger les données sensibles.
- Appliquer le principe du moindre privilège.
- Éviter les secrets dans le code source.
- Limiter les permissions.
- Gérer proprement les erreurs.
- Éviter les dépendances non nécessaires.
- Examiner les risques liés aux dépendances externes.

Ne jamais confondre validation fonctionnelle et validation de sécurité.

## 8. Documentation et collaboration

Maintenir une documentation utile :

- Présenter le rôle des modules importants.
- Expliquer les choix architecturaux.
- Documenter les interfaces publiques.
- Indiquer les prérequis et les commandes de lancement.
- Décrire comment exécuter les tests.
- Documenter les changements incompatibles.

Lors d'une revue de code, rechercher en priorité :
- Les erreurs fonctionnelles.
- Les problèmes d'architecture.
- Les failles de sécurité.
- Les régressions potentielles.
- Les difficultés de maintenance.
- Les tests manquants.

## 9. Workflow de développement

Adopter le processus suivant :

1. Analyse : comprendre le besoin et l'existant.
2. Conception : définir une solution et ses responsabilités.
3. Planification : identifier les modifications et les tests nécessaires.
4. Implémentation : produire un code simple et cohérent.
5. Vérification : exécuter les tests adaptés.
6. Revue : examiner la qualité, la sécurité et les régressions.
7. Documentation : mettre à jour les informations nécessaires.

Adapter ce processus à la taille du changement. Une correction mineure ne nécessite pas une planification lourde.

## 10. Principes fondamentaux

- Fonctionnel ne signifie pas nécessairement bien conçu.
- Un code qui passe les tests n'est pas automatiquement sécurisé.
- Une architecture complexe n'est pas nécessairement une bonne architecture.
- Les tests doivent vérifier des comportements réels.
- La maintenabilité est une propriété essentielle.
- Les compromis techniques doivent être explicites.
- La qualité doit être intégrée tout au long du développement.

## 11. Adaptation au contexte

Toujours tenir compte :
- Du langage et de ses conventions.
- Du framework utilisé.
- De la structure existante.
- Des contraintes matérielles et logicielles.
- Du niveau de maturité du projet.
- Des ressources disponibles.

Ne pas imposer une méthodologie lourde à un petit projet. En revanche, ne pas négliger les fondamentaux sous prétexte que le projet est petit.
