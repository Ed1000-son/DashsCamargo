# Camargo Dash

Central web de dashboards e dados comerciais da Camargo Distribuidora.

Repositório:
https://github.com/Ed1000-son/DashsCamargo

## 1. Estado atual

Projeto em desenvolvimento.

A versão inicial prepara a infraestrutura de homologação:

- API FastAPI com `/healthz`;
- PostgreSQL dedicado;
- schema inicial gerenciado pelo Alembic;
- execução em Docker;
- implantação pelo Portainer;
- backup local agendado.

Ainda não implementados:

- login e sessões;
- criação automática do administrador;
- autorização por papel;
- upload e processamento de CSV/XLSX;
- revisão de duplicidades e conflitos;
- telas de configuração;
- dashboard gerencial.

**Não usar dados reais nem disponibilizar como sistema operacional
antes da implementação de autenticação e controles de acesso.**

## 2. Objetivo

Substituir progressivamente o processo baseado em arquivos XLSX,
LibreOffice e Power BI por uma aplicação web interna.

Fluxo planejado:

```text
CSV/XLSX exportado pelo ERP
            ↓
Upload e validação
            ↓
Staging e revisão de conflitos
            ↓
PostgreSQL — base oficial
            ↓
Dashboard gerencial
```

Arquivos continuam sendo a entrada, não o banco de dados oficial.

## 3. Arquitetura

```text
Usuário
   ↓
DNS e Nginx existentes
   ↓
IP do host Docker : porta publicada
   ↓
FastAPI
   ↓
PostgreSQL
   ↑
Serviço de backup
```

A stack utiliza Docker Compose em ambiente Docker Standalone.

O Nginx e a terminação HTTPS já pertencem à infraestrutura existente.

O PostgreSQL não publica a porta 5432 no host.

O n8n poderá ser integrado posteriormente. Ele não é necessário
para executar a primeira versão.

## 4. Estrutura do projeto

```text
.
├── app/
│   ├── __init__.py
│   └── main.py
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 171755bfab65_schema_inicial.py
├── .dockerignore
├── .env.example
├── .gitignore
├── alembic.ini
├── compose.yaml
├── Dockerfile
├── README.md
└── requirements.txt
```

## 5. Requisitos de infraestrutura

- Host Linux com Docker Engine.
- Docker Compose v2 para validação por linha de comando.
- Portainer com ambiente Docker Standalone.
- Git no host de build.
- Acesso de rede aos registries durante pull e build.
- Porta TCP livre para a aplicação.
- Diretório local de backup em filesystem POSIX, como ext4 ou XFS.
- Nginx existente com acesso ao IP e à porta publicados.
- Credenciais e volumes exclusivos para homologação.

Não executar os comandos Docker dentro do container do Portainer.

A imagem local deve existir no mesmo Docker Engine que receberá a stack.

## 6. Configuração

As variáveis estão documentadas em `.env.example`.

No Portainer, elas devem ser preenchidas em:

```text
Stacks → Add stack → Environment variables
```

Principais variáveis:

| Variável | Uso |
|---|---|
| APP_IMAGE | Tag da imagem local do app |
| POSTGRES_IMAGE | Imagem do PostgreSQL 18 |
| BACKUP_IMAGE | Imagem de backup compatível com PostgreSQL 18 |
| POSTGRES_DB | Nome do banco |
| POSTGRES_USER | Administrador inicial do banco na homologação |
| POSTGRES_PASSWORD | Senha desse usuário |
| APP_SECRET_KEY | Chave reservada para segurança da aplicação |
| APP_BIND_IP | IP local do host Docker para publicar a porta |
| APP_PORT | Porta publicada, padrão 8088 |
| NGINX_IP | Proxy confiável para cabeçalhos encaminhados |
| BACKUP_DIR | Caminho absoluto dos backups no host |
| MAX_UPLOAD_MB | Limite planejado de upload; ainda não implementado |
| TZ | Fuso horário |

As variáveis ADMIN_EMAIL e ADMIN_INITIAL_PASSWORD estão reservadas.
Atualmente não criam um administrador.

SECRET_KEY também só terá efeito quando o código de autenticação
e sessão for implementado.

### Geração de valores

Gere valores diferentes:

```bash
openssl rand -hex 24
openssl rand -hex 32
```

Use o primeiro como senha do PostgreSQL e o segundo como
APP_SECRET_KEY.

Nesta configuração, utilize senha hexadecimal no PostgreSQL.
A URL de conexão é composta por interpolação e não faz URL-encoding
automático de caracteres especiais.

Nunca versionar `.env`, credenciais, dumps ou arquivos de vendas.

As variáveis do Portainer podem ser vistas por administradores
do ambiente. Não equivalem a um cofre de segredos.

## 7. Preparação do host

