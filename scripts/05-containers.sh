(( $# == 0 )) || die 'Etapa sem argumentos.'
# Exige repositório Docker previamente aprovado e configurado.
packages docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
