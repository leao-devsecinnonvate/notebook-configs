#!/usr/bin/env bash
set -u
for tool in snx cshell CShell vpn-senac oc kubectl docker java git aws codex apt snap flatpak npm pip pip3 helm terraform podman ansible firefox; do
  state=ausente
  if type -P "$tool" >/dev/null; then
    state=disponível
  fi
  printf '%s\t%s\n' "$tool" "$state"
done
if [[ -d /usr/bin/cshell ]]; then
  printf 'CShell (diretório)\tpresente\n'
fi
vpn='sem túnel SNX ativo detectado'
for link in /sys/class/net/{tunsnx,snx}*; do
  if [[ -r "$link/flags" ]] && (( $(<"$link/flags") & 1 )) && pgrep -x snx >/dev/null; then
    vpn='processo SNX e interface ativa'
  fi
done
printf 'VPN SENAC\t%s\n' "$vpn"
