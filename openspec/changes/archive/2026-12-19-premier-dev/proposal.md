# Proposal

## Why

L'outil se lance aujourd'hui uniquement en ligne de commande (`uv run disk-tester`) :
sur macOS, il n'existe pas de point d'entrée accessible en double-clic pour une
personne qui découvre le projet. Par ailleurs, la liste des disques est figée à
l'ouverture de la fenêtre : un périphérique branché ou débranché en cours
d'utilisation n'apparaît (ou disparaît) pas. Enfin, un défaut d'analyse de la
sortie de `mount` au format Linux faisait remonter les disques système (`/`,
`/boot/efi`) dans la liste, avec le risque de saturer le disque système. ⚠️

## What Changes

- Ajout d'un lanceur `Disk-tester.command` à la racine du projet : double-clic
  dans le Finder, installation automatique d'uv si absent, synchronisation de
  l'environnement (`uv sync`), mise à jour du code (désactivable avec
  `DISK_TESTER_SANS_MISE_A_JOUR=1`), puis lancement de l'outil.
- La liste des disques de la fenêtre principale est rafraîchie automatiquement
  quand un périphérique est branché ou débranché (sondage toutes les 2 s), en
  conservant la sélection si le disque choisi reste branché.
- La sortie de la commande `mount` au format Linux est désormais correctement
  analysée : `/` et `/boot/efi` sont exclus même quand `/proc/mounts` n'est pas
  lisible.

## Capabilities

### New Capabilities

- `lancement-macos` : lancement de l'outil sous macOS d'un double-clic, avec
  préparation automatique de l'environnement (uv, venv, mise à jour du code).

### Modified Capabilities

- `interface-principale` : la liste des disques n'est plus figée à l'ouverture
  (rafraîchissement à chaud, sélection conservée) et l'exclusion des disques
  système est garantie même via la sortie de `mount`.
