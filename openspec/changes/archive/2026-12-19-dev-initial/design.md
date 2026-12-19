# Design — dev-initial

## Context

Projet vierge côté application : seuls existent la documentation
(`AGENTS.md`, `docs/charte-graphique.md`, `CHANGELOG.md`) et le convertisseur
`scripts/md2html.py`. Stack imposée : **Python + Tkinter**, destinations
**Linux et macOS**. Voir `proposal.md` pour la motivation.

## Goals / Non-Goals

**Goals:**

- Une application lancée par un point d'entrée simple (ex. `python3 -m disk_tester`).
- Architecture sépare strictement logique de test et interface graphique,
  pour pouvoir tester la logique sans Tkinter.
- Aucune dépendance externe hors bibliothèque standard.

**Non-Goals:**

- Tests de performance ou de vitesse du disque (pas de mesure de débit
  affichée dans cette version).
- Effacement sécurisé / effacement des données existantes du disque : seuls
  les fichiers temporaires créés par le test sont gérés.
- Disques non montés, partitionnement, formatage.
- Windows.

## Decisions

### 1. Structure : paquet `disk_tester/` avec séparation UI / logique

```
disk_tester/
├── __main__.py        # point d'entrée : python3 -m disk_tester
├── ui.py              # fenêtre Tkinter (liste, progression, bilan)
├── version.py         # calcul de la version vAAAAMMJJTHHMM+X.dirty
├── disques.py         # détection des disques montés
└── test_remplissage.py  # moteur du test (écriture/relecture/saturation)
```

*Alternative écartée* : un seul fichier script — plus simple, mais la logique
de test serait mélangée à l'UI et difficilement testable.

### 2. Détection des disques : lecture du système, sans dépendance

- **Linux** : analyse de `/proc/mounts` (périphérique, point de montage, type
  de système de fichiers), filtrée sur les périphériques blocs réels
  (`/dev/sd*`, `/dev/nvme*`, `/dev/mmcblk*`…), en excluant les montages
  virtuels (tmpfs, proc, sysfs…).
- **macOS** : analyse de `mount` (appelé via `subprocess`), mêmes filtres sur
  `/dev/disk*`.

*Alternatives écartées* : `psutil` (dépendance externe, contre la règle
« bibliothèque standard uniquement ») ; `lsblk`/`diskutil` en sous-process
(spécifique et fragile, `/proc/mounts` et `mount` suffisent).

### 3. Moteur de test : fichiers séquentiels de taille fixe, thread dédié

- Le test écrit une succession de fichiers temporaires (ex. 256 Mo chacun)
  dans un dossier dédié à la racine du point de montage choisi, remplis d'un
  motif pseudo-aléatoire généré une fois (mémoire tampon réutilisée).
- Chaque fichier est relu intégralement juste après son écriture et comparé
  au motif ; toute divergence est une erreur de données.
- Le test tourne dans un thread séparé ; l'UI Tkinter est tenue à jour via
  une file (ou `after()`), pour ne jamais geler la fenêtre.
- La progression est calculée d'après l'espace libre initial (via
  `shutil.disk_usage`) et les octets écrits.
- Fin attendue : `OSError`/`OSError.errno == ENOSPC` (Linux et macOS) quand
  l'espace est épuisé → succès du test. Toute autre `OSError` ou divergence
  de relecture → arrêt immédiat → échec.
- Nettoyage dans un bloc `finally` : suppression du dossier temporaire et de
  son contenu, résultat rapporté même en cas d'erreur.

*Alternatives écartées* : un seul fichier géant écrit en continu (moins
d'objets, mais progression moins lisible et relecture plus lourde en
mémoire) ; `os.fsfync` systématique (coût élevé ; un `flush` + `fsync` par
fichier suffit à forcer l'écriture réelle).

### 4. Version : déduite de git au lancement

`version.py` interroge `git describe --tags --long --dirty` (via
`subprocess`) et reformate la sortie en `vAAAAMMJJTHHMM+X.dirty` :

- tag `v20260101120000` + 3 commits → `v20260101120000+3` ;
- `--dirty` → suffixe `.dirty` ;
- sans tag : horodatage du dernier commit (`git log -1 --format=%cI`) ;
- hors dépôt git ou git absent : version de secours `inconnue`.

*Alternative écartée* : version figée dans un fichier — contredirait
l'exigence de format dérivé de git.

### 5. UI : Tkinter de base, charte documentaire seulement

La fenêtre utilise les widgets Tkinter standard (Listbox, ttk.Progressbar,
Labels). La charte graphique du projet (`docs/charte-graphique.md`) s'applique
aux documents HTML générés, pas à l'application elle-même ; l'UI reste sobre.

## Risks / Trade-offs

- [Le test sature réellement le disque : l'utilisatrice ne peut rien écrire
  d'autre pendant le test] → avertir dans l'interface avant le lancement et
  nettoyer systématiquement dans `finally`.
- [Écriture de fichiers de test sur un disque système presque plein] →
  l'utilisateurice choisit explicitement le disque ; confirmation du disque
  cible affichée dans la fenêtre.
- [`/proc/mounts` indisponible ou format inattendu] → dégradation propre :
  liste vide + message, pas de crash.
- [Tkinter absent (python3-tk non installé sur certaines distributions)] →
  message d'erreur clair à l'import, documenté dans le README.
- [Bench faux espoir : le cache système pourrait fausser la relecture] →
  relecture après `flush`+`fsync` du fichier écrit ; le motif étant comparé
  intégralement, une donnée non écrite serait détectée (fsync force la
  sortie du cache).

## Migration Plan

Sans objet (création initiale) : aucun déploiement, rollback = suppression
du paquet `disk_tester/`.

## Open Questions

_(aucune)_
