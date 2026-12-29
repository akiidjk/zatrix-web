#!/bin/bash
# shoot.sh NAME THEME USER STEPS: signs in to the sample homeserver in a real Zatrix without a window
# and saves a picture as out/NAME.png.
# THEME: 0 Mono, 1 Paper, 2 Cobalt. STEPS: what NanoUI does before the picture, like "click:General;live:1".
# ZATRIX is the binary. SIZE (1440x900) and WAIT (seconds for the first sync) are optional.
#
# Needs Docker, Python with NumPy and Pillow, and Zatrix built with -Dcrypto=true -Dmath=true. In this folder:
#   export POSTGRES_PASSWORD=$(openssl rand -hex 16) SYNAPSE_PORT=18008
#   docker compose -p zatrix-shots up -d --wait
#   python3 art.py img && python3 seed.py img
#   ZATRIX=~/zatrix/zig-out/bin/zatrix ./shoot.sh mono 0 ada "click:Observing log;live:2"
#   docker compose -p zatrix-shots down -v
set -eu
here=$(dirname "$(readlink -f "$0")")
zatrix=$(readlink -f "${ZATRIX:?Set the path of the zatrix binary}")
# A home of its own, so that the real accounts and settings of this computer stay out of it.
run=$(mktemp -d)
trap 'rm -rf "$run"' EXIT
mkdir -p "$run/zatrix" "$run/rt" "$here/out"
chmod 700 "$run/rt"
printf '{"theme":%s,"app":{}}' "$2" > "$run/zatrix/settings.json"
login="resize:${SIZE:-1440x900};click:https://matrix.example.org;type:http://127.0.0.1:18008;click:@name:example.org;type:$3;click:Enter password;type:clear-skies-ahead;click:Sign in;live:${WAIT:-5};"
cd "$here/out"
env -i PATH=/usr/bin HOME="$run" XDG_DATA_HOME="$run" XDG_RUNTIME_DIR="$run/rt" LANG=en_GB.UTF-8 \
  timeout 100 "$zatrix" --nanoui-snapshot="$here/out/$1.png" --nanoui-script="$login${4:-}"
