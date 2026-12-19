"""Calcul de la version de l'outil, déduite de git. 🏷️

Format imposé : `vAAAAMMJJTHHMM+X.dirty`
- `AAAAMMJJTHHMM` : horodatage du dernier tag `v*` du dépôt (ou, à défaut,
  du dernier commit) ;
- `X` : nombre de commits depuis ce tag ;
- le suffixe `.dirty` n'apparaît que si l'arbre de travail a des
  modifications non commitées ;
- hors dépôt git, ou git absent : version de secours `inconnue`.
"""

from __future__ import annotations

import re
import subprocess
from datetime import datetime

# Sortie de `git describe --tags --long --dirty` : v<tag>-<n>-g<sha>[-dirty]
_RE_DESCRIBE = re.compile(
    r"^v(?P<tag>\d{8}T\d{6}|\d{14})-(?P<n>\d+)-g[0-9a-f]+(?P<dirty>-dirty)?$"
)

SECOURS = "inconnue"


def version(chemin: str | None = None) -> str:
    """Retourne la version au format vAAAAMMJJTHHMM+X.dirty."""
    try:
        sortie = subprocess.run(
            ["git", "describe", "--tags", "--long", "--dirty"],
            capture_output=True, text=True, check=True, cwd=chemin,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return _secours(chemin)

    m = _RE_DESCRIBE.match(sortie)
    if m is None:
        return _secours(chemin)
    return "v%s+%s%s" % (m["tag"], m["n"], ".dirty" if m["dirty"] else "")


def _secours(chemin: str | None) -> str:
    """Sans tag : horodatage du dernier commit ; sinon version de secours."""
    try:
        iso = subprocess.run(
            ["git", "log", "-1", "--format=%cI"],
            capture_output=True, text=True, check=True, cwd=chemin,
        ).stdout.strip()
        return "v" + datetime.fromisoformat(iso).strftime("%Y%m%dT%H%M%S")
    except (OSError, subprocess.CalledProcessError, ValueError):
        return SECOURS
