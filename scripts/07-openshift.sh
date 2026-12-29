(( $# == 0 || $# == 2 )) || die 'Uso: 07-openshift [ARQUIVO SHA256]'
client oc "$@"
