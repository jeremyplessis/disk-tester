# Spec Delta — interface-principale

## ADDED Requirements

### Requirement: Rafraîchissement de la liste des disques

La liste des disques de la fenêtre principale n'est pas figée à l'ouverture :
elle se met à jour automatiquement quand un périphérique est branché ou
débranché, sans relancer l'outil. Si le disque sélectionné reste branché, la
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

## MODIFIED Requirements

### Requirement: Liste des disques connectés

La fenêtre principale présente la liste des disques connectés à la machine,
avec pour chacun un identifiant lisible (nom de périphérique et point de
montage). L'utilisateurice sélectionne exactement un disque dans cette liste
avant de pouvoir lancer un test. Seuls les disques réels testables sont
listés : les disques système (montés sur `/` ou `/boot/efi`) et les montages
virtuels n'apparaissent jamais, quelle que soit la source d'information du
système (`/proc/mounts` ou sortie de `mount`, aux formats Linux et macOS).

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
