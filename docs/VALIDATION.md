# Historique des validations du paquet YunoHost

État au 11 décembre 2026. Ce bilan distingue les essais effectués et les limites
restantes ; il ne constitue ni une certification ni une acceptation au catalogue.
Les données et adresses privées des machines de test ne sont pas publiées.

## Essais réalisés au 8 décembre 2026 (historique)

| Contrôle | Résultat et périmètre |
| --- | --- |
| Python | 47 tests réussis pour ynh4 ; 51 tests réussis sous macOS pour ynh5. |
| Qualité | Ruff, ESLint, Prettier, intégrité des huit ressources et git diff --check conformes lors du dernier commit testé. |
| Navigateur | Chromium : cinq langues, états normal/inactif/absent/incident/obsolescence, isolation de l'affichage par runner, reflow 320 px, graphique et clavier. |
| YunoHost | Installation, mise à jour, sauvegarde, suppression sans purge et restauration testées sur la série ynh3 ; mise à jour ynh4 réussie. |
| Restauration | ynh3 : disparition de l'erreur HTTP 403, droits remis automatiquement, deux historiques SHA-256 identiques après restauration. |
| Logo | ynh3 : installation neuve avec empreinte correspondant au fichier fourni ; conservation du logo observée en mise à jour. Préservation d'un logo personnalisé testée en simulation. |
| Accès | Accès SSO, redirection des requêtes non authentifiées et lecture Nginx vérifiés sur le prototype. |
| Multi-runner | Deux unités simulées distinctes, collectes et affichages séparés. |
| Runner réel | Découverte et collecte en lecture seule, sans installer le nouveau paquet sur le serveur du runner ; six tâches identiques à la version 1.1.0. |
| Historique autonome | Reprise de copies 1.1.0 avec et sans anciens journaux ; aucune perte parmi les six tâches observées. |
| Timers | Déclenchement automatique de démarrage et déclenchement calendaire avec surcharge temporaire ; planification horaire observée. Pas d'observation du déclenchement à l'heure pleine avec la configuration originale. |
| État du runner | Actif, unité chargée en échec, unité absente, réapparition : validés avec des unités simulées. ynh4 publie un état absent sans échec, puis reprend la collecte. |
| Coexistence | Aucun service en échec après nettoyage de la simulation ; interface VPN toujours présente. Le moniteur autonome 1.1.0 reste en production. |

## Limites au 8 décembre 2026 (historique)

- Migration en production et coexistence prolongée des deux installations :
  non réalisées. La fusion d’historiques divergents n’est pas prise en charge.
- Cohérence d’une sauvegarde pendant une collecte, purge explicite et rollback
  lorsque les événements historiques ne figurent plus dans le journal : non
  démontrés. Le backup automatique peut exclure data_dir ; effectuer une
  sauvegarde complète avant toute migration ou mise à jour sensible.
- Le niveau du catalogue n’est pas acquis. Les scénarios `install.root` et
  `change_url` sont exclus par conception ; l’environnement de validation
  est ARM64, pas une matrice de toutes les architectures déclarées.
- Les vérifications d’accessibilité sont ciblées ; un audit complet et les
  technologies d’assistance restent à tester. Aucune conformité WCAG/RGAA
  n’est déclarée.
- Autorisation de redistribution du favicon confirmée le 8 décembre 2026 ;
  mentions réunies dans [NOTICE.md](../NOTICE.md), inclus dans le paquet ynh5.
  Contrôler l’intégrité des ressources et licences dans les archives finales.
- La CI hébergée Codeberg n’a pas encore été activée et exécutée. Codeberg
  reste le dépôt de référence, GitHub son miroir.

## Politique de migration

L'ancien moniteur autonome utilise un historique `state.json` et un instantané
`monitor.json`. Le paquet natif utilise un répertoire privé par runner. Avant
import, contrôler le schéma et l'identité exacte de la source (unité et URL),
sauvegarder les deux installations et arrêter temporairement les collecteurs
concernés, jamais le runner de transcodage. Ne pas écraser un historique natif
contenant des événements non présents dans l'ancien état. La copie doit être
privée, avec le propriétaire du service natif et des modes restrictifs. Le
nouveau collecteur doit régénérer l'instantané web ; ne pas copier l'état privé
ni les journaux bruts dans la racine web. Comparer les identifiants des tâches
et les compteurs avant d'arrêter définitivement l'ancien moniteur. Conserver
les sauvegardes pour le retour arrière.

