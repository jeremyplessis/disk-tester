"""Moteur du test de remplissage : écritures avec relecture jusqu'à
saturation de l'espace libre, arrêt à la moindre erreur d'entrée/sortie,
nettoyage systématique des fichiers temporaires. 🧪

Le test tourne dans un thread séparé (voir `ui.py`) : la fonction ne touche
jamais à l'interface, elle rapporte sa progression par rappel.
"""

from __future__ import annotations

import errno
import os
import shutil
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

# Tailles par défaut, en octets.
TAILLE_BLOC = 1024 * 1024          # 1 Mo : bloc de motif relu
TAILLE_FICHIER = 256 * TAILLE_BLOC  # 256 Mo : fichiers temporaires successifs

# Bilans finaux.
BILAN_SUCCES = "Le disque est utilisable sur toute sa capacité"
BILAN_ERREUR = "Une erreur a été rencontrée, le disque n'est pas utilisable"


class ErreurTest(Exception):
    """Une erreur d'entrée/sortie (ou une donnée corrompue) a interrompu le test."""


def teste(
    point_montage: str,
    progression: Callable[[int, int, float | None], None] | None = None,
    taille_fichier: int = TAILLE_FICHIER,
    taille_bloc: int = TAILLE_BLOC,
    maximum_fichiers: int | None = None,
) -> str:
    """Fait tourner le test sur le disque monté choisi.

    Écrit une succession de fichiers temporaires remplis d'un motif
    pseudo-aléatoire, en relisant chacun intégralement juste après son
    écriture, jusqu'à saturation de l'espace libre. Retourne le bilan final
    : `BILAN_SUCCES` si l'espace a été épuisé sans erreur, `BILAN_ERREUR`
    sinon. Tous les fichiers temporaires sont effacés, même en cas d'erreur.

    La progression est rapportée par rappel avec trois valeurs : octets
    écrits, espace libre initial, et estimation du temps restant en secondes
    (None tant que l'estimation est indéterminée, au tout début).
    """
    motif = os.urandom(taille_bloc)
    libre_initial = shutil.disk_usage(point_montage).free
    if maximum_fichiers is None:
        maximum_fichiers = max(libre_initial // taille_fichier + 1, 1)
    ecrits = 0
    debut = time.monotonic()

    def rapporte(cumules: int) -> None:
        """Rapporte la progression : octets écrits, libre initial, ETA."""
        if progression is None:
            return
        ecoule = time.monotonic() - debut
        reste = None
        if 0 < cumules <= libre_initial and ecoule > 0:
            reste = (libre_initial - cumules) * ecoule / cumules
        progression(min(cumules, libre_initial), libre_initial, reste)

    try:
        # Créer le dossier temporaire : sur un disque déjà plein, ce peut
        # être impossible (ENOSPC) — le test ne peut alors rien vérifier :
        # bilan d'erreur, et non un thread mort en silence.
        dossier = Path(tempfile.mkdtemp(prefix=".disk-tester-", dir=point_montage))
    except OSError:
        return BILAN_ERREUR
    try:
        for numero in range(maximum_fichiers):
            try:
                _ecrire_et_relire(dossier / f"fichier-{numero:04d}", motif,
                                  taille_fichier, taille_bloc, rapporte,
                                  ecrits, libre_initial)
            except OSError as e:
                if e.errno == errno.ENOSPC:
                    return BILAN_SUCCES  # saturation attendue : succès
                raise ErreurTest(str(e)) from e
            ecrits += taille_fichier
            rapporte(ecrits)
        # maximum_fichiers atteint sans saturation (disque qui grandit ?) :
        # le test n'a pas pu atteindre son objectif.
        raise ErreurTest("saturation non atteinte")
    except ErreurTest:
        return BILAN_ERREUR
    finally:
        shutil.rmtree(dossier, ignore_errors=True)
        rapporte(ecrits)


def _ecrire_et_relire(chemin: Path, motif: bytes, taille_fichier: int,
                      taille_bloc: int,
                      rapporte: Callable[[int], None],
                      ecrits: int, libre_initial: int) -> None:
    """Écrit un fichier rempli du motif, le relit et compare."""
    with open(chemin, "wb") as f:
        for _ in range(taille_fichier // taille_bloc):
            f.write(motif)
            ecrits += taille_bloc
            rapporte(ecrits)
        f.flush()
        os.fsync(f.fileno())
    with open(chemin, "rb") as f:
        position = 0
        while position < taille_fichier:
            attendu = motif[: taille_fichier - position]
            lu = f.read(len(attendu))
            if lu != attendu:
                raise ErreurTest(
                    f"donnée corrompue en {chemin} (position {position})"
                )
            position += len(lu)
