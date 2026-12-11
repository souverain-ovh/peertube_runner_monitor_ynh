#!/usr/bin/env python3
"""Configure the monitor for each discovered PeerTube runner.

Called during installation, upgrade and restoration.
Creates per-runner configuration and storage directories.
Never modifies the PeerTube runner services themselves.
"""

import grp
import os
import pwd
import re
import stat
import sys
from pathlib import Path

from collector import atomic_json, load_json
from discover import discover, manifest

ID = re.compile(r'peertube_remote_runner(?:__[0-9]{1,10})?')


def directory(path, uid, gid, mode):
    """Create a real directory with explicit ownership and permissions."""
    path.mkdir(exist_ok=True)
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise ValueError(f'Not a real directory: {path.name}')
    os.chown(path, uid, gid, follow_symlinks=False)
    path.chmod(mode)


def provision(install, data, app):
    """Configure discovered runners while retaining existing histories."""
    if (
        app != 'peertube_runner_monitor'
        or install != Path('/var/www') / app
        or data != Path('/var/lib') / app
    ):
        raise ValueError('Unexpected package paths')
    uid = pwd.getpwnam(app).pw_uid
    gid = grp.getgrnam(app).gr_gid
    web_gid = grp.getgrnam('www-data').gr_gid
    # Discover runner services without changing their configuration.
    configs = discover()
    index = manifest(configs)
    config_dir = install / 'config'
    public = install / 'web' / 'runners'
    # All parent directories are root-owned; the app can write only inside
    # its per-runner directories. Never recursively traverse app-owned trees as root.
    directory(config_dir, 0, gid, 0o750)
    directory(data, 0, gid, 0o750)
    directory(public, 0, 0, 0o755)
    desired = {c['unit'].removesuffix('.service'): c for c in configs}
    # Reject origin changes before updating any runner configuration.
    for key, config in desired.items():
        old = config_dir / f'{key}.json'
        if old.exists() and load_json(old) != config:
            raise ValueError('Runner origin changed; archive old history before reconfiguration')
    # Configure private storage and web snapshots separately.
    for key, config in desired.items():
        private = data / key
        published = public / key
        directory(private, uid, gid, 0o700)
        directory(published, uid, web_gid, 0o2750)
        # Restore may have assigned a different numeric UID. Only known regular
        # files are adjusted, with no symlink following and no hard links.
        for folder, names, group, mode in (
            (private, ('state.json', 'monitor.json', 'collector.lock'), gid, 0o600),
            (published, ('monitor.json',), web_gid, 0o640),
        ):
            for name in names:
                path = folder / name
                try:
                    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                except FileNotFoundError:
                    continue
                try:
                    info = os.fstat(fd)
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise ValueError('Unexpected monitor file type')
                    os.fchown(fd, uid, group)
                    os.fchmod(fd, mode)
                finally:
                    os.close(fd)
        target = config_dir / f'{key}.json'
        atomic_json(target, config, mode=0o640)
        os.chown(target, 0, gid)
    # Retain private history but prevent retired runners from being served.
    for target in config_dir.glob('*.json'):
        if ID.fullmatch(target.stem) and target.stem not in desired:
            # Keep config to detect changed origins if that runner returns.
            # Timers use the active index, not the config directory.
            old_public = public / target.stem
            if old_public.exists():
                directory(old_public, 0, 0, 0o700)
    # Publish the index used by the dashboard and collection timers.
    atomic_json(install / 'web' / 'runners.json', index, mode=0o644)


if __name__ == '__main__':
    if len(sys.argv) != 4 or os.geteuid() != 0:
        sys.exit('Run only from the privileged package lifecycle')
    provision(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
