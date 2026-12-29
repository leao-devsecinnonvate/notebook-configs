# Carregado pelo Bash. Os aliases de consulta usam o contexto selecionado.
alias k='kubectl'
alias kgp='kubectl get pods'
alias kgs='kubectl get svc'
alias kgn='kubectl get nodes'
alias kctx='kubectx'
alias kns='kubens'
alias ogp='oc get pods'
alias ogs='oc get svc'
alias ogn='oc get nodes'
alias oproj='oc project'

if command -v eza >/dev/null; then
  alias ll='eza -lah --group-directories-first --git'
  alias la='eza -a --group-directories-first'
  alias lt='eza --tree --level=2'
fi
alias catp='bat'
