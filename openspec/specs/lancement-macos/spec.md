# lancement-macos Specification

## Purpose

Définit le comportement du lanceur macOS de disk-tester : lancer l'outil d'un
double-clic dans le Finder, en préparant automatiquement l'environnement
(uv, venv, code à jour), sans manipulation en ligne de commande.

## Requirements

### Requirement: Lancement par double-clic

Double-cliquer sur `Disk-tester.command` à la racine du projet, dans le
Finder, doit (MUST) ouvrir l'application disk-tester. Le terminal doit (MUST) rester ouvert après la
fermeture de l'application pour que les éventuels messages restent lisibles.

#### Scenario: Double-clic dans le Finder

- **WHEN** l'utilisateurice double-clique sur `Disk-tester.command` dans le
  Finder
- **THEN** l'application disk-tester s'ouvre

#### Scenario: Terminal maintenu ouvert

- **WHEN** l'application est fermée
- **THEN** la fenêtre du terminal reste ouverte et invite à appuyer sur
  Entrée pour la fermer

### Requirement: Préparation automatique de l'environnement

À chaque lancement, le lanceur doit (MUST) préparer l'environnement : uv est installé
automatiquement s'il est absent, puis `uv sync` est exécuté — il reconstruit
le venv si le dossier du projet a été déplacé ou renommé. En cas d'échec,
un message clair est affiché et la fenêtre reste ouverte.

#### Scenario: uv absent et connexion disponible

- **WHEN** le lanceur démarre sur une machine où uv n'est pas installé
- **THEN** uv est installé automatiquement et le lancement se poursuit

#### Scenario: uv absent sans connexion

- **WHEN** uv n'est pas installé et que la connexion réseau échoue
- **THEN** un message explique l'installation manuelle et invite à relancer
  `Disk-tester.command` une fois la connexion rétablie

#### Scenario: venv à reconstruire

- **WHEN** le dossier du projet a été déplacé ou renommé depuis le dernier
  lancement
- **THEN** `uv sync` reconstruit le venv et l'application démarre

### Requirement: Mise à jour automatique du code

Avant le lancement, le code doit (MUST) être mis à jour depuis la branche suivie si le
dépôt distant a avancé (fusion rapide uniquement) ; en cas d'échec du pull,
le lancement se poursuit avec le code actuel, après un message d'attention.
La mise à jour est désactivable en définissant `DISK_TESTER_SANS_MISE_A_JOUR=1`.

#### Scenario: Dépôt distant en avance

- **WHEN** le lancement démarre et que la branche suivie a des commits non
  récupérés sur le dépôt distant
- **THEN** le code est mis à jour par fusion rapide avant le lancement

#### Scenario: Mise à jour impossible

- **WHEN** la fusion rapide échoue (modifications locales par exemple)
- **THEN** un message d'attention est affiché et le lancement se poursuit
  avec le code actuel

#### Scenario: Mise à jour désactivée

- **WHEN** `DISK_TESTER_SANS_MISE_A_JOUR=1` est défini avant le lancement
- **THEN** aucune opération git de mise à jour n'est tentée
