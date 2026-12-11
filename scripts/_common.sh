#!/bin/bash

# Check the expected application ID and directories before
# performing privileged filesystem operations.
prm_assert_paths() {
    [[ "$app" == peertube_runner_monitor &&
       "$install_dir" == /var/www/peertube_runner_monitor &&
       "$data_dir" == /var/lib/peertube_runner_monitor ]]
}

# Stop the monitor's timers and collectors before changing files.
# Never stop or restart the PeerTube runners themselves.
prm_stop_timers() {
    local cfg id unit
    [[ -f "/etc/systemd/system/$app@.timer" ]] || return 0
    for cfg in "$install_dir"/config/peertube_remote_runner*.json; do
        [[ -f "$cfg" ]] || continue
        id="${cfg##*/}"
        id="${id%.json}"
        [[ "$id" =~ ^peertube_remote_runner(__[0-9]{1,10})?$ ]] || return 1
        unit="$app@$id.timer"
        if systemctl is-enabled --quiet "$unit"; then
            systemctl disable --now "$unit"
        else
            systemctl stop "$unit"
        fi
        systemctl stop "$app@$id.service"
    done
}

# Download the verified upstream archive into a temporary directory.
# Deploy only the required files with explicit ownership and modes.
prm_copy_sources() (
    local stage source_dir package_dir
    package_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
    stage="$(mktemp -d)" || return 1
    trap "rm -rf -- \"$stage\"" EXIT
    source_dir="$stage/source"
    mkdir -p "$source_dir"
    # Stage the archive separately from existing writable runner data.
    ynh_setup_source --dest_dir="$source_dir" || return 1
    python3 "$source_dir/scripts/prepare_assets.py" --check || return 1
    install -d -o root -g "$app" -m 0750 "$install_dir"
    install -d -o root -g root -m 0755 "$install_dir/web" "$install_dir/web/fonts" "$install_dir/web/runners"
    install -d -o root -g "$app" -m 0750 "$install_dir/config" "$data_dir"
    install -o root -g "$app" -m 0640 "$source_dir/collector.py" "$source_dir/discover.py" "$install_dir/"
    install -o root -g "$app" -m 0640 "$package_dir/provision_runners.py" "$install_dir/"
    install -o root -g root -m 0644 \
        "$source_dir"/web/{index.html,runner.js,i18n.js,runner.css,theme-fonts.css,favicon.png,peertube-logo.svg} \
        "$install_dir/web/"
    install -o root -g root -m 0644 \
        "$source_dir"/web/fonts/{LibreBaskerville,LibreCaslonDisplay,SourceSans3}{.ttf,-OFL.txt} \
        "$install_dir/web/fonts/"
    install -o root -g root -m 0644 "$source_dir/LICENSE" "$source_dir/LICENSE-ALF.md" "$source_dir/NOTICE.md" "$install_dir/"
)

# Allow Nginx to traverse the installation directory without
# listing it or accessing private runner configuration.
prm_restrict_install_dir() {
    chown root:"$app" "$install_dir" &&
    setfacl -b "$install_dir" &&
    setfacl -k "$install_dir" &&
    chmod 0750 "$install_dir" &&
    setfacl -m u:www-data:--x "$install_dir"
}

# Read the discovered runner IDs, collect an initial snapshot
# and enable the hourly monitor timer for each runner.
prm_start_timers() {
    local id ids
    ids=$(python3 -c 'import json,sys; print("\n".join(r["id"] for r in json.load(open(sys.argv[1]))["runners"]))' "$install_dir/web/runners.json") || return 1
    [[ -n "$ids" ]] || return 0
    while read -r id; do
        [[ "$id" =~ ^peertube_remote_runner(__[0-9]{1,10})?$ ]] || return 1
        # First collection can fail (e.g. unavailable journal); timer retries.
        if ! ynh_systemctl --service="$app@$id.service" --action=start --log_path=systemd; then
            ynh_print_warn "Initial collection failed for $id; inspect its service journal."
        fi
        systemctl enable --now "$app@$id.timer" || return 1
    done <<< "$ids"
}
