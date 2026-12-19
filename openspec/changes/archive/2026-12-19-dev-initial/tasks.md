# Tasks

## 1. Squelette applicatif et version

- [x] 1.1 Créer le paquet `disk_tester/` (`__init__.py`, `__main__.py`) avec un point d'entrée qui affiche la fenêtre vide ; vérifier : `python3 -m disk_tester` ouvre une fenêtre sans erreur.
- [x] 1.2 Implémenter `version.py` : parsing de `git describe --tags --long --dirty`, secours sur l'horodatage du dernier commit, valeur `inconnue` hors dépôt ; vérifier : tests unitaires sur le formatage `vAAAAMMJJTHHMM+X.dirty`.
- [x] 1.3 Afficher la version dans un bandeau de la fenêtre principale ; vérifier : la version visible au lancement correspond à la sortie de `git describe`.

## 2. Détection des disques

- [x] 2.1 Implémenter `disques.py` : lecture de `/proc/mounts` (Linux) et de `mount` (macOS), filtrage des périphériques blocs et des montages virtuels ; vérifier : tests unitaires avec des extraits de `/proc/mounts` et de sortie `mount`.
- [x] 2.2 Afficher la liste des disques (périphérique + point de montage) dans la fenêtre, sélection d'un seul disque, test refusé sans sélection ; vérifier : la liste reflète `mount` sur la machine de test.

## 3. Moteur de test de remplissage

- [x] 3.1 Implémenter `test_remplissage.py` : génération du motif, écriture de fichiers de 256 Mo avec `flush`+`fsync`, relecture et comparaison intégrale ; vérifier : test unitaire sur un petit fichier dans un dossier temporaire (`tmp_path`).
- [x] 3.2 Gérer la fin par saturation (errno ENOSPC = succès) et l'arrêt immédiat sur toute autre erreur E/S ou divergence de relecture ; vérifier : tests unitaires simulant ENOSPC et une donnée corrompue.
- [x] 3.3 Nettoyage systématique des fichiers temporaires dans un `finally`, espace libre restitué ; vérifier : test unitaire assertant la disparition du dossier temporaire même en cas d'erreur.

## 4. Intégration interface

- [x] 4.1 Exécuter le moteur dans un thread, mise à jour de la barre de progression (rapport octets écrits / espace libre initial) et du bilan sans geler l'UI ; vérifier : la fenêtre reste réactive pendant un test sur dossier temporaire.
- [x] 4.2 Afficher le bilan final exact : « Le disque est utilisable sur toute sa capacité » ou « Une erreur a été rencontrée, le disque n'est pas utilisable » ; vérifier : tests unitaires du formatage du bilan selon le résultat du moteur.
- [x] 4.3 Afficher sous la barre de progression une estimation du temps restant (indéterminée au tout début) ; vérifier : tests unitaires du formatage des durées et de la progression à 3 valeurs.
- [x] 4.4 Afficher un indicateur de vie : 3 diodes qui clignotent pendant le test, barre qui roule sur stagnation, diodes fixées (vert/rouge) à la fin ; vérifier : tests d'intégration UI avec moteur simulé.

## 5. Documentation et conformité

- [x] 5.1 Rédiger `README.md` (à quoi sert l'outil, prérequis dont `python3-tk`, lancement, avertissement saturation) et le convertir en HTML via `scripts/md2html.py` ; vérifier : `python3 scripts/md2html.py` génère `README.html` conforme à la charte.
- [x] 5.2 Vérifier la conformité aux specs du change (scénarios interface-principale et test-remplissage) ; vérifier : revue point par point des scénarios.

## Workflow follow-up

- Commit de la spécification puis de l'implémentation (skill `redaction-commit`, sans suffixe `@us`).
- Tests automatisés (pytest) puis test manuel par l'utilisateurice.
- Archivage du change (`openspec-archive-change`), `openspec validate --specs --strict`, mise à jour du `CHANGELOG.md` (skill `redaction-changelog`), commit, push par l'utilisateurice, MR vers `develop`, nettoyage de la branche.
