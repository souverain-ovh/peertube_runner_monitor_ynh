# Qualité du paquet YunoHost

Les contrôles JavaScript, CSS et navigateur relèvent du dépôt applicatif.

## Préparation

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-dev.txt

## Contrôles locaux

    PYTHON=.venv/bin/python bash scripts/check_quality.sh

Avec une archive locale :

    PYTHON=.venv/bin/python bash scripts/check_quality.sh /chemin/source.tar.gz

Le script vérifie le SHA256, extrait les sources temporairement,
exécute Ruff et les tests unitaires du paquet.

## Intégration continue

Woodpecker utilise Python 3.11 et récupère les sources via HTTPS.
La CI hébergée reste à valider après publication.

## Package Checker

Tests sous YunoHost 12 et 13 avec Incus.
Voir [VALIDATION.md](VALIDATION.md).
