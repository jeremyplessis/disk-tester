#!/usr/bin/env python3
"""Conversion des fichiers .md du projet en .html, selon la charte graphique. 🎨💾

Usage :
    python3 scripts/md2html.py                # convertit tous les .md du projet
    python3 scripts/md2html.py docs/xxx.md    # convertit seulement les fichiers indiqués

Règles appliquées (voir docs/charte-graphique.md) :
  - chaque fichier .md produit un fichier .html jumeau, à côté de lui ;
  - AGENTS.md n'est jamais converti ;
  - le <body> des pages occupe 85 % de la largeur du navigateur, centré ;
  - la feuille de style de la charte est intégrée dans chaque page.

Le script ne dépend d'aucune bibliothèque externe : uniquement la bibliothèque
standard de Python.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Fichiers .md jamais convertis (voir AGENTS.md).
EXCLUS = {"AGENTS.md"}

# Dossiers dans lesquels on ne cherche pas de fichiers .md.
DOSSIERS_IGNORES = {".git", ".venv", "venv", "__pycache__", "node_modules", "build", "dist"}

# Feuille de style de référence, copiée de docs/charte-graphique.md.
CSS = """\
/* Charte graphique disk-tester — thème stockage de données 💾 */
body {
    width: 85%;                /* règle imposée : 85 % du navigateur */
    margin: 0 auto;
    background-color: #F4F7FB;
    color: #1C2833;
    font-family: "Segoe UI", Roboto, "DejaVu Sans", "Noto Sans", Arial,
                 sans-serif, "Segoe UI Emoji", "Noto Color Emoji",
                 "Apple Color Emoji";
    font-size: 16px;
    line-height: 1.6;
}

h1, h2, h3, h4 {
    color: #1B4F8A;
}

h1, h2 {
    border-bottom: 2px solid #00B8D4;
    padding-bottom: 0.2em;
}

a {
    color: #1B4F8A;
    text-decoration: underline;
}

a:hover {
    color: #00B8D4;
}

code, pre {
    font-family: Consolas, "Fira Code", monospace;
}

pre {
    background-color: #12263A;
    color: #E8EEF5;
    border-radius: 6px;
    padding: 1em;
    overflow-x: auto;
}

code {
    background-color: #12263A;
    color: #E8EEF5;
    border-radius: 4px;
    padding: 0.1em 0.4em;
}

blockquote {
    border-left: 4px solid #00B8D4;
    background-color: #EBF2FA;
    margin: 1em 0;
    padding: 0.5em 1em;
}

table {
    border-collapse: collapse;
    width: 100%;
}

th {
    background-color: #1B4F8A;
    color: #FFFFFF;
    padding: 0.5em 0.75em;
    text-align: left;
}

td {
    padding: 0.5em 0.75em;
    border-bottom: 1px solid #D6E0EC;
}

tr:nth-child(even) {
    background-color: #FFFFFF;
}

li > p {
    margin: 0;
}
"""

PAGE = """\
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<style>
{css}
</style>
</head>
<body>
{corps}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# Markdown en ligne (gras, italique, code, liens…)
# ---------------------------------------------------------------------------

# Codes courts façon GitHub (:bug:, :hammer:…) utilisés dans le CHANGELOG,
# traduits en émoticônes dans les pages HTML.
CODES_EMOJI = {
    "bug": "🐛",
    "hammer": "🔨",
    "star": "⭐",
    "package": "📦",
    "memo": "📝",
    "pencil": "✏️",
    "file_folder": "📂",
    "ticket": "🎫",
    "bell": "🔔",
    "wrench": "🔧",
    "book": "📖",
    "rocket": "🚀",
}


def _traduit_codes_emoji(texte: str) -> str:
    """Remplace les codes courts :nom: connus par leur émoticône."""
    return re.sub(
        r":([a-z_]+):",
        lambda m: CODES_EMOJI.get(m.group(1), m.group(0)),
        texte,
    )


def _ligne_markdown(texte: str) -> str:
    """Transforme les éléments en ligne d'une portion de texte Markdown en HTML."""
    # 1. Les fragments de code `...` sont mis de côté pour ne pas être altérés.
    codes: list[str] = []

    def _reserve(m: re.Match) -> str:
        codes.append("<code>%s</code>" % html.escape(m.group(2)))
        return f"\x00{len(codes) - 1}\x00"

    texte = re.sub(r"(`+)([^`]+)\1", _reserve, texte)

    # 2. Le reste du texte est échappé (caractères <, >, &…).
    texte = html.escape(texte, quote=False)

    # 3. Les codes courts :bug: etc. deviennent des émoticônes.
    texte = _traduit_codes_emoji(texte)

    # 3. Images puis liens, avant le gras et l'italique.
    texte = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)",
                   r'<img src="\2" alt="\1">', texte)
    texte = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                   r'<a href="\2">\1</a>', texte)

    # 5. Gras puis italique.
    texte = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texte)
    texte = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", texte)

    # 6. Les fragments de code sont remis en place.
    texte = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], texte)
    return texte


