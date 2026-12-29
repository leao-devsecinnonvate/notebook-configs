: "${apply:?Use setup.sh}"
(( $# == 0 )) || die 'Etapa sem argumentos.'
unit_dir="$HOME/.config/systemd/user"
launcher="$HOME/.local/share/applications/inventory.desktop"
command_path="$HOME/.local/bin/inventory"
targets=("$command_path" "$launcher")
for task in update metrics; do
  targets+=("$unit_dir/inventory-$task.service" "$unit_dir/inventory-$task.timer")
done
for target in "${targets[@]}"; do
  [[ ! -e "$target" && ! -L "$target" ]] || die "Destino existente: $target"
done
printf 'Criar %s\n' "${targets[@]}"
echo 'Ativar inventário semanal e métricas diárias no systemd do usuário.'
(( apply )) || return 0
for tool in systemctl python3 firefox; do
  type -P "$tool" >/dev/null || die "Falta $tool"
done
systemctl --user list-timers >/dev/null || die 'Sessão systemd indisponível.'
mkdir -p "$unit_dir" "$(dirname "$command_path")" "$(dirname "$launcher")"
ln -s "$root/bin/inventory" "$command_path"
set -C
cat > "$launcher" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Inventário da workstation
Exec="$command_path" dashboard
Icon=utilities-system-monitor
Terminal=false
Categories=System;Monitor;
DESKTOP
for task in update metrics; do
  cat > "$unit_dir/inventory-$task.service" <<UNIT
[Unit]
Description=Inventário local ($task)
[Service]
Type=oneshot
UMask=0077
ExecStart="$command_path" $task
UNIT
  interval="Tue..Sun *-*-* 09:00:00"
  [[ "$task" != update ]] || interval="Mon *-*-* 09:00:00"
  cat > "$unit_dir/inventory-$task.timer" <<UNIT
[Unit]
Description=Atualização local ($task)
[Timer]
Persistent=true
OnCalendar=$interval
AccuracySec=5s
[Install]
WantedBy=timers.target
UNIT
done
systemctl --user daemon-reload
"$command_path" update
systemctl --user enable --now inventory-{update,metrics}.timer