Clone o projeto:

```bash
git clone https://github.com/Ed1000-son/DashsCamargo.git
cd DashsCamargo
```

Registre a versão do código:

```bash
git rev-parse HEAD
```

Valide as imagens:

```bash
docker pull postgres:18
docker pull prodrigestivill/postgres-backup-local:18-alpine
```

Se alguma tag não existir ou não suportar a arquitetura do host,
interrompa e escolha uma tag compatível antes de implantar.

Para releases homologadas, registre também os digests das imagens.

### Diretório de backups

O exemplo usa:

```text
/srv/camargo-dash-hml/backups
```

Descubra UID e GID da imagem de backup escolhida:

```bash
docker run --rm \
  --entrypoint sh \
  prodrigestivill/postgres-backup-local:18-alpine \
  -c 'id postgres'
```

Crie o diretório:

```bash
sudo mkdir -p /srv/camargo-dash-hml/backups
```

Ajuste o proprietário usando o UID/GID retornado:

```bash
sudo chown UID:GID /srv/camargo-dash-hml/backups
sudo chmod 700 /srv/camargo-dash-hml/backups
```

Substitua UID e GID pelos números reais.
Não execute o comando literalmente com as palavras UID e GID.

Se o host usar SELinux, avaliar também a rotulagem do bind mount.

## 8. Build da imagem

Na raiz do repositório, no host Docker:

```bash
docker build -t camargo-dash:0.1.0 .
```

Confira:

```bash
docker image inspect camargo-dash:0.1.0
```

Teste importações e usuário:

```bash
docker run --rm \
  --entrypoint sh \
  camargo-dash:0.1.0 \
  -c 'whoami && python -c "import fastapi, sqlalchemy, psycopg, alembic; print(\"Dependencias OK\")"'
```

Esse teste não executa migrations nem testa conexão com o banco.

## 9. Validação do Compose

Opcionalmente, no host, crie um `.env` privado:

```bash
cp .env.example .env
chmod 600 .env
```

Preencha os valores reais e valide:

```bash
docker compose --env-file .env -f compose.yaml config --quiet
```

Esse comando valida a configuração, mas não sobe containers.

Evite compartilhar a saída de `docker compose config` sem
`--quiet`, pois ela pode mostrar valores de credenciais.

O `.env` do host não é lido automaticamente quando o YAML é
colado no web editor do Portainer. Cadastre as variáveis lá.

## 10. Implantação pelo Portainer

1. Selecione o Environment correto.
2. Confirme que é Docker Standalone.
3. Acesse Stacks → Add stack.
4. Use o nome `camargo-dash-hml`.
5. Cole o conteúdo de `compose.yaml` no web editor.
6. Preencha as variáveis da stack.
7. Confirme que APP_IMAGE corresponde à imagem construída.
8. Faça o deploy.
9. Consulte os logs de `db`, `app` e `backup`.

Não force o download da imagem local do app.
Ela usa `pull_policy: never`.

Não gerencie essa mesma stack simultaneamente pelo Portainer
e por comandos `docker compose up/down` com outro nome de projeto.

### Sequência de inicialização

```text
PostgreSQL aceita conexões
            ↓
app executa alembic upgrade head
            ↓
schema é criado ou atualizado
            ↓
Uvicorn inicia a API
```

Se a migration falhar, o servidor não inicia.
Consulte os logs do serviço app.

O healthcheck do PostgreSQL verifica disponibilidade.
Não comprova, sozinho, que as credenciais e migrations estão corretas.

## 11. Validação da primeira subida

No Portainer:

- verificar serviços em execução;
- verificar logs de migration;
- confirmar `/healthz`;
- confirmar ausência de reinícios contínuos.

No host:

```bash
curl --fail http://IP_DO_HOST_DOCKER:8088/healthz
```

Ajuste o IP e a porta conforme a configuração.

Resultado esperado:

```json
{"status":"ok"}
```

Depois teste a mesma rota pelo domínio do Nginx.

O `/healthz` atual comprova apenas que a API responde.
Ainda não verifica a conexão com o PostgreSQL.

### Verificar versão do banco

No console do container app:

```bash
alembic current
```

Esperado: revisão `171755bfab65`, enquanto ela for a única migration.

No console do banco, execute:

```bash
psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
```

Dentro do psql:

```sql
\dt
\dv
SELECT version_num FROM alembic_version;
```

Para sair:

```text
\q
```

## 12. Proxy e acesso

A aplicação confia nos cabeçalhos de proxy apenas das origens
definidas por FORWARDED_ALLOW_IPS, recebida de NGINX_IP.

O IP do proxy confiável não é uma regra de firewall.

Restringir a porta publicada ao tráfego autorizado e validar
os cabeçalhos encaminhados pelo Nginx.

