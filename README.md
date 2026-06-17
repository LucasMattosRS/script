# GOCCM RPA SAP

Automação (RPA) em Python para processamento de ordens de serviço (OVs) via **SAP GUI desktop**. O sistema lê OVs de um banco PostgreSQL, opera o SAP automaticamente e atualiza os status no banco.

> **Plataforma:** Windows apenas. Depende de `pywinauto`, `pyautogui` e `win32com` para automação de tela e SAP Scripting API.

## Visão geral

O sistema roda como serviço contínuo com **três jobs agendados**:

| Job | Horário padrão | O que faz |
|-----|---------------|-----------|
| **Envio** | 18:30 | Busca OVs pendentes, preenche no SAP (empresa `BAND`, layout `/GOCCM`), marca como `ENVIADO` e gera Excel |
| **Retorno** | 21:59 | Consulta OVs enviadas no SAP, exporta resultado em Excel, atualiza status para `PROCESSADO` ou `ERRO` |
| **CN52N** | 22:30 | Roda transação CN52N com todas as ordens via SAP Scripting API e exporta spool como `CN52N.txt` |

### Ciclo de vida de uma OV

```
PENDENTE → ENVIADO → PROCESSADO / ERRO
```

## Pré-requisitos

- **Windows** com SAP GUI instalado e SAP Scripting habilitado
- **Python 3.14+**
- **PostgreSQL** acessível com o schema `construcao_sp`
- SAP GUI aberto e logado (necessário para o job CN52N)

## Instalação

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd script

# Crie e ative o ambiente virtual
python -m venv .venv
.venv\Scripts\activate

# Instale as dependências
pip install -r requirements.txt
```

## Configuração

Crie/edite o arquivo `project/.env` com as variáveis necessárias:

```env
# Banco de dados
DB_HOST=...
DB_PORT=5432
DB_NAME=...
DB_USER=...
DB_PASSWORD=...

# SAP
SAP_USER=...
SAP_PASSWORD=...

# Caminhos
BASE_STORAGE=C:\caminho\para\pasta\local
CN52N_DESTINO=\\servidor\caminho\destino

# Horários dos jobs (opcional — usa os padrões se não configurado)
ENVIO_HORA=18
ENVIO_MINUTO=30
RETORNO_HORA=21
RETORNO_MINUTO=59
CN52N_HORA=22
CN52N_MINUTO=30
```

## Como rodar

```bash
cd project
python main.py
```

> O diretório de trabalho **precisa ser `project/`** para que os imports funcionem corretamente.

O scheduler ficará rodando continuamente, executando os jobs nos horários configurados.

## Estrutura do projeto

```
project/
├── main.py                    # Ponto de entrada
├── config/settings.py         # Configuração central (.env + defaults)
├── scheduler/jobs.py          # Agendamento dos três jobs (cron)
├── database/
│   ├── connection.py          # Classe Database (psycopg2)
│   ├── queries.py             # SQL como constantes
│   └── repository.py          # Funções de consulta ao banco
├── automation/
│   ├── sap_launcher.py        # Abre o SAP Logon
│   ├── sap_login.py           # Login automático (pywinauto)
│   ├── sap_bot.py             # Automação de envio de OVs
│   ├── sap_return.py          # Automação de retorno de OVs
│   ├── sap_session.py         # Sessão SAP via win32com
│   └── sap_cn52n.py           # Transações CN52N e SP02
├── services/
│   ├── process_service.py     # Orquestração de envio e retorno
│   ├── cn52n_service.py       # Orquestração do fluxo CN52N
│   ├── status_service.py      # Atualização de status no banco
│   └── excel_service.py       # Geração de planilhas Excel
└── utils/
    ├── helpers.py             # Utilitários gerais
    └── logger.py              # Configuração de logging
```

## Logs

Os logs são gerados em `BASE_STORAGE/logs/`:

- `app.log` — informações gerais (nível INFO)
- `error.log` — apenas erros (nível ERROR)

## Banco de dados

Schema: `construcao_sp`

- **`obras`** — ordens de serviço com status RPA, datas de processamento e arquivos de retorno
- **`tipos`** — tipos de obra; OVs processadas são filtradas por `id_grupo = 1`
