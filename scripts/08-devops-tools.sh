case ${1:-} in
  helm|k9s|stern|kubectx|kubens|yq|trivy|tflint|tofu|cosign|crane|oras|mise)
    (( $# == 1 || $# == 3 )) || die 'Informe ferramenta, arquivo e SHA-256.'
    client "$@" ;;
  '') packages ansible fzf ripgrep bat btop skopeo ;;
  *) die 'Ferramenta desconhecida.' ;;
esac
