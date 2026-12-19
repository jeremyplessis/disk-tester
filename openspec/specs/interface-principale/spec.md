# interface-principale Specification

## Purpose

Définit le comportement de la fenêtre principale de disk-tester : affichage de
la version de l'outil, choix du disque à tester, suivi de la progression du
test et présentation du bilan final.

## Requirements

### Requirement: Affichage de la version

La fenêtre principale doit (MUST) afficher, dès son ouverture, la version de l'outil au
format `vAAAAMMJJTHHMM+X.dirty`, où `AAAAMMJJTHHMM` est l'horodatage du
dernier tag de version `v*` du dépôt git, `X` le nombre de commits depuis ce
tag, et le suffixe `.dirty` n'apparaît que si l'arbre de travail a des
modifications non commitées.

#### Scenario: Version sur un dépôt taggé et propre

- **WHEN** l'outil est lancé dans un dépôt dont le dernier tag est
  `v20260101120000`, avec 3 commits depuis ce tag et un arbre propre
- **THEN** la fenêtre affiche `v20260101120000+3`

#### Scenario: Version avec arrière modifié

- **WHEN** l'outil est lancé dans le même dépôt mais avec des fichiers
  modifiés non commités
- **THEN** la fenêtre affiche `v20260101120000+3.dirty`

#### Scenario: Dépôt sans tag

- **WHEN** l'outil est lancé dans un dépôt qui ne contient aucun tag `v*`
- **THEN** la version affichée utilise l'horodatage du commit le plus récent
  à la place de l'horodatage de tag

### Requirement: Liste des disques connectés

La fenêtre principale doit (MUST) présenter la liste des disques connectés à
la machine, avec pour chacun un identifiant lisible (nom de périphérique et
point de montage), et n'y faire figurer que les disques réels testables.
L'utilisateurice sélectionne exactement un disque dans cette liste avant de
pouvoir lancer un test.

#### Scenario: Affichage des disques

- **WHEN** la fenêtre principale s'ouvre
- **THEN** la liste des disques montés est visible, chacun avec son
  périphérique et son point de montage

#### Scenario: Disque système exclu

- **WHEN** un disque est monté à la racine (`/`) du système
- **THEN** il n'apparaît pas dans la liste : le test ne doit jamais pouvoir
  s'y lancer (saturer le disque système rendrait la machine inutilisable)

#### Scenario: Disques système exclus via la sortie de mount

- **WHEN** la détection s'appuie sur la sortie de `mount` au format Linux
  (« périphérique on point type système (options) »)
- **THEN** les disques montés sur `/` et `/boot/efi` n'apparaissent pas dans
  la liste, et le point de montage comme le type de système de fichiers sont
  correctement identifiés

#### Scenario: Lancement sans disque choisi

- **WHEN** l'utilisateurice tente de lancer un test sans avoir sélectionné de
  disque
- **THEN** le test ne démarre pas et un message invite à choisir un disque

### Requirement: Rafraîchissement de la liste des disques

La liste des disques de la fenêtre principale doit (MUST) se mettre à jour
automatiquement quand un périphérique est branché ou débranché, sans être
figée à l'ouverture ni imposer de relancer l'outil. Si le disque sélectionné reste branché, la
sélection est conservée ; sinon elle est effacée, pour ne jamais pouvoir
lancer un test sur un disque disparu.

#### Scenario: Branchement d'un périphérique

- **WHEN** un périphérique est branché et monté pendant que la fenêtre est
  ouverte
- **THEN** il apparaît dans la liste sans action de l'utilisateurice

#### Scenario: Débranchement d'un périphérique

- **WHEN** un périphérique est débranché pendant que la fenêtre est ouverte
- **THEN** il disparaît de la liste sans action de l'utilisateurice

#### Scenario: Sélection conservée

- **WHEN** la liste se rafraîchit alors que le disque sélectionné est
  toujours monté
- **THEN** la sélection est conservée sur ce disque

#### Scenario: Sélection effacée

- **WHEN** la liste se rafraîchit alors que le disque sélectionné n'est plus
  monté
- **THEN** la sélection est effacée et le libellé du disque cible disparaît

### Requirement: Suivi de la progression du test

Pendant toute la durée du test, une barre de progression visible doit (MUST) refléter la
part de l'espace disque déjà testée, et une estimation du temps restant est
affichée sous la barre. L'interface reste réactive pendant le test.

#### Scenario: Progression visible

- **WHEN** un test de remplissage est en cours
- **THEN** la barre de progression avance au fur et à mesure des écritures

#### Scenario: Temps restant estimé

- **WHEN** le test est en cours et que des données ont déjà été écrites
- **THEN** une estimation du temps restant, lisible (ex. « ~ 2 min 30 s
  restantes »), est affichée sous la barre de progression

#### Scenario: Temps restant indéterminé au tout début

- **WHEN** le test vient de démarrer et qu'aucune donnée n'a encore été écrite
- **THEN** aucune estimation chiffrée n'est affichée (elle est encore
  indéterminée)

### Requirement: Indicateur de vie

Pendant toute la durée du test, trois diodes doivent (MUST) clignoter et la barre de
progression roule quand la progression stagne, pour que l'utilisateurice ne
pense pas que l'application est bloquée. À la fin du test, les diodes se
fixent (vertes en succès, rouges en erreur) et la barre s'arrête.

#### Scenario: Allumage des diodes pendant le test

- **WHEN** un test de remplissage est en cours
- **THEN** les 3 diodes suivent, en boucle, la séquence d'allumage suivante
  (1 = allumée, 0 = éteinte) : toutes éteintes, 1 allumée, 2 allumées,
  3 allumées, 2 allumées, 1 allumée, puis retour au début de la séquence

#### Scenario: Barre qui roule sur stagnation

- **WHEN** le test est en cours et qu'aucun événement de progression n'est
  arrivé depuis plus de 3 secondes
- **THEN** la barre de progression passe en mode roulant (indéterminé) et
  reprend son mode normal dès le prochain événement

#### Scenario: Diodes à la fin du test

- **WHEN** le test se termine en succès
- **THEN** les diodes se fixent au vert et la barre s'arrête

#### Scenario: Diodes en cas d'erreur

- **WHEN** le test se termine sur une erreur
- **THEN** les diodes se fixent au rouge et la barre s'arrête

### Requirement: Bilan final

À la fin du test (succès, erreur ou arrêt), un bilan doit (MUST) être présenté :
« Le disque est utilisable sur toute sa capacité » si le test s'est déroulé
sans erreur jusqu'à saturation et que toutes les relectures ont réussi ;
« Une erreur a été rencontrée, le disque n'est pas utilisable » dans le cas
contraire.

#### Scenario: Bilan de succès

- **WHEN** le test atteint la saturation sans aucune erreur
- **THEN** le bilan affiché est « Le disque est utilisable sur toute sa
  capacité »

#### Scenario: Bilan d'échec

- **WHEN** une erreur d'entrée/sortie survient pendant le test
- **THEN** le bilan affiché est « Une erreur a été rencontrée, le disque
  n'est pas utilisable »
