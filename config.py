
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent

load_dotenv(ROOT_DIR / ".env", override=False)

APP_NAME = "MonAgent"
APP_VERSION = "2.0.0"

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
            "llama-3.3-70b-versatile",
        ],
        "skip_model_list": False,
    },
{
        "name": "Gemini",
        "env_key": "GEMINI_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "preferred": [
            "gemini-3-flash-preview",
            "gemini-2.5-flash",
            "gemini-2.5-flash-lite",
        ],
        "skip_model_list": False,
    },
{
        "name": "Cloudflare Workers AI",
        "env_key": "CLOUDFLARE_API_TOKEN",
        "base_url": (
            "https://api.cloudflare.com/client/v4/accounts/"
            + os.getenv("CLOUDFLARE_ACCOUNT_ID", "")
            + "/ai/v1"
        ),
        "preferred": [
            "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
            "@cf/qwen/qwen2.5-coder-32b-instruct",
        ],
        "skip_model_list": False,
    }
]

def get_provider_configs():
    """Retourne les fournisseurs avec leur disponibilité."""
    result = []

    for original in PROVIDERS:
        provider = original.copy()
        provider["api_key"] = os.getenv(
            provider["env_key"], ""
        ).strip()

        provider["enabled"] = bool(provider["api_key"])

        if provider["name"] == "Cloudflare Workers AI":
            provider["enabled"] = (
                provider["enabled"]
                and bool(os.getenv("CLOUDFLARE_ACCOUNT_ID"))
            )

        result.append(provider)

    return result


def get_system_status():
    providers = get_provider_configs()

    return {
        "total": len(providers),
        "enabled": sum(p["enabled"] for p in providers),
        "disabled": sum(not p["enabled"] for p in providers),
    }
