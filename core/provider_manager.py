import logging
import time

from openai import OpenAI

from config import (
    REQUEST_TIMEOUT,
    get_provider_configs,
    reload_env,
)
from core.model_router import ModelRouter
from core.quota_manager import QuotaManager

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
        self.cooldowns = {}  # (fournisseur, modèle) -> fin de pause
        self.quota = QuotaManager()

    def refresh(self):
        """Recharge .env, les fournisseurs et le routeur."""
        reload_env()
        new_providers = get_provider_configs()

        for client in self.clients.values():
            try:
                client.close()
            except Exception:
                logger.warning("Erreur fermeture client API.")

        self.clients.clear()
        self.providers = new_providers
        self.last_errors = []
        self.router = ModelRouter()
        self.cooldowns = {}  # (fournisseur, modèle) -> fin de pause

    def close(self):
        """Ferme les clients HTTP ouverts."""
        for client in self.clients.values():
            try:
                client.close()
            except Exception:
                logger.warning("Erreur fermeture client API.")
        self.clients.clear()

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
        if isinstance(task, int) and not isinstance(task, bool):
            level = max(1, min(4, task))
        else:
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

        for r in self.router.route(level=level):
            pname = r["provider"]
            if pname not in active:
                continue
            provider = active[pname]
            model = r["model"]
            if model not in provider.get("preferred", []):
                continue
            key = (pname, model)
            if key not in seen:
                pairs.append((provider, model))
                seen.add(key)

        for provider in active.values():
            for model in provider.get("preferred", []):
                key = (provider["name"], model)
                if key not in seen:
                    pairs.append((provider, model))
                    seen.add(key)

        return pairs

    def get_candidates(self, task="general"):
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

    @staticmethod
    def _retry_delay(error):
        """Durée de pause demandée par l'API, entre 1 s et 1 h."""
        try:
            value = error.response.headers.get("retry-after")
            return min(max(float(value), 1.0), 3600.0)
        except (AttributeError, TypeError, ValueError):
            return 60.0

    def complete(self, messages, task="general", **kwargs):
        pairs = self._build_pairs(task)

        if not pairs:
            raise RuntimeError("Aucun fournisseur API actif.")

        self.last_errors = []
        broken_providers = set()

        now = time.monotonic()
        ready = [
            (p, m) for p, m in pairs
            if self.cooldowns.get((p["name"], m), 0) <= now
        ]
        pairs = ready or pairs  # tout en pause : on essaie quand même

        for provider, model in pairs:
            pname = provider["name"]
            if pname in broken_providers:
                continue

            allowed, reason = self.quota.can_use(pname)
            if not allowed:
                logger.warning(
                    'Quota bloquant %s : %s', pname, reason
                )
                self.last_errors.append({
                    'provider': pname, 'model': model,
                    'status_code': None,
                    'error': 'QuotaExceeded',
                    'details': reason,
                })
                continue

            try:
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
                self.quota.record(pname)
                logger.info("Succès : %s / %s", pname, model)
                return {
                    "message": message,
                    "provider": pname,
                    "model": model,
                    "usage": response.usage,
                }

            except Exception as error:
                self.quota.record(pname)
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
                elif status == 429:
                    delay = self._retry_delay(error)
                    self.cooldowns[(pname, model)] = time.monotonic() + delay
                    logger.info("Pause %s / %s : %.0f s", pname, model, delay)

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
                allowed, reason = self.quota.can_use(name)
                if not allowed:
                    last_error = reason
                    continue
                try:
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
                    self.quota.record(name)

                    results.append({
                        "provider": name,
                        "status": "OK",
                        "model": model,
                        "error": None,
                    })
                    success = True
                    break

                except Exception as error:
                    self.quota.record(name)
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
