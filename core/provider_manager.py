import logging
from openai import OpenAI

from config import (
    get_provider_configs,
    reload_env,
    REQUEST_TIMEOUT,
)
from core.model_router import ModelRouter
from core.local_server import LocalServerManager

logger = logging.getLogger("MonAgent.Providers")

TASK_LEVEL = {
    "fast": 1,
    "general": 2,
    "coding": 2,
    "reasoning": 3,
}


class ProviderManager:

    def __init__(self):
        self.providers = get_provider_configs()
        self.clients = {}
        self.last_errors = []
        self.router = ModelRouter()
        self.local_server = LocalServerManager()

    def refresh(self):
        """Recharge .env, les fournisseurs et le routeur."""
        reload_env()
        new_providers = get_provider_configs()

        for client in self.clients.values():
            try:
                client.close()
            except Exception:
                logger.warning("Erreur lors de la fermeture d'un client API.")

        self.clients.clear()

        try:
            self.local_server.close()
        except Exception:
            logger.warning("Erreur lors de la fermeture du serveur local.")

        self.local_server = LocalServerManager()
        self.providers = new_providers
        self.last_errors = []
        self.router = ModelRouter()

    @staticmethod
    def _is_local_provider(provider):
        return (
            provider.get("local", False)
            or provider.get("name") == "Local llama.cpp"
        )

    def _prepare_provider(self, provider):
        """Démarre le serveur uniquement pour le fournisseur local."""
        if self._is_local_provider(provider):
            self.local_server.start()

    def close(self):
        """Ferme les clients et le serveur lancé par cette instance."""
        for client in self.clients.values():
            try:
                client.close()
            except Exception:
                logger.warning("Erreur lors de la fermeture d'un client API.")
        self.clients.clear()
        try:
            self.local_server.close()
        except Exception:
            logger.warning("Erreur lors de la fermeture du serveur local.")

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

    def _build_pairs(self, task="general"):
        """Liste ordonnée de (provider_dict, model) selon le routeur."""
        level = TASK_LEVEL.get((task or "general").lower(), 2)
        active = {
            p["name"]: p
            for p in self.providers
            if p.get("enabled")
        }

        if not active:
            return []

        pairs = []
        seen = set()

        # Priorité au routeur (mesures réelles du benchmark)
        for r in self.router.route(level=level):
            pname = r["provider"]
            if pname not in active:
                continue
            provider = active[pname]
            model = r["model"]
            preferred = provider.get("preferred", [])
            if model not in preferred:
                continue
            key = (pname, model)
            if key not in seen:
                pairs.append((provider, model))
                seen.add(key)

        # Complément : tous les autres modèles préférés non retenus
        for provider in active.values():
            for model in provider.get("preferred", []):
                key = (provider["name"], model)
                if key not in seen:
                    pairs.append((provider, model))
                    seen.add(key)

        return pairs

    def get_candidates(self, task="general"):
        """Fournisseurs actifs ordonnés par le routeur (dédoublonnés)."""
        providers, seen = [], set()
        for provider, _model in self._build_pairs(task):
            if provider["name"] not in seen:
                providers.append(provider)
                seen.add(provider["name"])
        return providers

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
        pairs = self._build_pairs(task)

        if not pairs:
            raise RuntimeError("Aucun fournisseur API actif.")

        self.last_errors = []
        broken_providers = set()

        for provider, model in pairs:
            pname = provider["name"]
            if pname in broken_providers:
                continue

            try:
                self._prepare_provider(provider)
                client = self.get_client(provider)
                logger.info("Tentative : %s / %s", pname, model)
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    **kwargs,
                )

                if not response.choices:
                    raise RuntimeError("Réponse API sans choix.")

                message = response.choices[0].message
                logger.info("Succès : %s / %s", pname, model)
                return {
                    "message": message,
                    "provider": pname,
                    "model": model,
                    "usage": response.usage,
                }

            except Exception as error:
                status = self._status_code(error)
                self.last_errors.append({
                    "provider": pname,
                    "model": model,
                    "status_code": status,
                    "error": type(error).__name__,
                    "details": str(error)[:300],
                })
                logger.warning(
                    "Échec %s / %s (status=%s) : %s",
                    pname, model, status, type(error).__name__,
                )
                if status in (401, 403):
                    broken_providers.add(pname)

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
            name = provider["name"]

            if not provider.get("enabled"):
                results.append({
                    "provider": name,
                    "status": "SKIP",
                    "model": None,
                    "error": "Configuration indisponible",
                })
                continue

            models = provider.get("preferred", [])
            if not models:
                results.append({
                    "provider": name,
                    "status": "ERROR",
                    "model": None,
                    "error": "Aucun modèle configuré",
                })
                continue

            success = False
            last_error = None

            for model in models:
                try:
                    self._prepare_provider(provider)
                    client = self.get_client(provider)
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
                        "provider": name,
                        "status": "OK",
                        "model": model,
                        "error": None,
                    })
                    success = True
                    break

                except Exception as error:
                    status = self._status_code(error)
                    last_error = (
                        f"{type(error).__name__} (status={status})"
                        if status else type(error).__name__
                    )
                    if status in (401, 403):
                        break

            if not success:
                results.append({
                    "provider": name,
                    "status": "ERROR",
                    "model": None,
                    "error": last_error,
                })

        return results
