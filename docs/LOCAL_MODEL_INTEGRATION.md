Intégration d'un modèle local avec llama.cpp

Projet : MonAgent
Date : 15 décembre 2026
Statut : Intégration logicielle implémentée, validation réelle depuis MonAgent en attente.

1. Objectif

Cette intégration permet à MonAgent d'utiliser un modèle de langage local avec "llama.cpp", tout en conservant les fournisseurs distants existants.

L'objectif est de proposer un fonctionnement hybride :

- utilisation d'un modèle local lorsque le fournisseur local est sélectionné ;
- conservation des fournisseurs distants ;
- fallback vers les fournisseurs distants en cas d'échec du fournisseur local ;
- démarrage automatique du serveur local à la demande ;
- arrêt propre du serveur lancé par MonAgent.

2. Environnement technique

Environnement de développement et de test :

- Debian GNU/Linux 13.8 ;
- Python 3.13 ;
- architecture ARM64 / AArch64 ;
- téléphone Redmi Note 12 ;
- mémoire physique du téléphone : 4 Go ;
- extension mémoire Android activée : 4 Go supplémentaires, non équivalents à de la RAM physique ;
- swap visible dans Debian : 4 Go.

Composants locaux :

- moteur : "llama.cpp" ;
- modèle : "Qwen2.5-0.5B-Instruct" ;
- quantification : GGUF Q4_K_M ;
- fichier : "qwen2.5-0.5b-instruct-q4_k_m.gguf" ;
- taille observée : environ 469 Mo ;
- API : compatible OpenAI ;
- adresse : "http://127.0.0.1:8080/v1".

3. Architecture de l'intégration

3.1 Configuration

Le fichier "config.py" contient un fournisseur supplémentaire :

"Local llama.cpp"

Ses paramètres sont configurables par variables d'environnement :

| Variable | Valeur par défaut |
|---|---|
| `LOCAL_LLM_API_KEY` | `local` |
| `LOCAL_LLM_BASE_URL` | `http://127.0.0.1:8080/v1` |
| `LOCAL_LLM_MODEL` | `qwen-local` |
| `LOCAL_LLM_SERVER` | `~/llama.cpp/build/bin/llama-server` |
| `LOCAL_LLM_MODEL_PATH` | `~/models/qwen2.5-0.5b-instruct-q4_k_m.gguf` |
| `LOCAL_LLM_PORT` | `8080` |
| `LOCAL_LLM_CONTEXT` | `512` |
| `LOCAL_LLM_THREADS` | `1` |

Aucune clé API distante n'est nécessaire pour le fournisseur local.

3.2 Gestionnaire du serveur local

Le fichier "core/local_server.py" contient la classe "LocalServerManager".

Ses responsabilités sont :

- vérifier la disponibilité de l'API locale ;
- vérifier l'existence de l'exécutable et du modèle ;
- valider l'adresse et le port ;
- démarrer "llama-server" ;
- attendre que l'API soit opérationnelle ;
- enregistrer les journaux dans "logs/llama-server.log" ;
- arrêter uniquement le processus lancé par son instance.

Paramètres de lancement :

-c 512
-t 1
-b 64
-ub 32
--host 127.0.0.1
--port 8080

Le serveur écoute exclusivement sur l'interface locale.

3.3 Gestion des fournisseurs

Le fichier "core/provider_manager.py" assure l'intégration avec le système multi-LLM.

Principes retenus :

1. Le serveur local n'est démarré que lorsque le fournisseur local est préparé.
2. Si l'API locale est déjà disponible, aucun second serveur n'est lancé.
3. Une erreur de démarrage ou de communication locale permet au mécanisme de fallback de poursuivre vers les fournisseurs distants.
4. Le gestionnaire ne doit pas arrêter un serveur externe qu'il n'a pas lancé.
5. La commande "/reload" ferme les ressources précédentes et recharge la configuration.
6. La méthode "close()" ferme les clients et le processus local détenu par l'instance.

3.4 Fermeture de MonAgent

Le fichier "agent.py" utilise un bloc "finally" pour appeler "manager.close()" à la fermeture de l'application.

Cela permet de libérer les ressources même lorsque la boucle principale se termine par une exception ou une interruption correctement propagée.

