: "${apply:?Use setup.sh}"
die() {
  printf '%s\n' "$1" >&2
  exit 1
}

inventory() {
  local tool
  for tool in "$@"; do
    if type -P "$tool" >/dev/null; then
      echo "$tool disponível no PATH"
    else
      echo "$tool ausente do PATH"
    fi
  done
}

packages() {
  local pkg
  local -a missing=()
  for pkg in "$@"; do
    if [[ $(dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null || :) != 'install ok installed' ]]; then
      missing+=("$pkg")
    fi
  done
  if (( ! ${#missing[@]} )); then
    echo 'Pacotes já instalados.'
    return
  fi
  printf 'Pacotes pendentes: %s\n' "${missing[*]}"
  if (( apply )); then
    sudo apt-get --no-remove install "${missing[@]}"
  fi
}

# Recebe um executável avulso já extraído e uma soma obtida de fonte confiável.
client() (
  local name=$1 src=${2:-} digest=${3:-} dir=$HOME/.local/bin tmp sum
  echo "Destino planejado: $dir/$name"
  if [[ -z $src && -z $digest && $apply == 0 ]]; then
    return 0
  fi
  [[ -f $src && ! -L $src && $digest =~ ^[[:xdigit:]]{64}$ ]] ||
    die 'Informe o arquivo regular e seu SHA-256 oficial.'
  [[ ! -e $dir/$name && ! -L $dir/$name ]] || die 'Destino ocupado. Revise manualmente.'
  if type -P "$name" >/dev/null; then
    die 'Já existe uma versão no PATH. Revise antes de instalar.'
  fi
  sum=$(sha256sum < "$src")
  [[ ${sum%% *} == "${digest,,}" ]] || die 'SHA-256 divergente.'
  (( apply )) || return 0
  mkdir -p -- "$dir"
  tmp=$(mktemp "$dir/.stage.XXXXXXXX")
  trap 'rm -f -- "$tmp"' EXIT
  cat -- "$src" > "$tmp"
  sum=$(sha256sum < "$tmp")
  [[ ${sum%% *} == "${digest,,}" ]] || die 'Cópia divergente.'
  chmod 700 "$tmp"
  ln -T -- "$tmp" "$dir/$name"
)
