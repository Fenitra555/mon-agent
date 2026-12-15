"""Benchmark multi-modèles pour MonAgent."""
import argparse
import json
import time
from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from openai import OpenAI

from config import ROOT_DIR, REQUEST_TIMEOUT, get_provider_configs
from benchmarks.dataset import TASKS, EVALUATORS


SYSTEM_PROMPT = (
    "Réponds précisément à la demande. "
    "Pour les tâches de code, fournis uniquement le code dans un bloc "
    "```<langage>```. Pour les autres, sois concis."
)


def call_one(provider, model, task, max_tokens=1024):
    client = OpenAI(
        base_url=provider["base_url"],
        api_key=provider["api_key"],
        timeout=REQUEST_TIMEOUT,
        max_retries=0,
    )
    t0 = time.monotonic()
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task["prompt"]},
        ],
        max_tokens=max_tokens,
    )
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    content = ""
    usage = {}
    if resp.choices:
        content = resp.choices[0].message.content or ""
    if resp.usage:
        usage = {
            "prompt_tokens": resp.usage.prompt_tokens,
            "completion_tokens": resp.usage.completion_tokens,
        }
    return {"content": content, "elapsed_ms": elapsed_ms, "usage": usage}


def evaluate(task, response_text):
    return EVALUATORS[task["eval"]](response_text, **task["eval_args"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit-per-provider", type=int, default=1)
    parser.add_argument("--all-models", action="store_true")
    parser.add_argument("--provider")
    parser.add_argument("--task")
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--output")
    args = parser.parse_args()

    providers = [p for p in get_provider_configs() if p["enabled"]]
    if args.provider:
        providers = [p for p in providers if p["name"] == args.provider]
    tasks = TASKS
    if args.task:
        tasks = [t for t in tasks if t["id"] == args.task]

    results = []
    total = 0
    for provider in providers:
        models = provider["preferred"]
        if not args.all_models:
            models = models[: args.limit_per_provider]
        for model in models:
            print(f"\n=== {provider['name']} / {model} ===")
            for task in tasks:
                total += 1
                try:
                    r = call_one(provider, model, task, args.max_tokens)
                    ok, detail = evaluate(task, r["content"])
                except Exception as e:
                    r = {"content": "", "elapsed_ms": 0, "usage": {}}
                    ok, detail = False, f"{type(e).__name__}: {str(e)[:150]}"
                results.append({
                    "provider": provider["name"],
                    "model": model,
                    "task_id": task["id"],
                    "domain": task["domain"],
                    "level": task["level"],
                    "passed": bool(ok),
                    "elapsed_ms": r["elapsed_ms"],
                    "prompt_tokens": r["usage"].get("prompt_tokens"),
                    "completion_tokens": r["usage"].get("completion_tokens"),
                    "detail": detail,
                })
                mark = "PASS" if ok else "FAIL"
                print(f"  [{mark}] {task['id']:<20} {r['elapsed_ms']:>5} ms  {detail}")

    print("\n=== RÉSUMÉ ===")
    by_model = {}
    for res in results:
        by_model.setdefault((res["provider"], res["model"]), []).append(res)
    for (prov, model), rs in sorted(by_model.items()):
        passed = sum(r["passed"] for r in rs)
        total_m = len(rs)
        avg_ms = sum(r["elapsed_ms"] for r in rs) // max(total_m, 1)
        by_level = {}
        for r in rs:
            by_level.setdefault(r["level"], [0, 0])
            by_level[r["level"]][1] += 1
            if r["passed"]:
                by_level[r["level"]][0] += 1
        l_str = " ".join(
            f"L{lv}={p}/{t}" for lv, (p, t) in sorted(by_level.items())
        )
        print(f"{prov:<25} {model:<40} {passed:>2}/{total_m:<2} "
              f"{avg_ms:>5}ms  {l_str}")

    today = date.today().isoformat()
    output_dir = ROOT_DIR / "docs" / "benchmarks"
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = Path(args.output) if args.output else output_dir / f"{today}.json"
    payload = {"date": today, "total_calls": total, "results": results}
    out_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    latest = output_dir / "latest.json"
    latest.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nRésultats : {out_path}")
    print(f"Dernier   : {latest}")


if __name__ == "__main__":
    main()
