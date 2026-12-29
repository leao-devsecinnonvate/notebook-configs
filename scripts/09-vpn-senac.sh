: "${apply:?Use setup.sh}"
(( $# == 0 )) || die 'Etapa sem argumentos.'
inventory snx cshell CShell vpn-senac java
echo 'Confirme o instalador e os requisitos com o SENAC. Consulte a documentação privada da VPN.'
(( ! apply )) || die 'Instalação da VPN bloqueada até validar a origem e a compatibilidade.'
