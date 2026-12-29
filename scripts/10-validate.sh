: "${root:?Use setup.sh}"
(( $# == 0 )) || die 'Etapa sem argumentos.'
inventory git java javac mvn aws docker oc kubectl helm k9s kubectx kubens ansible tofu trivy stern yq tflint cosign crane oras uv skopeo fzf rg bat fd btop zoxide eza http snx vpn-senac
for file in "$root"/setup.sh "$root"/scripts/*.sh "$root"/config/*.sh; do
  bash -n "$file"
done
echo 'Sintaxe válida. A presença no PATH não comprova funcionamento ou acesso.'
