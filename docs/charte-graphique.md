# Charte graphique de disk-tester 🎨💾

Bienvenue dans la charte graphique de **disk-tester** !

Elle explique **comment doivent être habillés** tous les documents `.html` du
projet. L'inspiration est simple : le **stockage de données** 💾 — les disques,
 leurs plateaux brillants, les LED d'activité qui clignotent et les baies de
serveurs. Le résultat doit être lisible, calme et un peu « tech ».

---

## 🧭 À qui s'applique cette charte ?

- À **tous les fichiers `.html`** du projet, c'est-à-dire à la version HTML de
  chaque fichier `.md` (voir `AGENTS.md`).
- **Exception** : `AGENTS.md` n'est pas converti en HTML.

## 🎨 Palette de couleurs

Les couleurs rappellent l'univers du stockage : le bleu profond des baies de
serveurs, le cyan des LED d'activité et l'ambre des voyants d'accès disque.

| Rôle | Nom | Couleur | Où l'utiliser |
|---|---|---|---|
| Couleur principale | Bleu baie de serveurs | `#1B4F8A` | Titres, en-têtes de tableaux, liens |
| Couleur secondaire | Cyan LED d'activité | `#00B8D4` | Accents, bordures, citations |
| Accent chaud | Ambre voyant d'accès | `#FF9800` | Mises en garde, points importants |
| Fond de page | Gris plateau | `#F4F7FB` | Fond du corps de page |
| Fond sombre | Nuit de datacenter | `#12263A` | Blocs de code, pied de page |
| Texte | Encre carbone | `#1C2833` | Texte courant |
| Succès | LED verte | `#2ECC71` | Confirmations, validations |
| Erreur | LED rouge | `#E74C3C` | Erreurs, alertes |

💡 **Règle simple** : une page utilise toujours le gris plateau en fond, l'encre
carbone pour le texte, et le bleu baie de serveurs comme couleur dominante.

## ✍️ Typographie

| Élément | Police | Taille | Remarque |
|---|---|---|---|
| Corps de texte | `Segoe UI`, `Roboto`, `DejaVu Sans`, `Noto Sans`, Arial | `16px` | Interligne `1.6` pour le confort |
| Émoticônes | `Segoe UI Emoji`, `Noto Color Emoji`, `Apple Color Emoji` | — | Toujours **après** `sans-serif`, en fin de pile 😉 |
| Titres | même police que le corps | `1.4` à `2.2em` | Couleur bleu baie de serveurs |
| Code | `Consolas`, `Fira Code`, monospace | `0.95em` | Sur fond sombre |

💡 **Important — l'ordre des polices compte** : les polices d'émoticônes
doivent être déclarées **après** `sans-serif`, tout à la fin de la pile
`font-family`. Certaines polices d'émoticônes (comme Noto Color Emoji)
contiennent aussi l'espace et les chiffres : si elles sont placées trop tôt,
elles « captent » ces caractères et les mots se retrouvent très espacés. Avec
des polices de texte sérieuses avant elles, ce problème disparaît, et les
émoticônes restent affichées grâce au mécanisme de repli du navigateur.

## 📐 Mise en page

La règle la plus importante de cette charte :

> **Le corps (`<body>`) de chaque page HTML occupe une largeur de 85 % de
> l'espace d'affichage du navigateur, centré horizontalement.**

En CSS, cela se traduit simplement :

```css
body {
    width: 85%;        /* 85 % de la largeur du navigateur */
    margin: 0 auto;    /* centrage horizontal */
}
```

Le fond gris plateau (`#F4F7FB`) s'applique au `body` ; les marges restantes
de chaque côté (7,5 % de chaque côté) laissent « respirer » la page.

## 🧩 Composants

### Titres

- Couleur : bleu baie de serveurs (`#1B4F8A`).
- `h1` et `h2` portent un fin liseré inférieur cyan (`#00B8D4`), en clin d'œil
  aux pistes concentriques d'un disque. 💿

### Liens

- Couleur bleu baie de serveurs, soulignés.
- Au survol : passage au cyan LED d'activité (`#00B8D4`).

### Blocs de code

- Fond nuit de datacenter (`#12263A`), texte clair (`#E8EEF5`).
- Coins arrondis (`6px`), comme un boîtier de disque arrondi.

### Citations

- Fine barre verticale cyan (`#00B8D4`) à gauche, fond légèrement plus clair.

### Tableaux

- En-tête sur fond bleu baie de serveurs, texte blanc.
- Lignes alternées blanc / gris très clair pour faciliter la lecture.

### Encadrés « note » et « attention »

- 💡 **Note** : bordure gauche verte (`#2ECC71`).
- ⚠️ **Attention** : bordure gauche ambre (`#FF9800`).

## 🎨 CSS de référence

Voici la feuille de style de référence. Chaque document `.html` du projet doit
l'inclure (directement ou via une feuille partagée) :

```css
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
```

## ✅ Liste de contrôle rapide

Avant de publier une page `.html`, vérifier :

- [ ] Le `body` fait **85 %** de la largeur du navigateur, centré. 📐
- [ ] Les couleurs utilisées viennent de la palette. 🎨
- [ ] Les titres sont bleu baie de serveurs avec liseré cyan (h1/h2). 💿
- [ ] Les blocs de code sont sur fond nuit de datacenter. 💻
- [ ] Le ton du texte reste simple et didactique. 🖋️
