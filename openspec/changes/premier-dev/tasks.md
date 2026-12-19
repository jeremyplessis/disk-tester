# Tasks

## 1. Lanceur macOS

- [ ] 1.1 Créer `Disk-tester.command` à la racine du projet, d'après la logique du lanceur KPI.command : localisation et installation automatique d'uv, `uv sync` systématique, mise à jour du code (désactivable avec `DISK_TESTER_SANS_MISE_A_JOUR=1`), lancement de `.venv/bin/disk-tester`, fenêtre maintenue ouverte ; vérifier : `bash -n Disk-tester.command` ne signale aucune erreur de syntaxe.
- [ ] 1.2 Rendre le fichier exécutable (mode `100755`) ; vérifier : `git ls-files -s Disk-tester.command`.

## 2. Rafraîchissement de la liste des disques

- [ ] 2.1 Dans `ui.py`, ajouter la boucle de sondage (`PERIODE_RAFRAICHIS_MS = 2000`) qui reconstruit le tableau uniquement quand la liste des disques montés a changé, en conservant la sélection par point de montage ou en l'effaçant si le disque a disparu ; première vérification immédiate (`after(0)`).
- [ ] 2.2 Ajouter le test d'intégration du rafraîchissement à chaud (connexion puis déconnexion d'un disque simulé, détection accélérée et simulée) ; vérifier : `python -m unittest tests.test_ui`.

## 3. Détection des disques

- [ ] 3.1 Dans `disques.py`, reconnaître le format Linux de la sortie de `mount` (« dev on point type fs (options) ») en plus du format macOS, pour que `/` et `/boot/efi` restent exclus même sans `/proc/mounts` lisible.
- [ ] 3.2 Ajouter le test unitaire `test_sortie_mount_linux` (exclusion de `/` et `/boot/efi`, conservation du disque de données) ; vérifier : `python -m unittest tests.test_disques`.
- [ ] 3.3 Rendre hermétiques les tests d'interface : détection simulée dans `setUp`, plus aucune dépendance aux disques réellement montés.

## 4. Documentation et conformité

- [ ] 4.1 Mettre à jour `README.md` : section du lanceur macOS (`Disk-tester.command`), mention du rafraîchissement automatique, nombre de tests ; régénérer `README.html` via `scripts/md2html.py`.
- [ ] 4.2 Vérifier la conformité aux scénarios des deltas de spec (`lancement-macos`, `interface-principale`) ; vérifier : revue point par point.
