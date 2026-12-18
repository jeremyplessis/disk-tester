# AGENTS.md — disk-tester 🧪

Bienvenue dans **disk-tester**, l'outil de test et de vérification des lectures et
écritures d'un système de fichiers. 📖✍️

Ce fichier s'adresse aux agents (et aux humains !) qui travaillent sur ce projet.
Il décrit les règles à respecter pour garder le projet cohérent et agréable à lire.

---

## 🖋️ Rédaction des documents `.md`

- Tous les fichiers `.md` du projet sont écrits sur un **ton simple et didactique** :
  ils doivent pouvoir être lus et compris par quelqu'un qui découvre le projet.
- Les **émoticônes** sont les bienvenues pour rendre la lecture plus agréable. 🙂
- On écrit en français, avec des phrases courtes et des exemples quand c'est utile.

## 🌐 Double publication `.md` → `.html`

- **À l'exception du présent fichier (`AGENTS.md`)**, chaque fichier `.md` du projet
  est automatiquement doublé en `.html`.
- Le `.html` doit respecter la **charte graphique de l'outil**.
- ⏳ La charte graphique n'est pas encore définie. Quand elle le sera, elle sera
  décrite dans [`docs/charte-graphique.md`](docs/charte-graphique.md) et le rendu
  HTML devra s'y conformer.

## 📚 Documentation

- Une **documentation simple** doit être maintenue en permanence, pour qu'une
  personne **extérieure au projet** puisse comprendre :
  - ce que fait l'outil, 🧭
  - à quoi il sert, 🎯
  - et comment l'utiliser. 🕹️
- Cette documentation est mise à jour **au fil des modifications** apportées au
  projet : pas de documentation obsolète !

## 📝 Journal des changements (`CHANGELOG.md`)

Un `CHANGELOG.md` est maintenu **automatiquement à chaque changement majeur**.
Sa structure hiérarchique est la suivante :

```markdown
# A venir

    - modification 1 : résumé de la modification 1 en 20 mots maximum
    ...

    <details><summary>plus d'infos...</summary>

      - modification 1 : détails de la modification 1
      ...

    </details>

<details><summary>vAAAAMMJJTHHMM...</summary>

    - modification n : résumé de la modification n en 20 mots maximum
    ...

    <details><summary>plus d'infos...</summary>

      - modification n : détails de la modification n

    </details>

</details>
```

Points importants :

- Les nouveaux changements arrivent dans la section **« A venir »**.
- Si aucune US n'est concernée, la mention « (aucune US : raison) » figure dans
  le `.md`, mais la section « US concernées » n'est **pas affichée** dans la
  version HTML.
- La skill **`publier-version`** bascule le contenu de la section « A venir »
  dans une version dédiée nommée **`vAAAAMMJJTHHMM`** (horodatage de la
  publication) lorsqu'elle est appelée.

## 🌿 Git

- Toutes les opérations git nécessaires au bon déroulement du projet sont
  autorisées : `add`, `commit`, `branch`, `merge`, `rebase`, etc.
- ❌ **Interdiction formelle de faire un `push`** (aucune publication vers un
  dépôt distant).

## 🧰 Environnement et commandes

Le projet est géré par **uv** (`pyproject.toml`, `uv.lock`) :

- `uv sync` : crée/met à jour le venv (Python 3 ≥ 3.12, tkinter du système) ;
- `uv run disk-tester` : lance l'outil ;
- `uv run python -m unittest discover -s tests` : suite de tests (18 tests,
  bibliothèque standard uniquement) ;
- `uv run python scripts/md2html.py` : conversion des `.md` en `.html`.

Tkinter ne s'installe pas par pip : il vient du paquet système `python3-tk`
(voir la section Prérequis du `README.md`).

## 📚 Documentation

- `README.md` : documentation utilisatrice (à quoi sert l'outil, comment
  l'utiliser) — à maintenir à jour au fil des modifications.
- `docs/charte-graphique.md` : charte des documents `.html`.
- `CHANGELOG.md` : journal des changements (voir la règle dédiée plus haut).
