"""Tests unitaires du moteur de test (tâches 3.1 à 3.3 et 4.2). 🧪

Aucun test ne touche à un vrai disque : les erreurs (saturation attendue,
donnée corrompue, erreur d'écriture) sont simulées en patchant `os.fsync` du
moteur et son `open`, et la taille des fichiers est ramenée à 4 blocs.
"""

import errno
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from disk_tester import test_remplissage as moteur

TAILLE = 4 * moteur.TAILLE_BLOC


def _fsync_qui_echoue(code: int, au_nieme_appel: int):
    """Retourne un os.fsync simulé qui lève OSError(code) au énième appel."""
    appels = {"n": 0}

    def fsync(_fd):
        appels["n"] += 1
        if appels["n"] >= au_nieme_appel:
            raise OSError(code, "erreur simulée")

    return fsync


def _teste(*patchers):
    """Lance le moteur sur un dossier temporaire, taille minimale."""
    with tempfile.TemporaryDirectory() as dossier:
        with mock.patch.object(moteur, "TAILLE_FICHIER", TAILLE):
            for patcher in patchers:
                patcher.start()
            try:
                bilan = moteur.teste(dossier, taille_fichier=TAILLE)
            finally:
                for patcher in patchers:
                    patcher.stop()
    return bilan, dossier


class TestMoteur(unittest.TestCase):
    def test_saturation_des_la_premiere_ecriture(self):
        # ENOSPC attendu dès la première écriture : succès, nettoyage.
        bilan, dossier = _teste(
            mock.patch.object(moteur.os, "fsync", _fsync_qui_echoue(errno.ENOSPC, 1)),
        )
        self.assertEqual(bilan, moteur.BILAN_SUCCES)
        self.assertFalse(Path(dossier).exists())

    def test_saturation_apres_plusieurs_fichiers(self):
        # ENOSPC au 3e fichier : succès, tous les fichiers précédents relus.
        bilan, dossier = _teste(
            mock.patch.object(moteur.os, "fsync", _fsync_qui_echoue(errno.ENOSPC, 3)),
        )
        self.assertEqual(bilan, moteur.BILAN_SUCCES)
        self.assertFalse(Path(dossier).exists())

    def test_second_test_sur_disque_deja_plein(self):
        # Sur un disque laissé plein par un premier test, mkdtemp échoue
        # (ENOSPC) : bilan d'erreur immédiat — et non un thread mort en
        # silence (l'opération ne se termine alors jamais).
        bilan, dossier = _teste(
            mock.patch.object(moteur.tempfile, "mkdtemp",
                              side_effect=OSError(errno.ENOSPC, "plein")),
        )
        self.assertEqual(bilan, moteur.BILAN_ERREUR)
        self.assertFalse(Path(dossier).exists())

    def test_erreur_ecriture_inattendue(self):
        # Une autre erreur E/S que la saturation : échec, arrêt immédiat.
        bilan, dossier = _teste(
            mock.patch.object(moteur.os, "fsync", _fsync_qui_echoue(errno.EIO, 1)),
        )
        self.assertEqual(bilan, moteur.BILAN_ERREUR)
        self.assertFalse(Path(dossier).exists())  # nettoyage malgré l'erreur

    def test_donnee_corrompue(self):
        # La relecture renvoie autre chose que le motif : échec, nettoyage.
        faux_open = mock.mock_open(read_data=b"\x00" * moteur.TAILLE_BLOC)
        bilan, dossier = _teste(
            mock.patch.object(moteur, "open", faux_open),
            mock.patch.object(moteur.os, "fsync", lambda _fd: None),
        )
        self.assertEqual(bilan, moteur.BILAN_ERREUR)
        self.assertFalse(Path(dossier).exists())

    def test_espace_restitue(self):
        # Après le test, l'espace libre du disque est comparable à l'initial.
        with tempfile.TemporaryDirectory() as dossier:
            statvfs = os.statvfs(dossier)
            libre_avant = statvfs.f_bavail * statvfs.f_frsize
            bilan, _ = _teste(
                mock.patch.object(moteur.os, "fsync", _fsync_qui_echoue(errno.ENOSPC, 1)),
            )
            statvfs = os.statvfs(dossier)
            libre_apres = statvfs.f_bavail * statvfs.f_frsize
            self.assertEqual(bilan, moteur.BILAN_SUCCES)
            self.assertGreater(libre_apres, libre_avant * 0.95)

    def test_bilans(self):
        self.assertEqual(moteur.BILAN_SUCCES,
                         "Le disque est utilisable sur toute sa capacité")
        self.assertEqual(moteur.BILAN_ERREUR,
                         "Une erreur a été rencontrée, le disque n'est pas utilisable")

    def test_progression(self):
        # La progression est rapportée : octets écrits, espace libre initial,
        # estimation du temps restant (None tant qu'indéterminée).
        rapporte = []
        with tempfile.TemporaryDirectory() as dossier:
            bilan = moteur.teste(dossier,
                                 progression=lambda e, l, r: rapporte.append((e, l, r)),
                                 maximum_fichiers=1)
        self.assertEqual(bilan, moteur.BILAN_ERREUR)  # 1 fichier, pas saturé
        self.assertTrue(rapporte)
        self.assertTrue(all(e <= l for e, l, _ in rapporte))
        # avec des fichiers de 4 blocs, la 1re écriture suffit à estimer
        self.assertTrue(all(isinstance(r, float) for _, _, r in rapporte))

    def test_estimation_indeterminee_au_debut(self):
        # Fichier vide : aucune donnée écrite, estimation encore indéterminée.
        rapporte = []
        with tempfile.TemporaryDirectory() as dossier:
            bilan = moteur.teste(dossier, taille_fichier=0, maximum_fichiers=1,
                                 progression=lambda e, l, r: rapporte.append((e, l, r)))
        self.assertEqual(bilan, moteur.BILAN_ERREUR)  # pas saturé
        self.assertTrue(rapporte)
        self.assertTrue(all(e == 0 and r is None for e, _, r in rapporte))


if __name__ == "__main__":
    unittest.main()