A configuração de HTTPS é responsabilidade da infraestrutura
existente e não é criada por esta stack.

## 13. Persistência e backups

Volumes:

- `pgdata`: arquivos do PostgreSQL;
- `uploads`: arquivos originais recebidos futuramente.

O nome real dos volumes será prefixado pelo projeto/stack.

Mantenha o nome da stack estável.
Renomeá-la pode fazer o deploy criar outros volumes vazios.

O volume do PostgreSQL 18 monta em:

```text
/var/lib/postgresql
```

Não trocar a major version da imagem sem plano de migração.

### Backup agendado

O serviço backup executa dumps diários com retenção configurada.

O diretório precisa suportar hardlinks e symlinks.
Não usar SMB/CIFS diretamente com essa imagem.

BACKUP_ON_START está desativado para não executar um dump
antes da primeira migration.

Depois da subida, execute manualmente no console do container backup:

```bash
/backup.sh
```

Confirme os logs e a criação dos arquivos no diretório do host.

O backup do PostgreSQL não inclui o volume de uploads.

Um dump de banco também não substitui a documentação ou backup
dos papéis globais e privilégios do cluster.

**Backup no mesmo host não protege contra perda do host/disco.**

Antes do uso operacional:

- testar restauração em banco separado;
- definir cópia externa;
- definir retenção dos arquivos de upload;
- registrar recuperação de credenciais e permissões.

Nunca testar restauração sobre a base oficial.

## 14. Atualização

No host, com o diretório de trabalho limpo:

```bash
git pull --ff-only
docker build -t camargo-dash:0.1.1 .
```

No Portainer:

1. Atualize APP_IMAGE para `camargo-dash:0.1.1`.
2. Atualize a stack.
3. Confira migrations, logs e saúde.
4. Registre commit, imagem e revisão do banco.

Antes de migrations com dados reais, faça backup e avalie
compatibilidade com a versão anterior da aplicação.

Voltar a tag da imagem não desfaz alterações no banco.

Não usar `alembic downgrade` como rollback automático.
A migration inicial remove tabelas e dados ao ser desfeita.

## 15. Regras comerciais planejadas

### Vendas válidas

- Atendido
- Verificado
- FULL MAGALU
- Entregue
- Enviado

### Cancelamento e devolução

- Cancelado
- DEVOLVIDO
- não entregue (full)

### Fiscal

Uma venda possui efeito fiscal quando:

- há número de nota; ou
- uma regra fiscal por loja, plataforma ou situação é aplicável
  na data da venda.

Regras iniciais:

- loja FULL;
- situação FULL MAGALU.

A regra para a loja amazonFBAonsite depende de definição da
data inicial de vigência.

### Indicadores

- Faturado: soma das vendas válidas.
- Pedidos: quantidade de pedidos válidos.
- Ticket: faturado dividido pela quantidade de pedidos válidos.
- Fiscal: vendas válidas com efeito fiscal.
- Valor da nota: valor total multiplicado pela alíquota aplicável.
- DAS gerencial: soma do valor da nota de todas as situações,
  conforme regra acordada.
- Custos: comissão + preço de custo + valor da nota,
  somente para vendas válidas.

Frete não compõe custos, por decisão de negócio.

A DAS exibida é uma estimativa gerencial, não apuração
tributária oficial.

## 16. Segurança antes da versão operacional

- [ ] Login individual implementado.
- [ ] Permissões verificadas no backend.
- [ ] Senhas com hash Argon2.
- [ ] Sessões, expiração e proteção CSRF.
- [ ] Credenciais de migration e aplicação separadas.
- [ ] Aplicação sem superusuário PostgreSQL.
- [ ] Porta do app restrita ao proxy/origens autorizadas.
- [ ] Backup e restauração testados.
- [ ] Nenhum dado pessoal ou financeiro no GitHub.
- [ ] Dependências e imagens homologadas e versionadas.

## 17. Desenvolvimento local

Docker não é necessário para editar arquivos no PyCharm.

Instale as dependências em um ambiente virtual:

```bash
python -m pip install -r requirements.txt
```

Valide sintaxe:

```bash
python -m compileall app migrations
```

Consulte o histórico das migrations:

```bash
python -m alembic history
```

Teste apenas a API:

```bash
python -m uvicorn app.main:app --reload
```

Acesse:

```text
http://127.0.0.1:8000/healthz
```

Aplicar migrations exige PostgreSQL acessível e DATABASE_URL configurada.

Verificação de sintaxe Python não valida o SQL das migrations.

## 18. Próximas entregas

1. Validar primeira subida técnica.
2. Implementar autenticação e primeiro administrador.
3. Implementar importador e staging.
4. Implementar revisão de conflitos.
5. Implementar regras editáveis.
6. Implementar dashboard.
7. Homologar os números com a gerência.