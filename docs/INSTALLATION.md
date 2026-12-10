# Installation et mise à jour

PeerTube Remote Runner doit être installé sur le même serveur YunoHost :
https://apps.yunohost.org/app/peertube_remote_runner

Le Monitor est indépendant et fonctionne en lecture seule.
Le paquet n'est pas encore référencé dans le catalogue officiel.

## Installation depuis le dépôt public

    sudo yunohost app install https://github.com/souverain-ovh/peertube_runner_monitor_ynh

## Mise à jour

Effectuer une sauvegarde complète avant toute mise à jour.

    sudo yunohost app upgrade peertube_runner_monitor -u https://github.com/souverain-ovh/peertube_runner_monitor_ynh

## Dépôts

- Codeberg : https://codeberg.org/souverain/peertube_runner_monitor_ynh
- GitHub : https://github.com/souverain-ovh/peertube_runner_monitor_ynh

[![Woodpecker CI](https://ci.codeberg.org/api/badges/18551/status.svg?branch=main)](https://ci.codeberg.org/repos/18551)

Voir [VALIDATION.md](VALIDATION.md) pour les résultats des tests.
