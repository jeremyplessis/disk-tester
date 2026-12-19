# disk-tester 💾

Bienvenue dans **disk-tester**, l'outil qui vérifie qu'un disque est
**utilisable sur toute sa capacité** ! 🧪

L'idée est simple : l'outil remplit l'espace libre du disque choisi avec des
fichiers temporaires, **relit** chaque donnée écrite pour vérifier qu'elle est
identique à ce qui a été écrit, puis **efface tout** pour rendre l'espace à
l'utilisateurice. À la fin, un bilan clair : le disque est utilisable, ou une
erreur a été rencontrée.

---

## 🧭 À quoi ça sert ?

À vérifier qu'un disque (SSD, clef USB, disque externe…) ne « triche » pas :
certaines défaillances ne se révèlent que quand on écrit partout sur le disque.
En saturant l'espace et en relisant chaque donnée, disk-tester détecte ces
défaillances.

## 🖥️ Ce que tu vois

- La **version** de l'outil, au format `vAAAAMMJJTHHMM+X.dirty`, déduite des
  tags git.
- La **liste des disques** connectés à la machine (périphérique, point de
  montage, type) — le disque système (monté sur `/`) n'apparaît pas. ⚠️
  La liste se met à jour toute seule quand un périphérique est branché ou
  débranché. 🔄
- Une **estimation du temps restant**, sous la barre de progression. ⏱️
- Un **indicateur de vie** : trois diodes qui suivent, pendant le test, la
  séquence d'allumage `éteintes → 1 → 2 → 3 → 2 → 1` en boucle 💡, et
  une barre qui roule si la progression stagne — pour ne jamais avoir l'impression
  que l'application est bloquée. À la fin du test, les diodes se fixent :
  vertes en succès ✅, rouges en erreur ❌.
- Le **bilan final** :
  - « Le disque est utilisable sur toute sa capacité » ✅
  - « Une erreur a été rencontrée, le disque n'est pas utilisable » ❌

## 🕹️ Utilisation

Avec **uv** (recommandé — il crée le venv et installe l'outil) :

```bash
uv run disk-tester          # l'outil
uv run python -m disk_tester  # équivalent
```

Sans uv :

```bash
python3 -m disk_tester
```

Sur **macOS**, le plus simple est de double-cliquer sur `Disk-tester.command`
à la racine du projet : le lanceur installe uv s'il manque, synchronise
l'environnement et ouvre l'outil. La mise à jour automatique du code peut être
désactivée en définissant `DISK_TESTER_SANS_MISE_A_JOUR=1`.

1. Choisis un disque dans la liste. 📋 Le disque système (monté sur `/`)
   n'apparaît pas : le test ne doit jamais pouvoir s'y lancer. ⚠️
2. Clique sur **Lancer le test** et confirme : le test va saturer l'espace
   libre du disque pendant toute sa durée — plus rien d'autre ne pourra y être
   écrit entre-temps. ⚠️
3. Attends la fin du test : les fichiers temporaires sont effacés
   automatiquement, même en cas d'erreur. 🧹
4. Lis le bilan. 📊

## ✅ Prérequis

- **uv** (recommandé) : `curl -LsSf https://astral.sh/uv/install.sh | sh`
- **Python 3** avec **Tkinter** :
  - Debian/Ubuntu : `sudo apt-get install python3-tk` ;
  - macOS : inclus avec le Python du système.
- **Linux** ou **macOS**.
- Le disque à tester doit être **monté**.

💡 `pyproject.toml` et `uv.lock` verrouillent l'environnement ; `uv sync`
reconstruit le venv à l'identique. Tkinter ne s'installe pas par pip : il
vient du paquet système `python3-tk` (si `uv sync` choisit un Python sans
tkinter, épingle le Python système : `uv venv --python /usr/bin/python3`).

## 🛠️ Pour les développeuresses

- **Tests** : `python3 -m unittest discover -s tests` (27 tests, aucune
  dépendance externe).
- **Documents** : chaque `.md` est doublé en `.html` par
  `python3 scripts/md2html.py`, selon la
  [charte graphique](docs/charte-graphique.html). Voir aussi
  [AGENTS.md](AGENTS.md) pour les règles du projet.
- **Spécifications** : OpenSpec (`openspec/`), change initial : `dev-initial`.