Le scénario d’import natif a été validé en laboratoire (voir ci-dessous).
Ne pas utiliser ce guide comme une migration automatique en production.

## Premier passage Package Checker (ynh4, 8 décembre 2026)

Sur Debian 12 ARM64 / YunoHost 12.1.43 en conteneur Incus : installation
et réinstallation fonctionnelles avec signalement de la racine 0755 ;
sauvegarde/restauration (y compris sur système vierge) et mise à jour
vers la même version réussies. Linter initialement bloqué par jsonschema,
puis exécuté avec signalements nom, Nginx, SSO et absence du catalogue.
Le scénario n'incluait aucun runner actif. Le candidat ynh5 corrige
les permissions, le manifeste et les en-têtes.


## Second passage Package Checker (ynh5, 8 décembre 2026)

Référence de code : commit `6095b8a` (avant finalisation éditoriale).
YunoHost 12.1.43 stable, Debian 12 ARM64, Incus 6.0.4 sur hôte Debian 13.
L’image locale a été reconstruite à partir de Debian Bookworm ARM64 ; le
script de reconstruction du checker a été adapté localement pour l’alias
`arm64` (architecture native `aarch64`). Aucun changement aux critères des tests.

| Scénario | Résultat |
| --- | --- |
| Package linter | OK (2 avertissements, 3 améliorations possibles dans le résumé) |
| Installation sous-chemin et réinstallation | OK |
| Sauvegarde/restauration, dont système vierge | OK |
| Mise à jour vers la même version | OK |

Durée globale 4 min 43 s. Pic RAM de l’installation 82 Mo ; variation RAM
après installation 18 Mo ; variation disque 4,4 Mo ; sauvegarde 1,1 Mo.
Mesures propres à ce scénario sans runner actif, pas un benchmark général.
Le contrôle des droits du répertoire d’installation ne signale plus d’erreur.
Le résumé affiche néanmoins `Global level: 0 (Broken)` et le linter relève
l’absence du catalogue. Ce niveau n’est pas masqué ni présenté comme une
certification ; les quatre scénarios sélectionnés ont réussi.

Empreinte SHA-256 du rapport complet conservé localement :
`91df9343c1dd4527516e18261a04f32d1ec60e58f143580373fd4c1c1b21a786`.
Le rapport brut n’est pas publié.

## Import natif et rollback (ynh5, 8 décembre 2026)

Dans un conteneur Incus distinct : le collecteur original 1.1.0 (empreinte
identique au collecteur en production) a lu six événements systemd simulés.
Aucun transcodage réel ni connexion à une instance externe. Import atomique
vers un état natif neuf, puis service natif exécuté sans modification du code.
Les deux tâches (HLS et Web), une vidéo identifiée, les 7,013 secondes cumulées,
les identifiants, l’origine et la date initiale ont été conservés à l’identique.
Les deux fichiers originaux ont conservé leurs empreintes SHA-256. Instantané
privé et web identiques ; www-data peut lire l’instantané web mais pas l’état
privé ; la requête HTTP non authentifiée renvoie 302.

Après enregistrement d’une application runner fictive, la découverte normale
YunoHost a réussi. Une copie de test du paquet provoquait volontairement un
échec après le remplacement du code. YunoHost a créé sa sauvegarde de sécurité
(BACKUP_CORE_ONLY), retiré le paquet défectueux et restauré automatiquement
ynh5. Aucun snapshot Incus n’a été utilisé pour le retour arrière. Empreinte du
collecteur, compteurs, tâches, événements par curseur, origine, date initiale,
publication web et ACL vérifiés ; timer réactivé et aucun service en échec.
La redirection HTTP 302 et les empreintes des fichiers 1.1.0 sont inchangées.
Les journaux étaient toujours disponibles : ce scénario ne prouve pas la
conservation indépendante du journal. Les serveurs de production sont restés
inchangés.

Chromium, dernier contrôle macOS du commit `6095b8a` : cinq langues, liens,
états normal/inactif/absent/incident/obsolescence, sélection et isolation des
runners, reflow 320 px, graphique et clavier : OK.

## Validation du paquet 2.0.0~ynh6 — 10 décembre 2026

Le code applicatif est distribué séparément, avec vérification SHA256
et installation par `ynh_setup_source`.

| Environnement AMD64 | Package Checker | Durée |
|---|---|---|
| YunoHost 12.1.41.2 stable | 5/5 | 25 min 47 s |
| YunoHost 13.0.10 testing | 5/5 | 22 min 08 s |

Scénarios validés :

