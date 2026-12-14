"""Saisie dans le terminal."""
import select
import sys
import termios


def read_request(prompt):
    """Regroupe un collage de plusieurs lignes en une seule demande."""
    lines = [input(prompt)]
    try:
        while sys.stdin.isatty() and select.select([sys.stdin], [], [], 0.1)[0]:
            line = sys.stdin.readline()
            if not line:
                break
            lines.append(line.rstrip("\n"))
    except (OSError, ValueError):
        pass

    if len(lines) > 1:
        print("\n[Collage détecté : Entrée sur une ligne vide pour envoyer]")
        while line := input():
            lines.append(line)

    return "\n".join(lines)


def confirm(prompt):
    """Ignore le texte déjà en attente : il ne doit pas répondre « o »."""
    try:
        termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except (termios.error, OSError, ValueError):
        pass
    return input(prompt).strip().lower() == "o"
