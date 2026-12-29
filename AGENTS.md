# Repository Guidelines

## Organização do projeto

O ponto de entrada é `setup.sh`. Ele seleciona uma etapa por vez e carrega as funções de `scripts/common.sh`. Os módulos seguem o padrão `NN-nome.sh`, como `07-openshift.sh`. Guarde aliases em `config/aliases.sh` e procedimentos em `docs/`. A pasta local `reference/` contém o script antigo. Preserve a cópia original e mantenha-a fora do controle de versão.

## Desenvolvimento e validação

O projeto usa Bash e dispensa compilação. Na raiz do projeto, valide a sintaxe de cada arquivo separadamente.

```bash
for file in setup.sh scripts/*.sh config/*.sh; do
  bash -n "$file" || exit 1
done
```

Após autorização para executar diagnósticos, use `bash setup.sh 01-preflight` para conferir pré-requisitos e `bash setup.sh 10-validate` para revisar o PATH. Execute as etapas pelo ponto de entrada. Sem `--apply`, preserve a simulação sem alterações.

## Estilo e testes

Use dois espaços por nível, funções em `snake_case` e aspas duplas nas expansões de caminhos. Declare variáveis locais nas funções. Valide argumentos antes de instalar pacotes ou criar arquivos.

Há testes locais em `tests/`, sem meta de cobertura. Ao alterar um módulo, documente o resultado esperado da simulação. Cubra entradas inválidas, dependências ausentes e arquivos de destino já existentes. Em testes de instalação, use ambiente descartável autorizado.

## Commits e revisão

Use mensagens curtas no imperativo, por exemplo `Valide a soma do cliente OpenShift`. Na solicitação de revisão, descreva as etapas afetadas, os testes realizados, os efeitos administrativos e como desfazer a mudança. Vincule a tarefa relacionada quando houver.

## Segurança

Solicite autorização antes de instalar ferramentas ou alterar o sistema. Nunca versione credenciais, certificados privados ou kubeconfigs. Mantenha os diagnósticos locais e não altere recursos dos clusters.

## Inventário da workstation

Preserve a função Bash inventory de scripts/common.sh. O comando independente bin/inventory coordena os coletores de inventory/ e a renderização estática. Mantenha snapshots separados das métricas e use apenas campos permitidos. Não leia configurações de autenticação, ambiente completo, linhas de comando de processos ou identificadores privados. Não grave saídas brutas de diagnóstico. Mantenha local/ ignorado, diretórios privados e HTML escapado sem rede.

Simule com `bash setup.sh 11-inventory`. Espere seis destinos, inventário semanal e métricas diárias, sem gravações. Instale somente com autorização via `bash setup.sh --apply 11-inventory`. Para manutenção, valide também bin/inventory, inventory/platform.sh e tests/*.sh com bash -n individual. Execute `python3 -B -m unittest discover -s tests` e, em ambiente descartável autorizado, `bash tests/inventory-install.sh`. O teste usa HOME temporário, systemctl simulado e desktop-file-validate. Use VERIFY_SYSTEMD=1 para verificação nativa onde disponível.

Na recuperação, confira os timers do usuário e restaure history/ de cópia privada se necessário. Recrie métricas com `bin/inventory metrics` e derivados com `bin/inventory report`. Sem histórico, inicie com `bin/inventory update`. Consulte o README para desativação e remoção seletiva.
