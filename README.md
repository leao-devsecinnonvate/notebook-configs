# notebook-configs

## Recuperação da workstation DevOps

Projeto Bash para Ubuntu amd64. A Fase 1 prepara arquivos locais. Não há instalação automática ao abrir a pasta. Nenhum módulo restaura credenciais ou se conecta a clusters.

## Simulação

Na raiz do projeto, após autorização para executar os diagnósticos, use comandos individuais.

```bash
bash setup.sh --help
bash setup.sh 01-preflight
bash setup.sh 02-base
bash setup.sh 06-kubernetes
bash setup.sh 08-devops-tools helm
bash setup.sh 10-validate
```

Sem `--apply`, cada etapa apresenta o plano ou verifica o estado local. A simulação não resolve dependências APT. Execute os módulos somente pelo `setup.sh`.

## Aplicação futura

A opção `--apply` vem antes da etapa e exige autorização prévia para a mudança específica. Inicie como usuário comum. Apenas as etapas de pacotes usam sudo. Não há comando para aplicar tudo.

Consulte [o roteiro de recuperação](docs/recovery.md) e [o guia de contribuição](AGENTS.md). A cópia em `reference/` serve apenas para consulta local.

## Inventário local da Dell G15 5511

Na raiz, com Bash e Python 3.10 ou superior no Ubuntu, execute como usuário comum. O primeiro comando cria dados privados em `local/inventory/`. O último abre o HTML via `file://` no Firefox. Não há servidor, scripts web ou recursos externos. Recarregue a página com F5 após uma coleta.

```bash
bin/inventory update
bin/inventory status
bin/inventory diff
bin/inventory report
bin/inventory dashboard
```

### Instalação opcional

`bash setup.sh 11-inventory` lista seis destinos sem gravar nada. Recusa arquivos ou links já existentes. Após autorização, com Firefox e systemd de usuário disponíveis, execute `bash setup.sh --apply 11-inventory`. A etapa instala um link em `~/.local/bin/inventory`, o lançador em `~/.local/share/applications/inventory.desktop` e quatro unidades em `~/.config/systemd/user/`. Inclua `~/.local/bin` no PATH para usar `inventory` sem prefixo. Não usa sudo. Após a coleta inicial, o agendamento usa as 9h locais. Na segunda-feira, update coleta o inventário semanal e as métricas do dia. De terça a domingo, metrics coleta apenas as métricas. Cada timer persistente recupera uma execução perdida ao iniciar a sessão, por isso ambos podem disparar após vários dias desligado.

### Arquitetura e limites

O lançador Bash chama `inventory/main.py`. O coletor `collect.py` consulta procfs, sysfs, metadados locais e utilitários com limite de tempo. `platform.sh` verifica executáveis no PATH e sinais de VPN. O PATH do systemd pode diferir do terminal. Presença de clientes não comprova autenticação, funcionamento do daemon ou acesso a clusters. Processo e interface SNX ativos não identificam o servidor SENAC.

Cada `update` grava um snapshot UTC em `history/`, atualiza `inventory.json` e compara os dois últimos em `diff.json`. O símbolo ∅ indica ausência. `metrics` substitui `metrics.json` sem criar snapshots. Ambas as rotinas regeneram `report.md` e `dashboard.html` sob bloqueio, com substituição atômica por arquivo. `report` reconstrói os derivados e imprime o caminho. `status` mostra datas e leituras. Os nomes de dispositivos e interfaces podem mudar após reiniciar.

APT cobre pacotes instalados via dpkg. Snap usa revisões montadas em /snap. Flatpak depende do cliente. Python inclui metadados visíveis ao interpretador, inclusive pacotes da distribuição. npm lista nomes globais em prefixos usuais e NVM. Ambientes isolados e prefixos personalizados podem ficar de fora. Sensores dependem do kernel e a telemetria NVIDIA exige nvidia-smi funcional. O disco mostra uso da raiz e montagens separadas de /home e /boot. Ausência de leitura não significa valor zero. UFW indica configuração, não regras em execução.

### Manutenção e recuperação

Consulte `systemctl --user list-timers 'inventory-*'` e `journalctl --user -u inventory-update.service -u inventory-metrics.service`. O histórico cresce sem expiração. Arquive snapshots antigos em armazenamento privado fora do Git, mantendo pelo menos os dois mais recentes. Não publique relatórios, pois nomes de software e dispositivos podem ser internos.

Se os derivados forem perdidos, execute `bin/inventory report`. Se faltar a amostra, execute `bin/inventory metrics`. Mova snapshots corrompidos para fora de history e rode `bin/inventory update`. Para desfazer uma instalação autorizada, confira a origem dos seis arquivos, desative os timers e remova apenas os destinos criados pela etapa. O procedimento preserva o histórico.

```bash
systemctl --user disable --now inventory-{update,metrics}.timer
systemctl --user stop inventory-{update,metrics}.service
rm -- ~/.config/systemd/user/inventory-{update,metrics}.{service,timer}
rm -- ~/.local/bin/inventory ~/.local/share/applications/inventory.desktop
systemctl --user daemon-reload
```

## Integração com notebook-configs

Use um clone permanente para instalar o atalho e os timers. O comando instalado aponta para esse clone. Para verificar um backup no preflight, defina DEVOPS_BACKUP_DIR com o diretório privado de configurações. Sem essa variável a etapa ignora o backup. Os auxiliares de DNS e VPN e seus procedimentos específicos ficam na estação original. O inventário verifica a presença dos comandos no PATH sem depender desses arquivos.
