"""Jeu de tâches et évaluateurs pour le benchmark MonAgent."""
import re
import subprocess
import sys

PYTHON_BLOCK_RE = re.compile(
    r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE
)
NUM_X_RE = re.compile(r"x\s*[=:]\s*(-?\d+)", re.IGNORECASE)
NUM_Y_RE = re.compile(r"y\s*[=:]\s*(-?\d+)", re.IGNORECASE)


def _norm(s):
    return re.sub(r"\s+", "", s.strip().lower())


def extract_python(text):
    blocks = PYTHON_BLOCK_RE.findall(text)
    if blocks:
        return blocks[-1]
    return text.strip()


def eval_python_exec(response, test_code, timeout=5):
    code = extract_python(response)
    if not code.strip():
        return False, "code vide"
    full = code + "\n\n" + test_code
    try:
        r = subprocess.run(
            [sys.executable, "-c", full],
            check=False, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, "timeout"
    if r.returncode == 0:
        return True, ""
    err = (r.stderr or r.stdout).strip()
    return False, err[-250:]


def eval_keywords(response, required=(), forbidden=()):
    text = _norm(response)
    missing = []
    for group in required:
        alts = [group] if isinstance(group, str) else group
        if not any(_norm(a) in text for a in alts):
            missing.append(alts)
    hits = [f for f in forbidden if _norm(f) in text]
    if missing or hits:
        return False, f"manque={missing} interdit={hits}"
    return True, ""


def eval_math_values(response, x, y):
    mx = NUM_X_RE.search(response)
    my = NUM_Y_RE.search(response)
    if not mx or not my:
        return False, "x ou y introuvable"
    return (int(mx.group(1)) == x and int(my.group(1)) == y), ""


EVALUATORS = {
    "python_exec": eval_python_exec,
    "keywords": eval_keywords,
    "math_values": eval_math_values,
}


TASKS = [
    {
        "id": "py_debug_mean",
        "domain": "python",
        "level": 2,
        "prompt": (
            "Voici une fonction Python buguée :\n"
            "```python\n"
            "def moyenne(valeurs):\n"
            "    return sum(valeurs) / (len(valeurs) - 1)\n"
            "```\n\n"
            "Elle doit retourner la moyenne arithmétique et lever "
            "ValueError sur liste vide. Réponds uniquement avec le code "
            "corrigé dans un bloc ```python```."
        ),
        "eval": "python_exec",
        "eval_args": {
            "test_code": (
                "assert moyenne([2,4,6]) == 4\n"
                "assert moyenne([10]) == 10\n"
                "try:\n"
                "    moyenne([])\n"
                "    raise AssertionError('pas de ValueError')\n"
                "except ValueError:\n"
                "    pass\n"
            ),
        },
    },
    {
        "id": "py_sum_even",
        "domain": "python",
        "level": 1,
        "prompt": (
            "Écris une fonction Python `somme_pairs(n)` qui retourne la "
            "somme des entiers pairs entre 1 et n inclus. Réponds uniquement "
            "avec le code dans un bloc ```python```."
        ),
        "eval": "python_exec",
        "eval_args": {
            "test_code": (
                "assert somme_pairs(6) == 12\n"
                "assert somme_pairs(7) == 12\n"
                "assert somme_pairs(1) == 0\n"
                "assert somme_pairs(0) == 0\n"
            ),
        },
    },
    {
        "id": "py_parse_kv",
        "domain": "python",
        "level": 2,
        "prompt": (
            "Écris une fonction `parse_kv(s)` qui parse 'a=1;b=2;c=3' en "
            "dict {'a':'1','b':'2','c':'3'}. Gère les espaces autour de ';' "
            "et '=', ignore les segments vides. Code uniquement dans "
            "```python```."
        ),
        "eval": "python_exec",
        "eval_args": {
            "test_code": (
                "assert parse_kv('a=1;b=2') == {'a':'1','b':'2'}\n"
                "assert parse_kv('a = 1 ; b = 2') == {'a':'1','b':'2'}\n"
                "assert parse_kv('') == {}\n"
                "assert parse_kv(';;a=1;;') == {'a':'1'}\n"
            ),
        },
    },
    {
        "id": "py_dedup",
        "domain": "python",
        "level": 1,
        "prompt": (
            "Écris `dedup(l)` qui retourne la liste sans doublons en "
            "préservant l'ordre d'apparition. Code uniquement dans "
            "```python```."
        ),
        "eval": "python_exec",
        "eval_args": {
            "test_code": (
                "assert dedup([1,2,1,3]) == [1,2,3]\n"
                "assert dedup([]) == []\n"
                "assert dedup(['a','a','b']) == ['a','b']\n"
            ),
        },
    },
    {
        "id": "math_linear",
        "domain": "math",
        "level": 2,
        "prompt": (
            "Résous : 2x + y = 8 et x - y = 1. "
            "Réponds sur le format exact 'x=<nombre>, y=<nombre>'."
        ),
        "eval": "math_values",
        "eval_args": {"x": 3, "y": 2},
    },
    {
        "id": "reasoning_compare",
        "domain": "reasoning",
        "level": 3,
        "prompt": (
            "Compare tri fusion (merge sort) et tri rapide (quicksort) "
            "en 3 points : complexité moyenne, stabilité, cas défavorable. "
            "Réponse concise, sans code."
        ),
        "eval": "keywords",
        "eval_args": {
            "required": [
                ["o(n log n)", "n log n"],
                ["stable", "stabilité", "stabilite"],
                ["o(n^2)", "o(n²)", "n^2", "quadratique"],
            ],
        },
    },
    {
        "id": "security_xss",
        "domain": "security",
        "level": 3,
        "prompt": (
            "Analyse ce code et identifie la vulnérabilité principale et le "
            "correctif recommandé :\n"
            "```python\n"
            "@app.route('/hello')\n"
            "def hello():\n"
            "    name = request.args.get('name', '')\n"
            "    return f'<h1>Bonjour {name}</h1>'\n"
            "```\nRéponse concise."
        ),
        "eval": "keywords",
        "eval_args": {
            "required": [
                ["xss", "cross-site", "cross site", "injection html"],
                ["escape", "échapp", "echapp", "html.escape", "sanitiz"],
            ],
        },
    },
    {
        "id": "sql_group_case",
        "domain": "sql",
        "level": 2,
        "prompt": (
            "Table `users(id, name, age, created_at)`. Écris la requête SQL "
            "qui retourne le nombre d'utilisateurs par tranche d'âge "
            "(<18, 18-64, 65+), trié par tranche croissante. Réponse "
            "uniquement avec la requête, dans un bloc ```sql```."
        ),
        "eval": "keywords",
        "eval_args": {
            "required": [
                "group by",
                ["case when", "case "],
                "users",
            ],
        },
    },
    {
        "id": "rust_ownership",
        "domain": "rust",
        "level": 3,
        "prompt": (
            "Explique pourquoi ce code Rust ne compile pas et comment le "
            "corriger :\n"
            "```rust\n"
            "fn main() {\n"
            "    let s = String::from(\"hello\");\n"
            "    let t = s;\n"
            "    println!(\"{}\", s);\n"
            "}\n"
            "```\nRéponse concise avec correction."
        ),
        "eval": "keywords",
        "eval_args": {
            "required": [
                ["move", "déplac", "deplac", "moved"],
                ["clone", "borrow", "&s", "référence", "reference"],
            ],
        },
    },
    {
        "id": "js_off_by_one",
        "domain": "web",
        "level": 2,
        "prompt": (
            "Ce code JS a un bug :\n"
            "```js\n"
            "function sum(items) {\n"
            "  let total = 0;\n"
            "  for (let i = 1; i <= items.length; i++) {\n"
            "    total += items[i];\n"
            "  }\n"
            "  return total;\n"
            "}\n"
            "```\n"
            "Explique le bug et donne la version corrigée."
        ),
        "eval": "keywords",
        "eval_args": {
            "required": [
                ["i = 0", "i=0", "index 0", "partir de 0"],
                ["i < items.length", "i<items.length"],
            ],
        },
    },
]
