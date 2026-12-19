# Proposal — dev-initial

## Why

Le projet disk-tester n'a pas encore d'outil : il faut créer l'application
initiale, un outil graphique qui vérifie qu'un disque est utilisable sur toute
sa capacité, en écrivant puis relisant des données jusqu'à saturation de
l'espace disque.

## What Changes

- Création de l'application graphique disk-tester (Python + Tkinter),
  destination Linux et macOS.
- La fenêtre principale affiche la version de l'outil, au format
  `vAAAAMMJJTHHMM+X.dirty` (X = nombre de commits depuis le tag de version,
  suffixe `.dirty` si l'arbre a bougé depuis le dernier commit).
- Présentation de la liste des disques connectés à la machine ; l'utilisateurice
  en choisit un.
- Lancement d'un test de remplissage : écritures avec relecture (pour vérifier
  que les données sont bien relibales) jusqu'à saturation de l'espace libre du
  système de fichiers du disque choisi, avec barre de progression à l'écran.
- Toute erreur d'entrée/sortie arrête immédiatement la procédure.
- Les fichiers temporaires écrits sont effacés à la fin du test pour rendre
  l'espace à l'utilisateurice.
- Présentation d'un bilan final : « Le disque est utilisable sur toute sa
  capacité » ou « Une erreur a été rencontrée, le disque n'est pas utilisable ».

## Capabilities

### New Capabilities

- `interface-principale`: la fenêtre de l'outil — affichage de la version,
  liste des disques, barre de progression et bilan final.
- `test-remplissage`: le test lui-même — écritures avec relecture jusqu'à
  saturation, arrêt à la moindre erreur d'entrée/sortie, nettoyage des
  fichiers temporaires.

### Modified Capabilities

_(aucune — première fonctionnalité du projet)_

## Impact

- Nouveau code applicatif Python (paquet de l'application, point d'entrée).
- Nouvelle dépendance : Tkinter (bibliothèque standard, présente sur Linux et
  macOS ; paquet système `python3-tk` requis sur certaines distributions Linux).
- Détection des disques via le système de fichiers (`/proc/mounts`,
  `/sys/block`, `system_profiler` selon la plateforme) — pas de dépendance
  externe pour rester léger.
- Scripts de versioning : calcul de la version depuis les tags git.
- Documentation (`README.md`) et CHANGELOG à mettre à jour.
