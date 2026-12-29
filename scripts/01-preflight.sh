(( $# == 0 )) || die 'Etapa sem argumentos.'
uname -sm
dpkg --print-architecture
inventory sudo apt-get dpkg-query sha256sum git curl unzip java javac mvn mise brew
backup=${DEVOPS_BACKUP_DIR:-}
if [[ -z "$backup" ]]; then
  echo "Backup não configurado. Defina DEVOPS_BACKUP_DIR para verificá-lo."
  return 0
fi
for item in .kube/config .aws/config .aws/credentials .ssh .gitconfig .docker .m2 .npmrc; do
  if [[ -r $backup/$item ]]; then
    echo "$item disponível no backup"
  else
    echo "$item indisponível no backup"
  fi
done
