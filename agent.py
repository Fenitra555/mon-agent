import logging
import sys
import os
from pathlib import Path

# Doit précéder l'import des outils, qui fixent l'espace de travail.
if len(sys.argv) > 1:
    name = sys.argv[1]
    project = Path.home() / "projects" / name
    if name in (".", "..") or Path(name).name != name or not project.is_dir():
        sys.exit(f"Projet introuvable dans ~/projects : {name}")
    os.environ["MONAGENT_WORKSPACE"] = str(project)
    print(f"Projet : {project}")

from config import APP_NAME, APP_VERSION, ROOT_DIR
from core.orchestrator import Orchestrator
from core.provider_manager import ProviderManager
from core.skill_context import load_skills
from tools.tool_manager import TOOLS, execute_tool
from tools.console import read_request


# Configuration des journaux
(ROOT_DIR / "logs").mkdir(exist_ok=True)
console = logging.StreamHandler(sys.stderr)
console.setLevel(logging.WARNING)
console.addFilter(lambda record: not record.exc_info)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(ROOT_DIR / "logs" / "agent.log", encoding="utf-8"),
        console,
    ],
)
# Ces bibliothèques journalisent les URL (dont l'ID de compte).
for name in ("httpx", "httpx2", "httpcore", "openai"):
    logging.getLogger(name).setLevel(logging.WARNING)

logger = logging.getLogger("MonAgent")


def print_help():
    print("""
=== COMMANDES MONAGENT ===

  /help          Afficher cette aide
  /status        État des fournisseurs
  /test          Tester réellement les API
  /reload        Recharger .env et les fournisseurs
  /clear         Réinitialiser la conversation

  /task auto     Routage automatique
  /task general  Tâches générales
  /task coding   Développement logiciel
  /task reasoning Raisonnement
  /task fast     Réponses rapides

  /exit          Quitter l'agent

Toute autre saisie est transmise au modèle.
""")


def show_status(manager):
    print("\n=== FOURNISSEURS ===")

    for provider in manager.get_status():
        status = "ACTIF" if provider["enabled"] else "INACTIF"

        print(
            f"{provider['name']:<25} "
            f"{status:<10} "
            f"{provider['models']} modèles candidats"
        )


def test_providers(manager):
    print("\n=== TEST RÉEL DES API ===")
    print("Chaque fournisseur sera interrogé indépendamment.\n")

    try:
        results = manager.test_connections()

        for result in results:
            print(
                f"[{result['status']}] "
                f"{result['provider']}"
            )

            if result["model"]:
                print(f"       Modèle : {result['model']}")

            if result["error"]:
                print(f"       Erreur : {result['error']}")

    except KeyboardInterrupt:
        print("\n[Test interrompu]")


def main():
    print(f"""
========================================
       {APP_NAME} v{APP_VERSION}
       Agent IA Multi-LLM
========================================
""")

    manager = ProviderManager()
    try:

        agent = Orchestrator(
            provider_manager=manager,
            tool_executor=execute_tool,
            tools=TOOLS,
            skill_loader=load_skills,
        )

        status = manager.get_status()
        enabled = sum(p["enabled"] for p in status)

        print(f"Fournisseurs actifs : {enabled}/{len(status)}")
        print("Orchestrateur : opérationnel")
        print("Outils locaux :", len(TOOLS))
        print("\nTape /help pour afficher les commandes.")

        task_mode = None

        while True:
            try:
                user_input = read_request("\nVous > ").strip()

                if not user_input:
                    continue

                command = user_input.lower()

                if command in ("/exit", "exit", "quit"):
                    print("\nFermeture de MonAgent.")
                    break

                elif command in ("/help", "help"):
                    print_help()
                    continue

                elif command == "/status":
                    show_status(manager)
                    continue

                elif command == "/test":
                    test_providers(manager)
                    continue

                elif command == "/reload":
                    manager.refresh()
                    print("[OK] Configuration .env rechargée.")
                    show_status(manager)
                    continue

                elif command == "/clear":
                    agent.reset()
                    print("[OK] Conversation réinitialisée.")
                    continue

                elif command.startswith("/task"):
                    parts = command.split()

                    if len(parts) != 2:
                        print("Utilisation : /task auto|general|coding|reasoning|fast")
                        continue

                    selected = parts[1]

                    if selected == "auto":
                        task_mode = None
                        print("[OK] Routage automatique activé.")

                    elif selected in (
                        "general", "coding", "reasoning", "fast"
                    ):
                        task_mode = selected
                        print(f"[OK] Mode sélectionné : {selected}")

                    else:
                        print("Mode inconnu.")
                    continue

                # Transmission au modèle
                try:
                    result = agent.ask(
                        user_input,
                        task=task_mode,
                    )

                    print(
                        f"\nAgent [{result['provider']} / "
                        f"{result['model']}]"
                    )

                    print(f"Tâche : {result['task']}")
                    print("Skills :", ", ".join(result["skills"]) or "aucun")
                    print(f"Outils utilisés : {result['tool_calls']}")
                    print("\n" + result["content"])

                except KeyboardInterrupt:
                    print("\n[Interruption de la requête]")

                except Exception as error:
                    logger.exception("Erreur pendant la conversation")

                    print(
                        "\n[ERREUR] Impossible de traiter la demande : "
                        f"{type(error).__name__}: {error}"
                    )

            except KeyboardInterrupt:
                print("\n\nUtilise /exit pour quitter.")

            except EOFError:
                print("\nFin de l'entrée. Fermeture.")
                break

            except Exception as error:
                logger.exception("Erreur principale")
                print(f"[ERREUR] {type(error).__name__}: {error}")

    finally:
        manager.close()


if __name__ == "__main__":
    main()
