import os
import unittest
from unittest.mock import patch

import config
from core.model_router import DEFAULT_ROUTING
from core.provider_manager import ProviderManager


def provider(name, configs):
    return next(p for p in configs if p["name"] == name)


class TestFreeModelsOnly(unittest.TestCase):

    def test_openrouter_refuses_paid_models(self):
        paid = [dict(p) for p in config.PROVIDERS]
        entry = provider("OpenRouter", paid)
        entry["preferred"] = ["openai/gpt-oss-120b", "x/model:free"]
        with patch.object(config, "PROVIDERS", paid):
            result = provider("OpenRouter", config.get_provider_configs())
        self.assertEqual(result["preferred"], ["x/model:free"])

        for name, model in DEFAULT_ROUTING:
            if name == "OpenRouter":
                self.assertTrue(model.endswith(":free"))

    def test_env_cannot_add_unverified_nvidia_model(self):
        with patch.dict(os.environ, {"NVIDIA_MODEL": "inconnu/modele"}):
            result = provider("NVIDIA", config.get_provider_configs())
        self.assertNotIn("inconnu/modele", result["preferred"])

    def test_router_cannot_add_model_outside_list(self):
        manager = ProviderManager()
        manager.providers = [
            {"name": "OpenRouter", "enabled": True, "preferred": []},
        ]
        self.assertEqual(manager._build_pairs("general"), [])


if __name__ == "__main__":
    unittest.main()