- Package linter.
- Installation et réinstallation sous-chemin.
- Sauvegarde et restauration.
- Mise à jour vers la même version.
- Migration depuis 2.0.0~ynh5 (commit 6647309).

Tests Python du paquet : 18/18 réussis.
Ruff et formatage conformes.
README généré avec le générateur officiel YunoHost.

Les tests Package Checker ont été réalisés sans runner actif.
Le checker local utilise des commandes Incus non interactives
pour éviter les interruptions liées aux WebSockets.
Les critères de validation restent inchangés.

Le linter conserve un avertissement et trois améliorations possibles.
Le niveau global reste à 0 en raison des signalements du catalogue.
Aucune certification officielle ne peut être revendiquée.

Distribution HTTPS validée sur Codeberg et GitHub : archives et fichiers SHA256 strictement identiques aux originaux.
CI locale avec téléchargement HTTPS : 18/18 tests réussis, Ruff et formatage conformes.
## Validation des dépôts publics — 10 décembre 2026

YunoHost 12.1.41.2 stable, Debian 12 AMD64, conteneurs Incus isolés.

- Installation de ynh5 depuis un clone du dépôt historique.
- Sauvegarde native YunoHost et snapshot Incus.
- Migration vers ynh6 depuis le nouveau dépôt GitHub.
- Téléchargement de la source applicative depuis Codeberg.
- Intégrité des quatre fichiers applicatifs contrôlés.
- Permissions et ACL conformes.
- Accès non authentifié : HTTP 302.
- Authentification SSO et accès administrateur : HTTP 200.
- Validation du JSON et des ressources CSS et JavaScript.
- Installation neuve depuis le nouveau dépôt GitHub : réussie.
- Configuration Nginx valide.

Ces scénarios ne comportaient aucun runner actif.
Aucun serveur de production modifié.

La CI distante reste à valider.


## Validation du paquet 2.0.0~ynh7 — 10 décembre 2026

### Corrections et améliorations

- Régénération automatique du portail SSO après enregistrement du logo.
- Conservation du logo personnalisé par un administrateur.
- Descriptions courtes et longues en français, anglais, espagnol,
  italien et allemand.
- Documentation du prérequis PeerTube Remote Runner.
- Archive applicative 2.0.0 inchangée.

### Tests réalisés

| Contrôle | YunoHost 12.1.41.2 | YunoHost 13.0.10 testing |
|---|---|---|
| Installation neuve | OK | OK |
| Enregistrement automatique du logo SSO | OK | OK |
| Mise à jour ynh6 vers ynh7 | OK | OK, limitation SSO ci-dessous |
| Sauvegarde et restauration | OK | OK |
| Recréation du logo après suppression du cache | OK | OK |
| Conservation du logo personnalisé en mise à jour | OK | OK |
| Lecture native des cinq langues | OK | OK |
| Validation Nginx | OK | OK |

Les scripts testés sur YunoHost 12 sont identiques à ceux du
candidat final. Les traductions ajoutées ensuite ont été contrôlées
avec le lecteur natif de manifestes de YunoHost 12.

Tests unitaires : 20/20 sur macOS et Debian.
Ruff, formatage et intégrité SHA256 : conformes.

### Limitation observée sur YunoHost 12 et 13

Après une mise à jour depuis ynh6, le portail peut conserver les
anciennes descriptions courtes alors que les cinq langues sont
correctement présentes dans le manifeste installé.

Le remplacement du manifeste intervient après le script de mise
à jour du paquet. Une régénération manuelle du SSO résout le problème :

    sudo yunohost app ssowatconf

Aucun contournement spécifique ajouté au paquet.
Signalement publié : https://github.com/YunoHost/issues/issues/2937.

### Validation en conditions réelles

Le paquet ynh6 a été installé sur un serveur YunoHost disposant
d'un PeerTube Remote Runner actif.

La découverte automatique, la collecte horaire et la récupération
des six tâches historiques ont été vérifiées.
Le défaut initial du logo SSO a été reproduit puis corrigé manuellement.

La mise à jour en production vers ynh7 a réussi le 10 décembre 2026
sur YunoHost 12.1.43, après sauvegarde complète de l'application.

- Runner et timer de collecte actifs.
- Six tâches historiques conservées.
- Une vidéo identifiée.
- Quatre transcodages HLS et deux transcodages Web.
- Durée cumulée inchangée : 646,394 secondes.
- Logo SSO correctement enregistré.
- Configuration Nginx valide.
- Limitation d'actualisation des descriptions SSO également reproduite
  sur YunoHost 12, puis résolue par `yunohost app ssowatconf`.
