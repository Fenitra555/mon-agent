from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def resolve_safe_path(path):
    """Interdit de sortir du répertoire du projet."""
    if Path(path).name == ".env" or Path(path).name.startswith(".env."):
        raise PermissionError("Accès aux secrets interdit.")

    if Path(path).name.endswith((".pem", ".key")):
        raise PermissionError("Accès aux fichiers de clés interdit.")

    target = (ROOT_DIR / path).resolve()

    try:
        target.relative_to(ROOT_DIR.resolve())
    except ValueError:
        raise PermissionError(
            "Accès refusé : chemin hors du projet."
        )

    return target


def read_file(path):
    try:
        target = resolve_safe_path(path)

        if not target.is_file():
            return "Erreur : fichier introuvable ou invalide."

        if target.stat().st_size > 100_000:
            return "Erreur : fichier trop volumineux (100 Ko maximum)."

        return target.read_text(encoding="utf-8")

    except Exception as error:
        return f"Erreur de lecture : {error}"


def write_file(path, content):
    try:
        target = resolve_safe_path(path)

        if target.exists() and not target.is_file():
            return "Erreur : la cible n'est pas un fichier."

        if len(content.encode("utf-8")) > 100_000:
            return "Erreur : contenu trop volumineux (100 Ko maximum)."

        if not target.parent.exists():
            return "Erreur : le dossier parent n'existe pas."

        print(f"\n[ÉCRITURE] {target.relative_to(ROOT_DIR)}")
        print(f"Taille : {len(content)} caractères")

        confirm = input("Autoriser cette écriture ? (o/N) ")
        if confirm.strip().lower() != "o":
            return "Écriture refusée par l'utilisateur."

        target.write_text(content, encoding="utf-8")
        return "Succès : fichier écrit."

    except Exception as error:
        return f"Erreur d'écriture : {error}"
