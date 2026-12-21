"""Vérifie la conformité des clés API et la connectivité réseau,
sans jamais afficher une clé. À lancer depuis ~/mon-agent :
    python scripts/check_env.py
"""
import socket
import sys
from urllib.parse import urlparse

sys.path.insert(0, ".")
from config import get_provider_configs

FIELDS = ("api_key", "account_id")


def check_key(name, value):
    """Renvoie une liste de défauts, jamais la valeur elle-même."""
    if not value:
        return ["absente"]
    problems = []
    if value != value.strip():
        problems.append("espace en début ou fin")
    if value[0] in "'\"" or value[-1] in "'\"":
        problems.append("guillemet autour de la valeur")
    if len(value) < 15:
        problems.append(f"semble courte ({len(value)} caractères)")
    if "\n" in value or "\r" in value:
        problems.append("saut de ligne dans la valeur")
    return problems


def check_network(url, timeout=3.0):
    host = urlparse(url).hostname
    if not host:
        return f"URL illisible : {url}"
    try:
        socket.getaddrinfo(host, 443)
    except socket.gaierror as error:
        return f"DNS échoue pour {host} : {error}"
    try:
        with socket.create_connection((host, 443), timeout=timeout):
            return None
    except OSError as error:
        return f"TCP échoue vers {host} : {error}"


def main():
    providers = get_provider_configs()
    worst = 0

    for provider in providers:
        name = provider["name"]
        print(f"\n== {name} ==")

        if not provider.get("enabled"):
            print("  clé absente ou vide (fournisseur désactivé)")
            worst = max(worst, 1)
            continue

        any_problem = False
        for field in FIELDS:
            if field not in provider:
                continue
            problems = check_key(name, provider.get(field, ""))
            if problems:
                any_problem = True
                print(f"  {field} : {', '.join(problems)}")
        if not any_problem:
            print("  clé(s) : format correct")

        base_url = provider.get("base_url")
        if base_url:
            error = check_network(base_url)
            if error:
                print(f"  réseau : {error}")
                worst = max(worst, 2)
            else:
                print("  réseau : connexion TCP OK")

    sys.exit(worst)


if __name__ == "__main__":
    main()
