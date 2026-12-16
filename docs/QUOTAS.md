# Quotas des fournisseurs gratuits (15/12/2026)

| Fournisseur | Limite principale | Limite secondaire | Source |
|---|---|---|---|
| Groq | 30 RPM / 1 000 RPD | 8 000 TPM / 200 000 TPD | console.groq.com |
| Gemini | Non publié | Non publié (visible AI Studio) | ai.google.dev |
| OpenRouter | 20 RPM / 50 RPD (`:free`) | 1 000 RPD si 10 crédits | openrouter.ai |
| Cohere | 20 RPM | 1 000 appels/mois (trial) | docs.cohere.com |
| Cloudflare Workers AI | 10 000 Neurons/jour | reset 00:00 UTC | developers.cloudflare.com |
| NVIDIA NIM | 40 RPM | pas de facturation/token | build.nvidia.com |

## Suivi local

`core/quota_manager.py` enregistre les appels par fournisseur dans
`logs/quota.json` (réinitialisé chaque jour à minuit local, et par mois
pour Cohere). La commande `/quota` dans `agent.py` affiche l'état.

Limites :
- Le compteur est indicatif : seuls les appels réellement effectués par
  MonAgent sont comptés (pas ceux du benchmark ni des tests manuels).
- Les échecs comptent aussi (OpenRouter les compte dans son quota).
- Les compteurs 429 renvoyés par les API restent la source de vérité.

## Bonnes pratiques

- Prioriser Groq et NVIDIA (quotas les plus généreux).
- Utiliser OpenRouter `:free` en secours uniquement (50 RPD).
- Réserver Cohere aux tâches ciblées (1 000/mois).
- Éviter `/test` et `scripts/benchmark.py` quand les quotas sont bas.
