#!/usr/bin/env bash
set -euo pipefail
umask 077
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
usage() {
  echo 'Uso: bash setup.sh [--apply] ETAPA [argumentos]'
  echo 'Sem --apply, apenas simula. Etapas disponíveis:'
  for path in "$root"/scripts/[0-9][0-9]-*.sh; do
    name=${path##*/}
    echo "  ${name%.sh}"
  done
}
apply=0
if [[ ${1:-} == --apply ]]; then
  apply=1
  shift
fi
case ${1:-} in
  ''|-h|--help) usage; exit 0 ;;
esac
stage=$1
shift
[[ $stage =~ ^[0-9]{2}-[a-z-]+$ && -f $root/scripts/$stage.sh ]] || { usage >&2; exit 2; }
if (( apply && EUID == 0 )); then
  echo 'Inicie como usuário comum.' >&2
  exit 1
fi
readonly root stage apply
source "$root/scripts/common.sh"
# shellcheck source=/dev/null
source "$root/scripts/$stage.sh"