- Cinq langues présentes après régénération du portail.

Les pipelines Woodpecker des branches main et testing sont réussis.

### Intégration continue Woodpecker

Accès Codeberg CI obtenu le 10 décembre 2026.

Premiers pipelines réussis sur les branches ci-validation :

- Code source applicatif 2.0.0.
- Paquet YunoHost 2.0.0~ynh6.

Les statuts des deux pipelines sont confirmés.
Le candidat ynh7 a également réussi la CI distante :

- Code source : pipeline 2, commit 250860f, 21 secondes.
- Paquet ynh7 : pipeline 2, commit 96bed2f, 12 secondes.

Les deux pipelines ont été exécutés sur ci-validation.

Ces validations ne constituent pas une certification officielle
ni une acceptation au catalogue YunoHost.

## Package Checker final ynh7 — 10 décembre 2026

- Commit : `5b214196365fc3060d3880606e426e84af3db525`.
- YunoHost 12.1.41.2 stable AMD64 : 5/5.
- Durée : 25 min 51 s.
- Rapport SHA256 :
  `427d1eff9e84b0e3031ecdb4337ac0f72b12b7a1079c194665ca71a1a5cab572`.

## Candidat 2.0.0~ynh8

- Implémentation de change_url.
- Quatre protections systemd supplémentaires.
- README généré officiellement.
- Tests unitaires macOS : 24/24.
- Ruff, formatage et archive source : conformes.
- Package Checker YunoHost 12.1.41.2 stable AMD64 : 6/6.
- Package Checker YunoHost 13.0.10 testing AMD64 : 6/6.
- Validation du collecteur sous Linux : réussie sur les deux versions.

Commit fonctionnel testé :
`aa210564d323a7f08011140a85df67dff500159f`.

### Rapports Package Checker

| Environnement | Résultat | Durée |
|---|---|---|
| Debian 12 / YunoHost 12 | 6/6 | 28 min 13 s |
| Debian 13 / YunoHost 13 | 6/6 | 26 min 13 s |

SHA256 des rapports :

- Bookworm : `dd0935b4397840d8fdb9254abcb4621d23022e37f87b78d45287eb55c2c7f4bf`
- Trixie : `ce84b08319bc1fdb971e8ce48ca1a2db1a15e87eefec3b2c785f402e0ac7b9cd`

Le niveau global reste à 0 en raison de l'absence du paquet
dans le catalogue officiel. Les six scénarios réussissent.

Le linter ne signale plus les recommandations concernant
change_url, le README généré et le confinement du collecteur.

### Validation fonctionnelle complémentaire

Tests réalisés dans des conteneurs Incus AMD64 sous YunoHost 12 et 13,
avec un runner simulé et des événements inscrits dans le journal systemd.

- Découverte automatique du runner : OK.
- Migration de ynh7 vers ynh8 : OK.
- Exécution du collecteur avec les nouvelles protections : OK.
- Conservation des tâches, identifiants et durées : OK.
- Absence de doublons : OK.
- Conservation du PID et de l'identifiant d'exécution du runner : OK.
- Changement de domaine et de chemin : OK.
- Conservation byte pour byte des données lors du changement d'URL : OK.
- Conservation des permissions : OK.
- Refus du déplacement à la racine : OK.
- Restauration automatique de la configuration Nginx : OK.
- Protection des ressources contre les accès anonymes : OK.
- Authentification SSO et accès aux données JSON : OK.
- Déclenchement automatique du collecteur par systemd : OK.
- Rétablissement du timer horaire sans surcharge temporaire : OK.

Chaque environnement conserve deux tâches simulées,
une vidéo distincte et une durée cumulée inchangée.

Aucun transcodage réel ni connexion à une instance externe
n'a été effectué pendant ces tests.

### Limites et validations restantes

Les surcharges systemd propres aux conteneurs LXC neutralisent
certaines protections préexistantes, notamment NoNewPrivileges.
La validation complète hors conteneur reste nécessaire.

- Woodpecker CI : validée.
- Mise à jour et validation en production : réussies.
- Intégration au catalogue officiel : à soumettre.

### Validation Woodpecker CI

Commit : `fc0a5f696184003850ff255a70b2c95fa335a77c`.

| Pipeline | Branche | Résultat | Durée |
|---|---|---|---|
| 7 | ynh8-development | OK | 10 s |
| 8 | main | OK | 15 s |
| 9 | testing | OK | 29 s |

