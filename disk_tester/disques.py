"""Détection des disques connectés à la machine. 🔎

La liste est lue directement du système, sans dépendance externe :
- Linux : `/proc/mounts`, sinon sortie de `mount` ;
- macOS : sortie de `mount`.

Ne sont retenus que les périphériques blocs réels montés (`/dev/sd*`,
`/dev/nvme*`, `/dev/mmcblk*`, `/dev/vd*`, `/dev/disk*`), à l'exclusion des
montages virtuels (tmpfs, proc, sysfs…) et des périphériques en boucle.
"""

from __future__ import annotations

import re
import subprocess

# Montages à exclure : systèmes de fichiers virtuels et périphériques en boucle.
TYPES_VIRTUELS = {
    "proc", "sysfs", "devtmpfs", "tmpfs", "devpts", "cgroup", "cgroup2",
    "mqueue", "hugetlbfs", "securityfs", "debugfs", "tracefs", "configfs",
    "fusectl", "fuse.gvfs-fuse-daemon", "squashfs", "overlay", "efivarfs",
    "ramfs", "autofs", "binfmt_misc", "bpf", "pstore", "nsfs", "tracefs",
}

PREFIXES_EXCLUS = ("/dev/loop", "/dev/ram", "/dev/overlay", "/dev/shm")


# Périphériques en boucle exclus : uniquement les boucles snap (montés sous
# /snap). Un fichier image monté en boucle par l'utilisateurice (disque de
# test sous /tmp…) reste listé.
BOUCLES_EXCLUSES = ("/snap/",)


def _retenu(peripherique: str, point: str, type_fs: str) -> bool:
    """Dit si un montage est un disque réel, testable."""
    if not peripherique.startswith("/dev/"):
        return False
    if peripherique.startswith("/dev/loop"):
        return not point.startswith(BOUCLES_EXCLUSES)  # boucle snap : non
    if peripherique.startswith(PREFIXES_EXCLUS):
        return False
    return (type_fs not in TYPES_VIRTUELS and point.startswith("/")
            and point not in ("/", "/boot/efi"))


def _de_linux(contenu: str) -> list[tuple[str, str, str]]:
    """Analyse le contenu de `/proc/mounts` : peripherique point type."""
    disques = []
    for ligne in contenu.splitlines():
        champs = ligne.split()
        if len(champs) < 3:
            continue
        peripherique, point, type_fs = champs[0], champs[1], champs[2]
        if _retenu(peripherique, point, type_fs):
            disques.append((peripherique, point, type_fs))
    return disques


# Sortie de `mount` : format Linux (« dev on point type fs (options) ») et
# format macOS (« dev on point (fs, options…) »).
_RE_MOUNT_LINUX = re.compile(
    r"^(?P<dev>\S+) on (?P<point>.+?) type (?P<type>\S+) \([^)]*\)$")
_RE_MACOS = re.compile(r"^(?P<dev>/\S+) on (?P<point>.+?) \((?P<type>[^)]+)\)$")


def _de_mount(contenu: str) -> list[tuple[str, str, str]]:
    """Analyse la sortie de `mount` (formats Linux et macOS)."""
    disques = []
    for ligne in contenu.splitlines():
        m = _RE_MOUNT_LINUX.match(ligne) or _RE_MACOS.match(ligne)
        if m and _retenu(m["dev"], m["point"], m["type"].split(",")[0]):
            disques.append((m["dev"], m["point"], m["type"].split(",")[0]))
    return disques


def liste_disques() -> list[tuple[str, str, str]]:
    """Retourne la liste des disques montés : (peripherique, point, type)."""
    try:
        contenu = open("/proc/mounts", encoding="utf-8").read()  # noqa: SIM115
        disques = _de_linux(contenu)
    except OSError:
        disques = []
    if disques:
        return disques
    try:
        return _de_mount(subprocess.run(
            ["mount"], capture_output=True, text=True, check=True,
        ).stdout)
    except (OSError, subprocess.CalledProcessError):
        return []
