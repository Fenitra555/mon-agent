import logging
from openai import OpenAI

from config import (
    get_provider_configs,
    reload_env,
    REQUEST_TIMEOUT,
)

logger = logging.getLogger("MonAgent.Providers")

TASK_ROUTING = {
    "general": [
        "Groq",
        "Gemini",
        "Cloudflare Workers AI",
        "OpenRouter",
        "Cohere",
        "NVIDIA",
    ],
    "coding": [
        "Groq",
        "Cloudflare Workers AI",
        "OpenRouter",
        "Gemini",
        "Cohere",
        "NVIDIA",
    ],
    "reasoning": [
        "Gemini",
        "Groq",
        "OpenRouter",
        "NVIDIA",
        "Cloudflare Workers AI",
        "Cohere",
    ],
    "fast": [
        "Groq",
        "Gemini",
        "Cloudflare Workers AI",
        "NVIDIA",
        "OpenRouter",
        "Cohere",
    ],
}


class ProviderManager:

    def __init__(self):
        self.providers = get_provider_configs()
        self.clients = {}
        self.last_errors = []

    def refresh(self):
        """Recharge .env et la configuration des fournisseurs."""
        reload_env()
        self.providers = get_provider_configs()
        self.clients.clear()
        self.last_errors = []

    def get_client(self, provider):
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
        order = TASK_ROUTING.get(
            (task or "general").lower(),
            TASK_ROUTING["general"],
        )
        active = {
            p["name"]: p
            for p in self.providers
            if p.get("enabled")
        }
        names = [n for n in order if n in active]
        names += [n for n in active if n not in names]
        return [active[n] for n in names]

    def get_status(self):
        return [
            {
                "name": p["name"],
                "enabled": bool(p.get("enabled")),
                "models": len(p.get("preferred", [])),
            }
            for p in self.providers
        ]

    @staticmethod
    def _status_code(error):
        status = getattr(error, "status_code", None)
        if status is None:
            response = getattr(error, "response", None)
            status = getattr(response, "status_code", None)
        return status

    def complete(self, messages, task="general", **kwargs):
        candidates = self.get_candidates(task)

        if not candidates:
            raise RuntimeError("Aucun fournisseur API actif.")

        self.last_errors = []

        for provider in candidates:
            if not provider.get("preferred"):
                continue

            client = self.get_client(provider)

            for model in provider["preferred"]:
                try:
                    logger.info(
                        "Tentative : %s / %s",
                        provider["name"],
                        model,
                    )
                    response = client.chat.completions.create(
                        model=model,
                        messages=messages,
                        **kwargs,
                    )

                    if not response.choices:
                        raise RuntimeError("Réponse API sans choix.")

                    message = response.choices[0].message
                    logger.info(
                        "Succès : %s / %s",
                        provider["name"],
                        model,
                    )
                    return {
                        "message": message,
                        "provider": provider["name"],
                        "model": model,
                        "usage": response.usage,
                    }

                except Exception as error:
                    status = self._status_code(error)
                    self.last_errors.append({
                        "provider": provider["name"],
                        "model": model,
                        "status_code": status,
                        "error": type(error).__name__,
                        "details": str(error)[:300],
                    })
                    logger.warning(
                        "Échec %s / %s (status=%s) : %s",
                        provider["name"],
                        model,
                        status,
                        type(error).__name__,
                    )

                    # Clé invalide/refusée : inutile d'essayer
                    # les autres modèles de ce fournisseur.
                    if status in (401, 403):
                        break

                    # 400/404/429/5xx/timeout/réseau :
                    # on tente le modèle ou fournisseur suivant.
                    continue

        summary = "; ".join(
            f"{e['provider']}/{e['model']} "
            f"(status={e['status_code']}): {e['error']}"
            for e in self.last_errors
        )
        raise RuntimeError(
            "Tous les modèles disponibles ont échoué. " + summary
        )

    def test_connections(self):
        results = []

        for provider in self.providers:
            if not provider["enabled"]:
                results.append({
                    "provider": provider["name"],
                    "status": "SKIP",
                    "model": None,
                    "error": "Clé API ou configuration indisponible",
                })
                continue

            if not provider.get("preferred"):
                results.append({
                    "provider": provider["name"],
                    "status": "ERROR",
                    "model": None,
                    "error": "Aucun modèle configuré",
                })
                continue

            client = self.get_client(provider)
            success = False
            last_error = None

            for model in provider["preferred"]:
                try:
                    response = client.chat.completions.create(
                        model=model,
                        messages=[{
                            "role": "user",
                            "content": "Réponds uniquement OK.",
                        }],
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
                    status = self._status_code(error)
                    if status:
                        last_error = (
                            f"{type(error).__name__} (status={status})"
                        )
                    else:
                        last_error = type(error).__name__

                    if status in (401, 403):
                        break

            if not success:
                results.append({
                    "provider": provider["name"],
                    "status": "ERROR",
                    "model": None,
                    "error": last_error,
                })

        return results