https://ci.codeberg.org/repos/18551

Branches main et testing synchronisées sur Codeberg et GitHub.

### Validation en production — 11 décembre 2026

Environnement : Debian 12 AMD64, YunoHost 12.1.43 stable,
avec un PeerTube Remote Runner réel et actif.

- Sauvegarde complète préalable : OK.
- Migration de ynh7 vers ynh8 sans mise à jour forcée : OK.
- Collecteur systemd durci hors conteneur : OK.
- NoNewPrivileges, SystemCallFilter, SystemCallArchitectures,
  SystemCallErrorNumber et MemoryDenyWriteExecute configurés : OK.
- Absence de surcharge systemd : OK.
- Conservation intégrale des événements historiques : OK.
- Conservation des identifiants et durées des tâches : OK.
- Absence de doublons : OK.
- Publication des données JSON : OK.
- Conservation du PID et de l'identifiant d'exécution du runner : OK.
- Configuration Nginx : OK.
- Timer horaire actif et activé au démarrage : OK.
- Affichage du tableau de bord confirmé dans le navigateur : OK.

Historique réel conservé :

- 6 tâches terminées.
- 4 tâches HLS et 2 tâches Web.
- 1 vidéo distincte.
- 646,394 secondes de transcodage.

La validation du collecteur hors conteneur est réussie.
Le paquet n'a pas encore été accepté dans le catalogue officiel.

## Validation du paquet 2.0.0~ynh9 — 11 décembre 2026

### Refactorisation

- Helpers publics YunoHost 2.1 et configuration explicite des cycles de vie.
- Réduction de `_common.sh` de 92 à 70 lignes.
- Suppression du mécanisme privé d'enregistrement du logo du portail.
- Conservation des ACL, de la séparation des données et des unités instanciées.
- Tests supplémentaires de gestion des timers.
- Archive applicative 2.0.0 inchangée.

Commit technique testé : `5a282c61816134a7874fbc6978ab98ceb906e213`.
Commit déployé en production : `b45a24b` (badge README uniquement
depuis le commit technique testé).

### Tests automatisés

- Tests unitaires macOS : 24/24.
- Syntaxe Bash, Ruff, formatage, SHA256 de la source : conformes.

| Environnement AMD64 | Package Checker | Durée |
|---|---|---|
| Debian 12 / YunoHost 12.1.41.2 stable | 7/7 | 34 min 23 s |
| Debian 13 / YunoHost 13.0.10 testing | 7/7 | 29 min 22 s |

Sur les deux environnements : linter, installation/réinstallation sous-chemin,
sauvegarde/restauration, mise à jour même version, migrations depuis ynh5
et ynh8, changement d'URL : OK.

SHA256 des rapports conservés localement :

- Bookworm : `578218961b288fa516919c3aa202f81667d76aed61222c78c5a4ba9ac74825ee`
- Trixie : `dd6e752200a9b9cbdca62f775bc8152b0e68755c6671b0888a8774b6ccc87a73`

Les campagnes Package Checker ne comportaient aucun runner détecté.
Le résumé affiche deux avertissements, une amélioration possible et un
niveau global 0 (Broken). Les signalements du catalogue et du README
subsistent. Le README reste adapté hors catalogue pour conserver des liens
fonctionnels ; le générateur officiel a été exécuté et son résultat comparé.

### Migrations avec runners simulés

Migration ynh8 vers ynh9 réussie sur les deux versions de YunoHost en Incus :

- Collecte initiale réussie ; timers actifs et activés.
- PID et InvocationID du runner inchangés.
- Totaux, tâches, événements historiques et origine conservés.
- Lecture de l'instantané web par www-data autorisée ; état privé et
  configuration du runner non lisibles par www-data.
- ACL et configuration Nginx conformes.

### Production — Debian 12 AMD64 / YunoHost 12.1.43 stable

- Sauvegarde complète native avant migration : état et instantané privés
  vérifiés par SHA256 par rapport aux fichiers présents sur le serveur.
- Migration ynh8 vers ynh9 sans mise à jour forcée : OK.
- Runner réel maintenu actif, PID et InvocationID inchangés.
- Collecteur exécuté avec succès (code 0), timer actif et activé.
- Historique : 70 événements avant et après, aucun ancien événement perdu.
- Permissions ACL, isolation des données privées et Nginx : OK.
- Interface du moniteur confirmée accessible dans le navigateur.

### Limites et travaux restants pour ynh9