def _case_a_cocher(texte: str) -> str:
    """Remplace les cases à cocher Markdown [ ] / [x] par des symboles lisibles."""
    if re.match(r"^\[ \] ", texte):
        return "☐ " + texte[4:]
    if re.match(r"^\[[xX]\] ", texte):
        return "☒ " + texte[4:]
    return texte

# ---------------------------------------------------------------------------
# Markdown en blocs (titres, listes, tableaux, code…)
# ---------------------------------------------------------------------------

_RE_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
_RE_CELLULES = re.compile(r"^\|(.+)\|$")
_RE_SEPARATEUR = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def _tableau(lignes: list[str], i: int) -> tuple[str, int]:
    """Convertit un tableau Markdown commençant à l'indice i. Retourne (html, nouvel_indice)."""
    entetes = [c.strip() for c in _RE_CELLULES.match(lignes[i]).group(1).split("|")]
    separateur = [c.strip() for c in _RE_CELLULES.match(lignes[i + 1]).group(1).split("|")]
    alignements = []
    for cell in separateur:
        if cell.startswith(":") and cell.endswith(":"):
            alignements.append("center")
        elif cell.endswith(":"):
            alignements.append("right")
        else:
            alignements.append("left")

    html_lignes = ["<table>", "<thead>", "<tr>"]
    for j, entete in enumerate(entetes):
        style = f' style="text-align: {alignements[j]}"' if j < len(alignements) else ""
        html_lignes.append(f"<th{style}>{_ligne_markdown(entete)}</th>")
    html_lignes += ["</tr>", "</thead>", "<tbody>"]

    i += 2
    while i < len(lignes) and _RE_CELLULES.match(lignes[i]):
        cellules = [c.strip() for c in _RE_CELLULES.match(lignes[i]).group(1).split("|")]
        html_lignes.append("<tr>")
        for j in range(len(entetes)):
            contenu = cellules[j] if j < len(cellules) else ""
            style = f' style="text-align: {alignements[j]}"' if j < len(alignements) else ""
            html_lignes.append(f"<td{style}>{_ligne_markdown(contenu)}</td>")
        html_lignes.append("</tr>")
        i += 1
    html_lignes += ["</tbody>", "</table>"]
    return "\n".join(html_lignes), i


def _liste(lignes: list[str], i: int) -> tuple[str, int]:
    """Convertit une liste (éventuellement imbriquée) commençant à l'indice i."""
    items: list[tuple[int, bool, list[str]]] = []  # (indentation, ordonnée?, contenus)
    while i < len(lignes):
        ligne = lignes[i]
        m = _RE_ITEM.match(ligne)
        if m:
            indentation = len(m.group(1).replace("\t", "    "))
            items.append((indentation, m.group(2)[0].isdigit(), [m.group(3)]))
            i += 1
        elif items and ligne.strip() and ligne.startswith(" " * (items[-1][0] + 2)):
            # Ligne de continuation de l'élément précédent (texte wrappé).
            items[-1][2].append(ligne.strip())
            i += 1
        else:
            break

    def _construire(pos: int, indent: int) -> tuple[str, int]:
        ordonnee = items[pos][1]
        balise = "ol" if ordonnee else "ul"
        sortie = [f"<{balise}>"]
        while pos < len(items) and items[pos][0] >= indent:
            if items[pos][0] > indent:
                # Sous-liste : elle vient se ranger dans l'élément précédent.
                sous_liste, pos = _construire(pos, items[pos][0])
                sortie[-1] = sortie[-1][: -len("</li>")] + "\n" + sous_liste + "</li>"
            else:
                contenus = [_case_a_cocher(_ligne_markdown(t)) for t in items[pos][2]]
                sortie.append("<li>" + " ".join(contenus) + "</li>")
                pos += 1
        sortie.append(f"</{balise}>")
        return "\n".join(sortie), pos

    html_liste, _ = _construire(0, items[0][0])
    # On retourne l'indice dans les lignes (et non dans les items) : c'est lui
    # dont _blocs a besoin pour continuer la lecture du document.
    return html_liste, i


