: "${apply:?Use setup.sh}"
(( $# == 0 )) || die 'Etapa sem argumentos.'
if (( apply )); then
  type -P mise >/dev/null || die 'Instale e revise o mise primeiro.'
  mise install java@temurin-21 maven@latest
else
  echo 'Plano: instalar Temurin 21 e Maven via mise, sem alterar versões globais.'
fi
