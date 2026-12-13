import logging
from openai import OpenAI
from config import get_provider_configs, REQUEST_TIMEOUT

logger = logging.getLogger("MonAgent.Providers")


# Ordre de priorité selon la nature du travail.
TASK_ROUTING = {'general': ['Groq', 'Gemini', 'Cloudflare Workers AI'], 'coding': ['Groq', 'Gemini', 'Cloudflare Workers AI'], 'reasoning': ['Groq', 'Gemini', 'Cloudflare Workers AI'], 'fast': ['Groq', 'Gemini', 'Cloudflare Workers AI']}

class ProviderManager:

    def __init__(self):
        self.providers = get_provider_configs()
        self.clients = {}
        self.last_errors = []

    def refresh(self):
        """Recharge la configuration des fournisseurs."""
        self.providers = get_provider_configs()
        self.clients.clear()

    def get_client(self, provider):
        """Crée et met en cache le client API."""
        name = provider["name"]

        if name not in self.clients:
            self.clients[name] = OpenAI(
                base_url=provider["base_url"],
                api_key=provider["api_key"],
                timeout=REQUEST_TIMEOUT,
                max_retries=0,
            )

        return self.clients[name]

    def get_candidates(self, task="general"):
        """Retourne les fournisseurs actifs dans le bon ordre."""
        order = TASK_ROUTING.get(
            task.lower(),
            TASK_ROUTING["general"]
        )

        active = {
            p["name"]: p
            for p in self.providers
            if p["enabled"]
        }

        names = [n for n in order if n in active]
        names += [n for n in active if n not in names]
        return [active[n] for n in names]

    def get_status(self):
        """Retourne un état sans exposer les clés."""
        return [
            {
                "name": p["name"],
                "enabled": p["enabled"],
                "models": len(p["preferred"]),
            }
            for p in self.providers
        ]

    def complete(self, messages, task="general", **kwargs):
        """
        Envoie une requête à un modèle.
        En cas d'échec, essaie les autres modèles
        puis les autres fournisseurs.
        """

        candidates = self.get_candidates(task)

        if not candidates:
            raise RuntimeError(
                "Aucun fournisseur API actif."
            )

        self.last_errors = []

        for provider in candidates:
            client = self.get_client(provider)

            for model in provider["preferred"]:

                try:
                    logger.info(
                        "Tentative : %s / %s",
                        provider["name"],
                        model
                    )

                    response = client.chat.completions.create(
                        model=model,
                        messages=messages,
                        **kwargs
                    )

                    if not response.choices:
                        raise RuntimeError(
                            "Réponse API sans choix."
                        )

                    message = response.choices[0].message

                    logger.info(
                        "Succès : %s / %s",
                        provider["name"],
                        model
                    )

                    return {
                        "message": message,
                        "provider": provider["name"],
                        "model": model,
                        "usage": response.usage,
                    }

                except Exception as error:
                    error_info = {
                        "provider": provider["name"],
                        "model": model,
                        "error": type(error).__name__,
                        "details": str(error)[:300],
                    }

                    self.last_errors.append(error_info)

                    logger.warning(
                        "Échec %s / %s : %s",
                        provider["name"],
                        model,
                        type(error).__name__
                    )

                    if getattr(error, "status_code", None) == 401:
                        break

        summary = "; ".join(
            f"{e['provider']}/{e['model']}: {e['error']}"
            for e in self.last_errors
        )

        raise RuntimeError(
            "Tous les modèles disponibles ont échoué. "
            + summary
        )

    def test_connections(self):
        """Teste chaque fournisseur indépendamment."""
        results = []

        for provider in self.providers:

            if not provider["enabled"]:
                results.append({
                    "provider": provider["name"],
                    "status": "SKIP",
                    "model": None,
                    "error": "Clé API indisponible",
                })
                continue

            client = self.get_client(provider)
            success = False
            last_error = None

            for model in provider["preferred"]:
                try:
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {
                                "role": "user",
                                "content": "Réponds uniquement OK."
                            }
                        ],
                        max_tokens=20,
                    )

                    if not response.choices:
                        raise RuntimeError("Réponse vide")

                    results.append({
                        "provider": provider["name"],
                        "status": "OK",
                        "model": model,
                        "error": None,
                    })

                    success = True
                    break

                except Exception as error:
                    last_error = type(error).__name__

            if not success:
                results.append({
                    "provider": provider["name"],
                    "status": "ERROR",
                    "model": None,
                    "error": last_error,
                })

        return results
