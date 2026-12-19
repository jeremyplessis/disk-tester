"""Point d'entrée : `python3 -m disk_tester`. 🚀"""

from disk_tester import ui


def main() -> int:
    """Ouvre la fenêtre principale de l'outil."""
    ui.fenetre_principale().mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
