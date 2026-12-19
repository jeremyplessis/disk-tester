"""Tests unitaires de la détection des disques (tâche 2.1). 🔎"""

import unittest
from unittest import mock

from disk_tester import disques

PROC_MOUNTS = """\
proc /proc proc rw,nosuid,nodev,noexec 0 0
sysfs /sys sysfs rw 0 0
/dev/nvme0n1p2 / ext4 rw,relatime 0 0
tmpfs /run tmpfs rw 0 0
/dev/sda1 /mnt/donnees ext4 rw,relatime 0 0
/dev/loop0 /snap/app/120 squashfs ro 0 0
tmpfs /dev/shm tmpfs rw 0 0
/dev/sdb1 /media/cle vfat rw 0 0
/dev/loop7 /tmp/faux-disque ext4 rw 0 0
"""

SORTIE_MACOS = """\
/dev/disk3s1s1 on / (apfs, local, journaled)
devfs on /dev (devfs, local, nobrowse)
/dev/disk1s2 on /Volumes/Sauvegarde (hfs, local, journaled)
map auto_home on /System/Volumes/Data/home (autofs, automounted)
"""

SORTIE_MOUNT_LINUX = """\
/dev/nvme0n1p2 on / type xfs (rw,relatime,inode64,logbufs=8)
/dev/nvme0n1p1 on /boot/efi type vfat (rw,relatime,fmask=0022)
/dev/sda1 on /mnt/donnees type ext4 (rw,relatime)
tmpfs on /run type tmpfs (rw,nosuid,nodev,noexec)
"""


class TestDisques(unittest.TestCase):
    def test_linux(self):
        disques_trouves = disques._de_linux(PROC_MOUNTS)
        # Le disque système (monté sur /) est exclu : le test ne doit jamais
        # pouvoir s'y lancer.
        self.assertNotIn(("/dev/nvme0n1p2", "/", "ext4"), disques_trouves)
        # Boucle snap : exclue. Fichier image monté sous /tmp : listé.
        self.assertNotIn(("/dev/loop0", "/snap/app/120", "squashfs"),
                         disques_trouves)
        self.assertIn(("/dev/loop7", "/tmp/faux-disque", "ext4"),
                      disques_trouves)
        self.assertIn(("/dev/sda1", "/mnt/donnees", "ext4"), disques_trouves)
        self.assertIn(("/dev/sdb1", "/media/cle", "vfat"), disques_trouves)
        # exclus : virtuels, boucle snap, racine
        self.assertEqual(len(disques_trouves), 3)

    def test_macos(self):
        disques_trouves = disques._de_mount(SORTIE_MACOS)
        # /dev/disk3s1s1 monté sur / est exclu comme disque système.
        self.assertEqual(disques_trouves, [
            ("/dev/disk1s2", "/Volumes/Sauvegarde", "hfs"),
        ])

    def test_sortie_mount_linux(self):
        # Le format Linux de `mount` (« dev on point type fs (options) »)
        # est bien analysé : / et /boot/efi sont exclus comme disque système.
        disques_trouves = disques._de_mount(SORTIE_MOUNT_LINUX)
        self.assertEqual(disques_trouves, [
            ("/dev/sda1", "/mnt/donnees", "ext4"),
        ])

    def test_liste_vide_en_cas_de_probleme(self):
        # Ni /proc/mounts ni mount : liste vide, pas de crash.
        with mock.patch.object(disques, "open", side_effect=OSError):
            with mock.patch.object(disques.subprocess, "run",
                                            side_effect=OSError):
                self.assertEqual(disques.liste_disques(), [])


if __name__ == "__main__":
    unittest.main()
