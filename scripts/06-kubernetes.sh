(( $# == 0 || $# == 2 )) || die 'Uso: 06-kubernetes [ARQUIVO SHA256]'
client kubectl "$@"
