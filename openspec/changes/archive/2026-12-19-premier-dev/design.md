# Design

## Context

L'application est en Python 3.12+ avec Tkinter, sans aucune dépendance
externe (voir proposal.md — Why). La détection des disques (`disques.py`) lit
`/proc/mounts` sous Linux et retombe sur la sortie de `mount` à défaut. Le
lancement passe aujourd'hui par `uv run disk-tester`. Le projet s'appuie sur
la suite de tests standard (`unittest`, 28 tests) et la double publication
`.md` → `.html` (`scripts/md2html.py`).

## Goals / Non-Goals

**Goals:**

- un point d'entrée macOS en double-clic, sans manipulation ;
- une liste de disques qui suit les branchages et débranchements ;
- une exclusion fiable des disques système, quelle que soit la source.

**Non-Goals:**

- packager l'application (.app, dmg) — le `.command` suffit ;
- couvrir Windows ;
- détecter les disques non montés.

## Decisions

- **Sondage Tkinter plutôt qu'événements système** : inotify (Linux) et
  FSEvents (macOS) ne sont pas accessibles depuis la bibliothèque standard,
  et les différences entre systèmes imposeraient du code spécifique. Un
  `after()` toutes les 2 s (`PERIODE_RAFRAICHIS_MS`) qui compare les disques
  montés fait le travail avec quelques lignes. *Alternative écartée* : une
  dépendance externe (watchdog), interdite par l'esprit du projet.
- **Reconstruction du tableau seulement en cas de changement** : la liste
  lue est comparée (tuples) au dernier état ; sans changement, rien ne
  bouge (pas de perte de sélection ni de scintillement). La sélection est
  retrouvée par point de montage.
- **Première vérification immédiate (`after(0)`)** : la liste est fraîche
  dès l'ouverture et le rythme de sondage est pris en charge par la même
  boucle — ce qui rend aussi les tests d'interface déterministes (le
  constant est patchable avant la première exécution).
- **Deux expressions régulières pour `mount`** : la sortie Linux
  (« dev on point type fs (options) ») et la sortie macOS
  (« dev on point (fs, options…) ») sont reconnues séparément ; l'ancien
  code analysait tout avec la regex macOS, d'où des points de montage
  tronqués (« / type xfs ») qui échappaient à l'exclusion du disque
  système. *Alternative écartée* : un parsing des options de mount(8),
  inutilement complexe.
- **Tests d'interface hermétiques** : la détection est simulée dans
  `setUp` — les tests ne dépendent plus des disques réellement montés sur
  la machine qui les exécute (ils ne passaient avant que parce que le bug
  faisait remonter les disques système).
- **Lanceur en bash, repris du lanceur KPI.command du même auteurice** :
  uv installé depuis astral.sh si absent, `uv sync` systématique, pull en
  fusion rapide ré-exécutant le script une fois (garde-fou anti-boucle),
  lancement de `.venv/bin/disk-tester`, fenêtre maintenue ouverte.

## Risks / Trade-offs

- Le sondage ajoute une lecture des montages toutes les 2 s : coût
  négligeable, mais la réaction n'est pas instantanée (≤ 2 s).
- Un point de montage contenant littéralement « type » serait mal analysé
  par la regex Linux : cas inexistant en pratique.
- Les callbacks `after` qui tirent après destruction de la fenêtre écrivent
  un bruit inoffensif sur stderr en fin de tests (comportement préexistant
  de la chaîne `_surveille`).
- Le lanceur n'a pas pu être testé sur un vrai macOS dans cette session :
  à valider par un test manuel.