def _blocs(lignes: list[str]) -> str:
    """Convertit une liste de lignes Markdown en HTML."""
    sortie: list[str] = []
    i = 0
    while i < len(lignes):
        ligne = lignes[i]

        # Ligne vide : rien à faire.
        if not ligne.strip():
            i += 1
            continue

        # Bloc HTML brut (balises <details>, <summary>… laissées telles quelles).
        if ligne.lstrip().startswith("<"):
            bloc = [ligne]
            i += 1
            while i < len(lignes) and lignes[i].strip() and lignes[i].lstrip().startswith("<"):
                bloc.append(lignes[i])
                i += 1
            sortie.append("\n".join(bloc))
            continue

        # Bloc de code délimité par ``` (avec éventuellement un langage).
        if ligne.lstrip().startswith("```"):
            langage = ligne.lstrip()[3:].strip()
            i += 1
            code: list[str] = []
            while i < len(lignes) and not lignes[i].lstrip().startswith("```"):
                code.append(lignes[i])
                i += 1
            i += 1  # saute la ligne ``` de fermeture
            classe = f' class="language-{langage}"' if langage else ""
            sortie.append(f"<pre><code{classe}>{html.escape(chr(10).join(code))}</code></pre>")
            continue

        # Titres # à ######.
        m = re.match(r"^(#{1,6})\s+(.*)$", ligne)
        if m:
            niveau = len(m.group(1))
            sortie.append(f"<h{niveau}>{_ligne_markdown(m.group(2).strip())}</h{niveau}>")
            i += 1
            continue

        # Filet horizontal --- , *** , ___ .
        if re.match(r"^ {0,3}((\* *){3,}|(- *){3,}|(_ *){3,})$", ligne):
            sortie.append("<hr>")
            i += 1
            continue

        # Tableau : ligne courante avec | et ligne suivante = séparateur ---|---.
        if "|" in ligne and i + 1 < len(lignes) and _RE_SEPARATEUR.match(lignes[i + 1]):
            bloc, i = _tableau(lignes, i)
            sortie.append(bloc)
            continue

        # Citation : lignes commençant par >.
        if ligne.lstrip().startswith(">"):
            citation = []
            while i < len(lignes) and lignes[i].lstrip().startswith(">"):
                citation.append(re.sub(r"^\s*>\s?", "", lignes[i]))
                i += 1
            sortie.append("<blockquote>\n" + _blocs(citation) + "\n</blockquote>")
            continue

        # Listes à puces ou numérotées.
        if _RE_ITEM.match(ligne):
            bloc, i = _liste(lignes, i)
            sortie.append(bloc)
            continue

        # Paragraphe : toutes les lignes jusqu'à la prochaine ligne vide.
        paragraphe = [ligne.strip()]
        i += 1
        while i < len(lignes) and lignes[i].strip() and not _bloc_commence(lignes[i]):
            paragraphe.append(lignes[i].strip())
            i += 1
        sortie.append("<p>" + _ligne_markdown(" ".join(paragraphe)) + "</p>")

    return "\n".join(sortie)


def _bloc_commence(ligne: str) -> bool:
    """Dit si une ligne démarre un nouveau bloc (et interrompt donc le paragraphe)."""
    return bool(
        ligne.lstrip().startswith(("<", "```", "#", ">", "|"))
        or re.match(r"^ {0,3}((\* *){3,}|(- *){3,}|(_ *){3,})$", ligne)
        or _RE_ITEM.match(ligne)
    )

# ---------------------------------------------------------------------------
# Conversion d'un fichier
# ---------------------------------------------------------------------------

# Section « US concernées » sans aucune US : elle n'est pas affichée dans le
# HTML (la mention « (aucune US : ...) » reste dans le fichier .md source).
_RE_US_VIDE = re.compile(
    r"<h4>[^<]*US concernées</h4>\s*<ul>\s*<li>\(aucune US[^<]*</li>\s*</ul>\s*"
)


def _retire_us_vides(corps: str) -> str:
    """Retire les sections « US concernées » qui ne contiennent aucune US."""
    return _RE_US_VIDE.sub("", corps)


def convertit(chemin_md: Path) -> Path:
    """Convertit un fichier .md en .html jumeau et retourne le chemin créé."""
    texte = chemin_md.read_text(encoding="utf-8")
    corps = _retire_us_vides(_blocs(texte.splitlines()))

    # Titre de la page : premier titre de niveau 1, sinon le nom du fichier.
    m = re.search(r"^#\s+(.+)$", texte, re.MULTILINE)
    titre = _ligne_markdown(m.group(1).strip()) if m else chemin_md.stem
    titre = re.sub(r"<[^>]+>", "", titre)

    chemin_html = chemin_md.with_suffix(".html")
    chemin_html.write_text(
        PAGE.format(titre=titre, css=CSS, corps=corps), encoding="utf-8"
    )
    return chemin_html


def fichiers_a_convertir(demandes: list[str], racine: Path) -> list[Path]:
    """Retourne la liste des .md à convertir, en excluant AGENTS.md."""
    if demandes:
        return [Path(d) for d in demandes if Path(d).name not in EXCLUS]
    fichiers = []
    for chemin in sorted(racine.rglob("*.md")):
        if chemin.name in EXCLUS:
            continue
        if any(part in DOSSIERS_IGNORES for part in chemin.parts):
            continue
        fichiers.append(chemin)
    return fichiers


def main(argv: list[str]) -> int:
    racine = Path(__file__).resolve().parent.parent
    cibles = fichiers_a_convertir(argv[1:], racine)
    if not cibles:
        print("Aucun fichier .md à convertir.")
        return 0
    for chemin in cibles:
        try:
            sortie = convertit(chemin)
        except FileNotFoundError:
            print(f"⚠️  Fichier introuvable : {chemin}", file=sys.stderr)
            return 1
        print(f"✅ {chemin} → {sortie}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
