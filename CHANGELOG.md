# A venir

- Lanceur macOS : Disk-tester.command à double-clic installe uv, synchronise l'environnement et ouvre l'outil.
- Liste des disques : rafraîchie automatiquement à chaque connexion ou déconnexion d'un périphérique.
- Détection des disques : la sortie de la commande `mount` au format Linux est désormais bien analysée, les disques système `/` et `/boot/efi` n'apparaissent plus par erreur.
- Charte graphique : définition du thème stockage de données pour les pages HTML du projet.
- Conversion HTML : script Python qui génère la version .html de chaque fichier .md du projet.
- Affichage des émoticônes : les pages HTML déclarent désormais des polices d'émoticônes de repli.
- Affichage des pages HTML : espaces des mots corrigés et section « US concernées » masquée sans US.
- Codes courts : les :bug:, :hammer: etc. du CHANGELOG s'affichent en émoticônes dans les pages HTML.
- Gestion par uv : pyproject.toml et uv.lock pour lancer l'outil avec `uv run disk-tester`.

<details><summary>plus d'infos...</summary>

## :star: Nouvelles Fonctionnalités

### :package: Lanceur macOS

<details><summary>plus d'infos...</summary>

1. Un lanceur `Disk-tester.command` à la racine du projet permet de lancer l'outil d'un double-clic dans le Finder sous macOS.
2. Le lanceur installe uv automatiquement s'il est absent, synchronise l'environnement avec `uv sync` et met à jour le code si nécessaire (désactivable avec `DISK_TESTER_SANS_MISE_A_JOUR=1`).

#### :file_folder: Fichiers impactés

- Disk-tester.command
- README.md
- README.html

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

### :package: Rafraîchissement des disques

<details><summary>plus d'infos...</summary>

1. La liste des disques de la fenêtre principale se met à jour automatiquement quand un périphérique est branché ou débranché, sans relancer l'outil.
2. Si le disque choisi reste branché, la sélection est conservée ; sinon elle est effacée pour éviter de lancer un test sur un disque disparu.

#### :file_folder: Fichiers impactés

- disk_tester/ui.py
- tests/test_ui.py
- README.md
- README.html

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

### :bug: Détection des disques

<details><summary>plus d'infos...</summary>

1. Quand `/proc/mounts` n'est pas lisible, la sortie de la commande `mount` au format Linux (« dev on point type fs (options) ») était analysée comme du format macOS : le point de montage devenait « / type xfs » et échappait à l'exclusion du disque système.
2. L'analyse reconnaît désormais les deux formats de `mount` : `/` et `/boot/efi` n'apparaissent plus dans la liste.
3. Les tests d'interface simulent la détection : ils ne dépendent plus des disques réellement montés sur la machine qui les exécute.

#### :file_folder: Fichiers impactés

- disk_tester/disques.py
- tests/test_disques.py
- tests/test_ui.py
- CHANGELOG.md
- CHANGELOG.html

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

## :bug: Corrections

### :hammer: Codes courts des émoticônes

<details><summary>plus d'infos...</summary>

1. Les codes courts du CHANGELOG (:bug:, :hammer:, :package:…) s'affichent désormais en émoticônes dans les pages HTML.
2. Un code court inconnu reste affiché tel quel, pour ne jamais altérer un texte.

#### :file_folder: Fichiers impactés

- scripts/md2html.py
- CHANGELOG.html
- docs/charte-graphique.html

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

### :hammer: Affichage des pages HTML

<details><summary>plus d'infos...</summary>

1. Les mots ne sont plus anormalement espacés dans les pages HTML : les polices d'émoticônes ne captent plus l'espace et les chiffres.
2. La section « US concernées » n'apparaît plus dans les pages HTML quand aucune US n'est liée à un changement.

#### :file_folder: Fichiers impactés

- docs/charte-graphique.md
- docs/charte-graphique.html
- scripts/md2html.py
- CHANGELOG.html
- AGENTS.md

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

### :hammer: Affichage des émoticônes

<details><summary>plus d'infos...</summary>

1. Les émoticônes s'affichent désormais correctement dans les pages HTML, même sur les systèmes sans police d'émoticônes par défaut.
2. La charte graphique documente cette règle : les polices d'émoticônes doivent figurer en fin de pile font-family.

#### :file_folder: Fichiers impactés

- docs/charte-graphique.md
- docs/charte-graphique.html
- scripts/md2html.py
- CHANGELOG.html

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

## :star: Nouvelles Fonctionnalités

### :package: Charte graphique

<details><summary>plus d'infos...</summary>

1. Une charte graphique décrit désormais l'habillage des documents HTML du projet, sur le thème du stockage de données.
2. Les pages HTML respectent une largeur de corps fixée à 85 % de l'espace d'affichage du navigateur.
3. Une feuille de style de référence (couleurs, typographie, composants) est prête à être utilisée pour les conversions.

#### :file_folder: Fichiers impactés

- docs/charte-graphique.md

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

### :package: Gestion par uv

<details><summary>plus d'infos...</summary>

1. Le projet est désormais géré par uv : pyproject.toml décrit l'outil et uv.lock verrouille l'environnement.
2. La commande `uv run disk-tester` lance l'outil, et `uv sync` reconstruit le venv à l'identique.
3. Aucune dépendance pip : Tkinter reste fourni par le paquet système python3-tk.

#### :file_folder: Fichiers impactés

- pyproject.toml
- uv.lock
- README.md
- README.html
- AGENTS.md

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

### :package: Conversion des documents en HTML

<details><summary>plus d'infos...</summary>

1. Chaque document .md du projet possède désormais sa version .html jumelle, générée automatiquement.
2. Le script de conversion ne demande aucune bibliothèque externe : il suffit d'avoir Python 3.
3. Les pages HTML générées respectent la charte graphique, avec un corps de page large de 85 % de l'écran.
4. Le fichier AGENTS.md n'est pas converti, conformément aux règles du projet.

#### :file_folder: Fichiers impactés

- scripts/md2html.py
- CHANGELOG.html
- docs/charte-graphique.html

#### :ticket: US concernées

- (aucune US : travail d'initialisation du projet, sans ticket associé)

</details>

</details>
