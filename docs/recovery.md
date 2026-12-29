# Roteiro de recuperação

## Antes de instalar

1. Execute `01-preflight` para conferir arquitetura, utilitários e disponibilidade do backup. Defina DEVOPS_BACKUP_DIR para verificar um backup local.
2. Compare configurações locais e antigas sem imprimir valores sensíveis. Preserve os arquivos existentes em armazenamento privado antes de qualquer restauração.
3. Autorize uma etapa por vez. Registre versões e origem dos pacotes fora das pastas de credenciais.

## Etapas independentes

| Etapa | Preparação e efeito de uma aplicação autorizada |
|---|---|
| 02-base | Instala utilitários ausentes via APT. Confira as fontes e a transação proposta. |
| 03-java | Exige mise disponível. Instala Temurin 21 e Maven mais recente. A seleção global fica pendente. |
| 04-aws | Usa o pacote awscli da distribuição. Confirme a versão candidata e o suporte a EKS antes de aprovar. |
| 05-containers | Exige repositório Docker configurado separadamente. A instalação pode iniciar serviços. Não altera grupos diretamente. |
| 06-kubernetes e 07-openshift | Recebem um binário Linux amd64 extraído e seu SHA-256. Confirme a compatibilidade com os ambientes. |
| 08-devops-tools | Sem argumentos, instala utilitários APT. Com nome, arquivo e SHA-256, prepara uma ferramenta por vez, inclusive mise antes da etapa 03. |
| 09-vpn-senac | Somente inventário. Procedimentos de VPN são privados.
| 10-validate | Confere sintaxe e presença no PATH. Não executa clientes. |

## Binários avulsos

Exemplo de simulação com variáveis definidas pelo operador.

```bash
bash setup.sh 07-openshift "$ARQUIVO_OC" "$SHA256_OC"
```

Use a soma do executável validada por fonte confiável. Se o fornecedor publicar apenas a soma do pacote, valide o pacote antes de extrair e calcular a soma local do binário. O destino é `~/.local/bin`. Verifique se ele integra o PATH. O módulo recusa colisões.

## Configurações pendentes

Revise as chamadas externas, a confiança TLS e o contexto corrente antes de qualquer uso. Não importe o cache. Mantenha kubeconfig e credenciais fora do projeto, com diretórios privados e arquivos acessíveis apenas ao proprietário.

Revise os provedores Git herdados do Windows. O Bash desta workstation carrega os aliases em `config/aliases.sh`. Alguns consultam clusters ou trocam o contexto quando usados. Os testes conectados continuam fora do escopo.
