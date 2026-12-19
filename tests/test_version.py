"""Tests unitaires du formatage de la version (tâche 1.2). 🏷️"""

import subprocess
import unittest
from unittest import mock

from disk_tester import version


class TestVersion(unittest.TestCase):
    def test_format_tagged(self):
        # v20260101120000-3-gdeadbeef → v20260101120000+3
        with mock.patch.object(version.subprocess, "run") as run:
            run.return_value.stdout = "v20260101120000-3-gdeadbeef\n"
            self.assertEqual(version.version(), "v20260101120000+3")

    def test_format_tagged_dirty(self):
        with mock.patch.object(version.subprocess, "run") as run:
            run.return_value.stdout = "v20260101120000-3-gdeadbeef-dirty\n"
            self.assertEqual(version.version(), "v20260101120000+3.dirty")

    def test_sans_tag(self):
        # Aucun tag : `git describe` échoue, secours sur l'horodatage du
        # dernier commit (format AAAAMMJJTHHMM).
        echec = subprocess.CalledProcessError(1, "git")
        with mock.patch.object(version.subprocess, "run") as run:
            run.side_effect = [echec, mock.Mock(stdout="2026-01-01T12:00:00+01:00\n")]
            self.assertEqual(version.version(), "v20260101T120000")

    def test_hors_depots(self):
        # git absent ou hors dépôt : version de secours.
        with mock.patch.object(version.subprocess, "run",
                               side_effect=OSError):
            self.assertEqual(version.version(), version.SECOURS)


if __name__ == "__main__":
    unittest.main()
