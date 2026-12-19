# Spec Delta — interface-principale

## Purpose

Définit le comportement de la fenêtre principale de disk-tester : affichage de
la version de l'outil, choix du disque à tester, suivi de la progression du
test et présentation du bilan final.

## ADDED Requirements

### Requirement: Affichage de la version

La fenêtre principale affiche, dès son ouverture, la version de l'outil au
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

La fenêtre principale présente la liste des disques connectés à la machine,
avec pour chacun un identifiant lisible (nom de périphérique et point de
montage). L'utilisateurice sélectionne exactement un disque dans cette liste
avant de pouvoir lancer un test.

#### Scenario: Affichage des disques

- **WHEN** la fenêtre principale s'ouvre
- **THEN** la liste des disques montés est visible, chacun avec son
  périphérique et son point de montage

#### Scenario: Disque système exclu

- **WHEN** un disque est monté à la racine (`/`) du système
- **THEN** il n'apparaît pas dans la liste : le test ne doit jamais pouvoir
  s'y lancer (saturer le disque système rendrait la machine inutilisable)

#### Scenario: Lancement sans disque choisi

- **WHEN** l'utilisateurice tente de lancer un test sans avoir sélectionné de
  disque
- **THEN** le test ne démarre pas et un message invite à choisir un disque

### Requirement: Suivi de la progression du test

Pendant toute la durée du test, une barre de progression visible reflète la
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

Pendant toute la durée du test, trois diodes clignotent et la barre de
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

À la fin du test (succès, erreur ou arrêt), un bilan est présenté :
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