4. Tests réalisés

La suite de tests a été exécutée avec :

python3 -m unittest discover -s tests -v

Résultat observé le 15 décembre 2026 :

86 tests réussis.

Les tests couvrent notamment :

- le fonctionnement des fournisseurs existants ;
- la configuration du fournisseur local ;
- le fallback après une erreur du fournisseur local ;
- la détection d'une API locale disponible ;
- la validation de l'URL et du port ;
- le démarrage et l'arrêt simulés du processus ;
- la fermeture des ressources ;
- le rechargement de configuration ;
- la poursuite des tests des fournisseurs distants en cas d'échec local.

Fichiers de tests concernés :

- "tests/test_providers.py"
- "tests/test_local_server.py"
- "tests/test_provider_lifecycle.py"

Les tests automatisés utilisent des simulations pour les opérations de cycle de vie. Ils ne prouvent donc pas à eux seuls que le démarrage réel depuis MonAgent fonctionne sur le téléphone.

5. Vérifications réelles déjà effectuées

Les vérifications suivantes ont été effectuées :

- compilation de "llama.cpp" pour AArch64 ;
- présence de l'exécutable "llama-server" ;
- présence du modèle GGUF ;
- test du modèle avec "llama-cli" ;
- test du serveur local ;
- vérification de l'API compatible OpenAI ;
- réception d'une réponse en français ;
- vérification de la disponibilité du port 8080 ;
- compilation Python des fichiers modifiés.

Un test autonome du serveur et de son API a réussi.

En revanche, le démarrage du serveur par MonAgent et la génération d'une réponse locale depuis MonAgent restent à valider.

6. Contraintes matérielles

L'environnement dispose de ressources limitées.

Une mesure effectuée le 15 décembre 2026 a indiqué :

- environ 1 Gio de mémoire disponible ;
- environ 2,3 Gio de swap disponible.

Ces valeurs varient selon les applications actives.

Le démarrage réel du modèle depuis MonAgent n'a donc pas encore été validé dans les conditions actuelles.

Les paramètres ont été volontairement réduits :

- un seul thread ;
- contexte de 512 tokens ;
- batch de 64 ;
- micro-batch de 32.

Le swap ne doit pas être considéré comme un remplacement équivalent à la mémoire physique.

7. Sécurité

Les règles suivantes sont retenues :

- écoute uniquement sur "127.0.0.1" ;
- aucune exposition volontaire du serveur au réseau local ;
- aucune clé API distante intégrée au code ;
- conservation du fichier ".env" hors du dépôt Git ;
- arrêt uniquement du processus local lancé par MonAgent ;
- absence de suppression automatique des fichiers du modèle.

Les journaux locaux doivent également être examinés avant toute publication afin d'éviter d'y inclure des informations sensibles.

8. État d'avancement

Fonctionnalité| État
Fournisseur local dans la configuration| Implémenté
Gestionnaire llama.cpp| Implémenté
Démarrage à la demande| Implémenté
Détection d'un serveur déjà actif| Implémenté
Fallback vers les fournisseurs distants| Testé par simulation
Fermeture du processus détenu| Testée par simulation
Tests automatisés| 86 réussis
API locale autonome| Testée
Démarrage réel depuis MonAgent| En attente
Réponse locale depuis MonAgent| En attente
Arrêt réel à la fermeture de MonAgent| En attente

9. Prochaines étapes

1. Effectuer un essai contrôlé du démarrage local depuis MonAgent lorsque les ressources mémoire le permettent.
2. Vérifier une génération courte avec Qwen.
3. Vérifier le fallback réel vers un fournisseur distant en cas d'indisponibilité locale.
4. Vérifier l'arrêt du processus détenu à la fermeture de MonAgent.
5. Mesurer la consommation mémoire et les performances.
6. Mettre à jour cette documentation avec les résultats réels.

10. Conclusion

L'intégration logicielle de "llama.cpp" dans MonAgent est implémentée et couverte par les tests automatisés.

Le fonctionnement hybride local/distant est préparé. La validation complète sur le téléphone reste une étape distincte, notamment en raison des contraintes de mémoire disponibles.
