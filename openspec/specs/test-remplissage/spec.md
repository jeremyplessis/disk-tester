# test-remplissage Specification

## Purpose

Définit le comportement du test de vérification d'un disque : écriture de
données temporaires avec relecture immédiate, jusqu'à saturation de l'espace
libre, arrêt immédiat en cas d'erreur d'entrée/sortie, puis nettoyage
intégral des fichiers temporaires.

## Requirements

### Requirement: Écritures avec relecture

Le test doit (MUST) écrire des données temporaires sur le système de fichiers
du disque choisi et relire chaque donnée écrite pour vérifier qu'elle est identique à ce
qui a été écrit. Les écritures se poursuivent jusqu'à saturation de l'espace
libre du système de fichiers.

#### Scenario: Donnée relue conforme

- **WHEN** une donnée vient d'être écrite puis relue
- **THEN** le contenu relu est comparé au contenu écrit et doit être
  strictement identique

#### Scenario: Donnée relue corrompue

- **WHEN** une donnée relue diffère de la donnée écrite
- **THEN** le test est considéré en erreur : la procédure s'arrête et le
  bilan final est celui d'un disque non utilisable

### Requirement: Saturation de l'espace libre

Le test doit (MUST) remplir l'espace libre du système de fichiers jusqu'à
saturation.
Lorsque le système signale qu'il n'y a plus d'espace disponible alors que
toutes les écritures et relectures précédentes ont réussi, le test est
considéré comme ayant atteint son objectif.

#### Scenario: Espace épuisé après écritures réussies

- **WHEN** une écriture échoue uniquement parce qu'il n'y a plus d'espace
  libre, et qu'aucune erreur de lecture ou de comparaison n'est survenue
- **THEN** le test se termine en succès (disque utilisable sur toute sa
  capacité)

### Requirement: Arrêt à la moindre erreur d'entrée/sortie

Toute erreur d'entrée/sortie autre que la saturation attendue (erreur
d'écriture, erreur de lecture, données corrompues) doit (MUST) arrêter immédiatement la
procédure de test.

#### Scenario: Erreur d'écriture inattendue

- **WHEN** une écriture échoue pour une raison autre que le manque d'espace
- **THEN** la procédure s'arrête immédiatement, sans poursuivre d'autres
  écritures

### Requirement: Nettoyage des fichiers temporaires

Quelle que soit l'issue du test (succès ou erreur), tous les fichiers
temporaires écrits pendant le test doivent (MUST) être effacés du disque afin de rendre
l'espace libre à l'utilisateurice.

#### Scenario: Nettoyage après succès

- **WHEN** le test se termine en succès
- **THEN** aucun fichier temporaire du test ne subsiste sur le disque

#### Scenario: Nettoyage après erreur

- **WHEN** le test s'arrête sur une erreur
- **THEN** les fichiers temporaires déjà écrits sont effacés, dans la mesure
  où le système le permet

#### Scenario: Espace restitué

- **WHEN** le nettoyage est terminé
- **THEN** l'espace libre du disque est comparable à celui mesuré avant le
  test
