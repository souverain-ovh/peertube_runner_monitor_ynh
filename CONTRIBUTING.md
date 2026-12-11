# Contributing to PeerTube Monitor for YunoHost

Thank you for your interest in contributing!

## Project scope

This repository contains the YunoHost package.
The application source code is maintained separately:

https://codeberg.org/souverain/peertube-runner-monitor

## Packaging guidelines

- Follow the [YunoHost packaging documentation](https://doc.yunohost.org/dev/packaging/).
- Follow the structure of [example_ynh](https://github.com/YunoHost/example_ynh).
- Prefer official YunoHost helpers.
- Keep scripts readable and document non-standard operations.
- Preserve security mechanisms and historical data.
- Never modify or restart the PeerTube Remote Runner itself.

## Testing

- Run the checks provided by `scripts/check_quality.sh`.
- Validate packaging changes using the YunoHost Package Checker.
- Test installations and upgrades in an isolated environment.
- Document test results and known limitations.

See [PACKAGING.md](docs/PACKAGING.md) and
[VALIDATION.md](docs/VALIDATION.md).

## Submitting changes

- Keep changes focused and explain their purpose.
- Submit pull requests against the `testing` branch.
- Ensure continuous integration checks pass.

Contributions must comply with the project license.
