import logging
import os
import sys
from pathlib import Path

if len(sys.argv) > 1:
    name = sys.argv[1]
    project = Path.home() / "projects" / name
    if name in (".", "..") or Path(name).name != name or not project.is_dir():
        sys.exit(f"Projet introuvable dans ~/projects : {name}")
    os.environ["MONAGENT_WORKSPACE"] = str(project)
    print(f"Projet : {project}")

from config import APP_NAME, APP_VERSION, ROOT_DIR
from core.orchestrator import Orchestrator
from core.planner import needs_plan
from core.provider_manager import ProviderManager
from core.skill_context import load_skills
from tools.tool_manager import TOOLS, execute_tool
from tools.console import confirm, read_request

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
  /quota         Afficher les quotas restants
  /plan          Activer/désactiver le mode plan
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
            print(f"[{result['status']}] {result['provider']}")
            if result["model"]:
                print(f"       Modèle : {result['model']}")
            if result["error"]:
                print(f"       Erreur : {result['error']}")
    except KeyboardInterrupt:
        print("\n[Test interrompu]")


def _print_plan_result(plan_result):
    n = len(plan_result.get("subtasks", []))
    print(f"\n=== PLAN ({n} sous-tâches) ===")
    for st in plan_result.get("subtasks", []):
        prereq = ",".join(st.get("prerequisites", [])) or "-"
        print(
            f"  {st['id']} [c={st.get('complexity', 2)}] "
            f"prereq={prereq} : "
            f"{st.get('description', '')[:80]}"
        )
    print("\n=== RÉSULTATS ===")
    for r in plan_result.get("results", []):
        print(
            f"\n[{r['id']}] {r['state'].upper()} "
            f"model={r.get('model') or '?'}"
        )
        if r.get("error"):
            print(f"  erreur : {r['error']}")
        else:
            print(r.get("result", "")[:1000])
    if plan_result.get("error"):
        print("\n[PLAN] erreur :", plan_result["error"])


def _run_plan(agent, user_input):
    print("\n[PLAN] Décomposition de la demande (1 appel)...")
    plan = agent.make_plan(user_input)
    count = len(plan.subtasks)
    print(f"\n=== PLAN ({count} sous-tâche{'s' if count > 1 else ''}) ===")
    for st in plan.subtasks:
        prereq = ",".join(st.prerequisites) or "-"
        print(f"  {st.id} [c={st.complexity}] prereq={prereq} : "
              f"{st.description[:80]}")
    low, high = agent.estimate_calls(plan)
    print(f"\nAppels estimés : {low}, au maximum {high} (quota gratuit).")
    if not confirm("Exécuter ce plan ? (o/N) "):
        print("[Plan annulé]")
        return

    result = agent.execute_plan(plan)
    print("\n=== RÉSULTATS ===")
    for r in result.get("results", []):
        print(f"\n[{r['id']}] {r['state'].upper()} model={r.get('model') or '?'}")
        print(r["error"] if r.get("error") else r["result"][:1000])
    print("\n=== RÉPONSE FINALE ===\n" + agent.synthesize(result))


def main():
    print(f"""
========================================
       {APP_NAME} v{APP_VERSION}
       Agent IA Multi-LLM
========================================
""")

    manager = ProviderManager()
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
    plan_mode = False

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

            elif command == "/quota":
                print("\n=== QUOTAS LOCAUX ===")
                print(manager.quota.summary())
                continue

            elif command == "/plan":
                plan_mode = not plan_mode
                print(
                    "[OK] Mode plan :",
                    "activé" if plan_mode else "désactivé",
                )
                continue

            elif command == "/clear":
                agent.reset()
                print("[OK] Conversation réinitialisée.")
                continue

            elif command.startswith("/task"):
                parts = command.split()
                if len(parts) != 2:
                    print(
                        "Utilisation : "
                        "/task auto|general|coding|reasoning|fast"
                    )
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

            try:
                if plan_mode and needs_plan(user_input):
                    _run_plan(agent, user_input)
                    continue

                result = agent.ask(user_input, task=task_mode)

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


if __name__ == "__main__":
    main()