- Installation à la racine exclue par conception ; change_url est testé.
- Matrice ynh9 AMD64 uniquement ; les tests ARM64 des versions précédentes
  ne constituent pas une validation ARM64 de ynh9.
- Les surcharges systemd de LXC limitent les tests de confinement.
- Restauration de la nouvelle sauvegarde de production et rollback après
  échec volontaire de ynh9 non testés.
- Cohérence d'une sauvegarde pendant une collecte et préservation de
  l'historique lors d'un rollback sans journal ancien non démontrées.
- CI distante ynh9 à valider après publication ; CI ynh8 déjà validée.
- Intégration au catalogue et appréciation des mainteneurs en attente.
  Aucun niveau officiel de qualité ni certification revendiqués.

## Validation du paquet 2.0.0~ynh10 — 11 décembre 2026

### Lisibilité et maintenabilité

- Commentaires explicites pour chaque fonction de _common.sh.
- Structure des scripts rapprochée du modèle example_ynh.
- Imports adaptés aux contextes d'exécution de YunoHost.
- Documentation des scripts Python de provisionnement et restauration.
- Justification des rechargements systemd pour les unités instanciées.
- Archive applicative 2.0.0 inchangée.

Commit technique testé :
`6f9e2a51aea26b20c2bd8bd7266061e5a51ebcdf`.

### Tests automatisés

- Tests unitaires macOS : 24/24.
- Syntaxe Bash, Ruff, formatage et SHA256 : conformes.

| Environnement AMD64 | Package Checker | Durée |
|---|---|---|
| Debian 12 / YunoHost 12.1.41.2 stable | 8/8 | 36 min 09 s |
| Debian 13 / YunoHost 13.0.10 testing | 8/8 | 33 min 49 s |

Installation, réinstallation, sauvegarde, restauration,
mise à jour, migrations depuis ynh5, ynh8 et ynh9,
changement d'URL : réussis.

SHA256 des rapports :

- Bookworm : `0c55f257b17b1d7a864a12c925bfc740368b3902841cf8cf22e59bfdf60d3642`
- Trixie : `01a80ea512dbfb4a65b7811be59a689f2c3fe467f129120c8af348bf9bd3c43f`

Le premier passage Trixie a été interrompu par un manque
d'espace disque. Le second passage a réussi sans modification
du paquet. Le rapport initial est conservé.

Les avertissements du README et du catalogue subsistent.
Le niveau global reste à 0 (Broken).

### Migrations avec runners simulés

Migration ynh9 vers ynh10 réussie sur les deux environnements :

- PID et InvocationID inchangés.
- Collecteur exécuté avec succès.
- Timers actifs et activés.
- Configuration des runners inchangée.
- ACL et protection des données privées vérifiées.
- Configuration Nginx valide.
- Compteurs, tâches et origine conservés.
- 14 événements avant et après sur chaque environnement.
- Aucun événement perdu.

### Limites

- Package Checker exécuté sans runner détecté.
- Tests complémentaires avec runners simulés uniquement.
- Matrice ynh10 AMD64 uniquement.
- Limites de confinement propres aux conteneurs LXC.
- Restauration des snapshots et rollback volontaire non testés.
- CI distante ynh10 validée (pipelines 16, 17 et 18).
- Déploiement ynh10 en production réussi.
- Appréciation des mainteneurs et intégration au catalogue en attente.

### Intégration continue Woodpecker

Commit : `36dffe2f0f2f29f9c10dabf851ef8174bbfd64f6`.

| Pipeline | Branche | Résultat |
|---|---|---|
| 16 | refactor/ynh10-readability | OK |
| 17 | main | OK |
| 18 | testing | OK |

Branches main et testing synchronisées sur Codeberg et GitHub.

### Validation en production — 11 décembre 2026

Debian 12 AMD64 / YunoHost 12.1.43 stable.

- Sauvegarde native complète et intégrité des données vérifiées.
- Migration de ynh9 vers ynh10 réussie.
- Runner réel maintenu actif sans redémarrage.
- PID et InvocationID inchangés.
- Collecteur exécuté avec succès.
- Timer actif et activé.
- Permissions, ACL et isolation des données privées vérifiées.
- Configuration Nginx valide.
- 70 événements historiques conservés sur 70.
- 12 tâches conservées sur 12.
- Compteurs, durées et origine inchangés.
- Affichage du tableau de bord confirmé dans le navigateur.

La restauration effective de la sauvegarde et le rollback
volontaire de ynh10 restent non testés.
