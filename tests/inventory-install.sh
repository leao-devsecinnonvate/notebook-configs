#!/usr/bin/env bash
set -euo pipefail
export HOME
HOME=$(mktemp -d)
trap 'rm -rf -- "$HOME"' EXIT
project="$HOME/notebook-configs"
mkdir -p "$project/bin" "$HOME/mock"
cp -r scripts inventory setup.sh .gitignore "$project/"
cp bin/inventory "$project/bin/"
cd "$project"
git init -q
git check-ignore local/inventory/history/example.json
export PATH="$HOME/mock:$PATH"
printf '#!/bin/bash\nexit 0\n' > "$HOME/mock/systemctl"
chmod +x "$HOME/mock/systemctl"
bash setup.sh 11-inventory >/dev/null
[[ ! -e "$HOME/.local" ]]
bash setup.sh --apply 11-inventory >/dev/null
if bash setup.sh --apply 11-inventory 2>/dev/null; then exit 1; fi
desktop-file-validate "$HOME/.local/share/applications/inventory.desktop"
python3 - <<'CHECK'
from configparser import ConfigParser
from pathlib import Path
from shlex import split
units = Path.home()/".config/systemd/user"
for task, period in (("metrics", "Tue..Sun *-*-* 09:00:00"), ("update", "Mon *-*-* 09:00:00")):
  config = ConfigParser(interpolation=None)
  assert len(config.read(sorted(units.glob("inventory-"+task+".*")))) == 2
  assert config["Timer"]["OnCalendar"] == period
  assert config["Timer"].getboolean("Persistent")
  assert config["Install"]["WantedBy"] == "timers.target"
  assert split(config["Service"]["ExecStart"]) == [str(Path.home()/".local/bin/inventory"), task]
CHECK
if [[ ${VERIFY_SYSTEMD:-0} == 1 ]]; then
  systemd-analyze --user verify "$HOME"/.config/systemd/user/inventory-*
fi
"$HOME/.local/bin/inventory" status >/dev/null
