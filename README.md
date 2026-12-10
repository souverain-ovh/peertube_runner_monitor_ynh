# PeerTube Monitor, packaged for YunoHost

[![Woodpecker CI](https://ci.codeberg.org/api/badges/18551/status.svg?branch=main)](https://ci.codeberg.org/repos/18551)

Monitor local PeerTube remote runners.

**Package version:** 2.0.0~ynh7

This package is not yet listed in the official YunoHost application catalog.
This temporary README will be regenerated using the official YunoHost generator upon catalog integration.

## Installation

    sudo yunohost app install https://github.com/souverain-ovh/peertube_runner_monitor_ynh

## Upgrade from the previous repository

Create a full backup before upgrading. Test on a non-production system first.

    sudo yunohost app upgrade peertube_runner_monitor -u https://github.com/souverain-ovh/peertube_runner_monitor_ynh

## Screenshot

![PeerTube Monitor](./doc/screenshots/screenshot.png)

## Source code and repositories

- Application source: https://codeberg.org/souverain/peertube-runner-monitor
- YunoHost package: https://codeberg.org/souverain/peertube_runner_monitor_ynh
- GitHub mirror: https://github.com/souverain-ovh/peertube_runner_monitor_ynh

## Validation

| Environment | Package Checker |
|---|---|
| YunoHost 12 stable (AMD64) | 5/5 |
| YunoHost 13 testing (AMD64) | 5/5 |

The Package Checker scenarios were completed without an active runner.
No official catalog quality level is claimed.

See [validation details](docs/VALIDATION.md).

## Developer information

- [Development](docs/DEVELOPMENT.md)
- [Packaging](docs/PACKAGING.md)
- [Quality checks](docs/QUALITY.md)
- [Security](docs/SECURITY-DESIGN.md)
