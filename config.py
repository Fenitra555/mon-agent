import os
from pathlib import Path
from dotenv import dotenv_values

ROOT_DIR = Path(__file__).resolve().parent
ENV_PATH = ROOT_DIR / ".env"

_LOADED_ENV_FILE_KEYS: set[str] = set()


def reload_env():
    """Recharge .env sans casser si une clé ou le fichier disparaît."""
    values = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}

    for key in list(_LOADED_ENV_FILE_KEYS):
        if key not in values:
            os.environ.pop(key, None)
            _LOADED_ENV_FILE_KEYS.discard(key)

    for key, value in values.items():
        if value is not None:
            os.environ[key] = value
            _LOADED_ENV_FILE_KEYS.add(key)


reload_env()

APP_NAME = "MonAgent"
APP_VERSION = "0.4.1"

REQUEST_TIMEOUT = 60
MAX_TOOL_ROUNDS = 10
MAX_TOOL_CALLS = 10
MAX_HISTORY_MESSAGES = 40
MAX_RESPONSE_TOKENS = 4096

PROVIDERS = [
    {
        "name": "Groq",
        "env_key": "GROQ_API_KEY",
        "base_url": "https://api.groq.com/openai/v1",
        "preferred": [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
        ],
    },
    {
        "name": "Gemini",
        "env_key": "GEMINI_API_KEY",
        "base_url": (
            "https://generativelanguage.googleapis.com/"
            "v1beta/openai/"
        ),
        "preferred": [
            "gemini-3.5-flash-lite",
        ],
    },
    {
        "name": "Cloudflare Workers AI",
        "env_key": "CLOUDFLARE_API_TOKEN",
        "account_id_env": "CLOUDFLARE_ACCOUNT_ID",
        "base_url_template": (
            "https://api.cloudflare.com/client/v4/accounts/"
            "{account_id}/ai/v1"
        ),
        "preferred": [
            "@cf/zai-org/glm-4.7-flash",
            "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
        ],
    },
    {
        "name": "Cohere",
        "env_key": "COHERE_API_KEY",
        "base_url": "https://api.cohere.ai/compatibility/v1",
        "preferred": [
            "command-a-03-2025",
            "command-r-plus-08-2024",
        ],
    },
    {
        "name": "OpenRouter",
        "env_key": "OPEN_ROUTER_API_KEY",
        "base_url": "https://openrouter.ai/api/v1",
        "preferred": [
            "openai/gpt-oss-120b",
            "meta-llama/llama-3.3-70b-instruct:free",
        ],
    },
    {
        "name": "NVIDIA",
        "env_key": "NVIDIA_API_KEY",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "preferred_env": [
            "NVIDIA_MODEL",
            "NVIDIA_FAST_MODEL",
        ],
        "preferred": [
            "meta/llama-3.3-70b-instruct",
            "meta/llama-3.1-8b-instruct",
        ],
    },
]


def get_provider_configs():
    """Construit la config à partir de .env sans jamais planter."""
    result = []

    for original in PROVIDERS:
        provider = {
            key: (list(value) if isinstance(value, list) else value)
            for key, value in original.items()
            if key not in (
                "preferred_env",
                "account_id_env",
                "base_url_template",
            )
        }

        api_key = os.getenv(provider["env_key"], "").strip()
        provider["api_key"] = api_key
        provider["enabled"] = bool(api_key)

        if "account_id_env" in original:
            account_id = os.getenv(
                original["account_id_env"], ""
            ).strip()
            provider["enabled"] = (
                provider["enabled"] and bool(account_id)
            )
            provider["base_url"] = (
                original["base_url_template"].format(
                    account_id=account_id
                )
            )
        else:
            provider["base_url"] = original.get("base_url", "")

        preferred = []
        for env_name in original.get("preferred_env", []):
            value = os.getenv(env_name, "").strip()
            if value and value not in preferred:
                preferred.append(value)

        for model in original.get("preferred", []):
            if model not in preferred:
                preferred.append(model)

        provider["preferred"] = preferred
        result.append(provider)

    return result


def get_system_status():
    providers = get_provider_configs()
    return {
        "total": len(providers),
        "enabled": sum(p["enabled"] for p in providers),
        "disabled": sum(not p["enabled"] for p in providers),
    }
