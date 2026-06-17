# CLAUDE.md

Orientações para o Claude (e para a equipe) trabalhar neste repositório. Mantenha este arquivo atualizado quando a arquitetura mudar.

## O que é o projeto

**GOCCM RPA SAP** — automação (RPA) em Python que processa ordens de serviço (OVs) lendo-as de um banco PostgreSQL e operando o **SAP GUI desktop** via SAP Scripting API. Roda como um serviço contínuo com três jobs agendados por dia.

Fluxo de alto nível:

1. **Job de envio** — busca OVs pendentes no banco, faz login no SAP via `pywinauto`/`pyautogui`, preenche cada OV (empresa `BAND`, layout `/GOCCM`), marca como `ENVIADO` no banco e gera um Excel.
2. **Job de retorno** — busca OVs com status `ENVIADO`, consulta cada uma no SAP, exporta resultado em Excel e atualiza o status para `PROCESSADO` ou `ERRO`.
3. **Job CN52N** — busca OVs pendentes, roda CN52N com todas as ordens via SAP Scripting (win32com), exporta spool para a pasta de rede como `CN52N.txt`.

Estado de uma OV (coluna `status_rpa`): `NULL`/`PENDENTE` → `ENVIADO` → `PROCESSADO` ou `ERRO`.

## Plataforma — importante

Este projeto **só roda em Windows**. Ele usa:

- `pywinauto` e `pyautogui` (jobs de envio/retorno — automação de janela)
- `win32com.client` / `pywin32` (job CN52N — SAP GUI Scripting API)

Não tente executar a automação SAP em Linux/macOS ou em CI.

## Como rodar

```bash
# a partir da pasta project/
cd project
python main.py
```

O ponto de entrada é `project/main.py`. Os imports são relativos à pasta `project/`, então **o diretório de trabalho precisa ser `project/`** ou os imports quebram.

Ambiente: a `.venv` na raiz usa **Python 3.14**. Dependências em `requirements.txt`:

```text
apscheduler==3.10.4     # agendamento dos jobs
openpyxl==3.1.2         # geração de Excel
pandas==3.0.3           # DataFrame -> Excel (usado em sap_return.py)
psycopg2-binary==2.9.12 # driver PostgreSQL
pyautogui==0.9.54       # digitação/teclas no SAP (jobs envio/retorno)
pywin32==310            # win32com para SAP Scripting API (job CN52N)
pywinauto==0.6.8        # conectar à janela do SAP Logon
python-dotenv==1.0.1    # carregar .env
```

## Estrutura

```
project/
├── main.py                   # entrada: cria pastas, limpa temp, inicia scheduler
├── config/settings.py        # configuração central (env + defaults)
├── scheduler/jobs.py         # agenda os três jobs (cron)
├── database/
│   ├── connection.py         # classe Database (psycopg2, abre/fecha por chamada)
│   ├── queries.py            # SQL como constantes string
│   └── repository.py        # buscar_ordens(), buscar_ordens_enviadas()
├── automation/
│   ├── sap_launcher.py       # abre o saplogon.exe
│   ├── sap_login.py          # conecta na janela e digita usuário/senha (pywinauto)
│   ├── sap_bot.py            # job de ENVIO: preenche OVs em lotes de 50
│   ├── sap_return.py         # job de RETORNO: consulta e exporta OVs
│   ├── sap_session.py        # obtém sessão SAP via win32com (CN52N)
│   └── sap_cn52n.py          # executar_cn52n() e extrair_sp02()
├── services/
│   ├── process_service.py    # orquestra envio_processos() e retorno_processos()
│   ├── cn52n_service.py      # orquestra processar_cn52n() — fluxo de 2 passos
│   ├── status_service.py     # atualiza status_rpa no banco
│   └── excel_service.py      # gera Excel simples (id, ov, status)
└── utils/
    ├── helpers.py            # arquivo_existe, aguardar_arquivo, dividir_lotes, limpar_temp
    └── logger.py             # logging para app.log e error.log
```

## Banco de dados (PostgreSQL, schema `construcao_sp`)

Tabelas usadas:

- **`obras`**: `id`, `ovnota`, `id_tipo`, `status_rpa`, `data_processamento`, `arquivo_retorno`, `data_retorno`.
- **`tipos`**: `id`, `id_grupo`. OVs processadas são filtradas por `tipos.id_grupo = 1`.

A classe `Database` abre e fecha uma nova conexão a cada `execute()` (sem pool). Sem vazamento de conexões, mas sem reutilização.

## Fluxo CN52N — detalhes

O job CN52N usa **SAP GUI Scripting API** via `win32com` (diferente dos outros jobs que usam `pywinauto`). O SAP GUI precisa estar aberto e logado antes do job rodar.

```text
banco (pendentes)
    ↓ buscar_ordens()
CN52N (layout /SIGO, todas as ordens)
    ↓ gera spool "CN52N" no SAP
SP02 (filtra pelo título "CN52N")
    ↓ exporta
CN52N.txt  →  [CN52N_DESTINO / \\EBEAT-FP1\Construção\Arthur Falcão\Scripts]
```

### Script 1 — CN52N: incluir ordens e gerar spool

- Navega para transação `CN52N`
- Define layout `/SIGO`
- Abre popup de seleção múltipla (`CN_NETNR`) e preenche todos os números de OV
- Executa e envia para spool com título `"CN52N"` (menu Programa → Imprimir)

### Script 2 — SP02: exportar spool para arquivo

- Navega para transação `SP02`
- Filtra pelo título `"CN52N"`
- Seleciona o registro e exporta via botão de download
- Salva como `CN52N.txt` em `CN52N_DESTINO`

Destinos configurados no `.env`:

- `BASE_STORAGE` = `C:\Users\Satel SP\Desktop\Pasta Local`
- `CN52N_DESTINO` = `\\EBEAT-FP1\Construção\Arthur Falcão\Scripts`

## Horários dos jobs (.env)

| Variável | Padrão | Job |
| --- | --- | --- |
| `ENVIO_HORA` / `ENVIO_MINUTO` | 18:30 | Envio de OVs |
| `RETORNO_HORA` / `RETORNO_MINUTO` | 21:59 | Retorno de OVs |
| `CN52N_HORA` / `CN52N_MINUTO` | 22:30 | Extração CN52N |

## Convenções de código

- Comentários e nomes em **português**. Mantenha esse padrão.
- Blocos separados por cabeçalhos `# ====...`. Siga o estilo dos arquivos existentes.
- SQL fica em `database/queries.py` como constantes; `repository.py` as consome. Não espalhe SQL solto nos serviços — exceção: `buscar_ordens()` tem SQL inline pois a query é específica de um único repositório.
- Use sempre `from utils.logger import logger` para logar. Evite `print` em código novo.
- Lotes de 50 via `dividir_lotes()` em `utils/helpers.py`.

## Segurança — atenção

O arquivo `project/.env` está versionado e contém credenciais de banco e SAP. Os defaults sensíveis foram removidos do `settings.py` (falha explícita se variável não configurada), mas o `.env` ainda está no repositório.

- **Não** adicione novos segredos ao código nem ao `.env` versionado.
- Se rotacionar credenciais, elas ficam **apenas no `.env`** agora (não há mais defaults no código).

## Ao fazer mudanças

- Rode a partir de `project/` para validar imports.
- Logs vão para `app.log` (INFO) e `error.log` (ERROR) em `BASE_STORAGE/logs/`.
- Automação de tela é frágil por natureza (foco de janela, `time.sleep`). Ao mexer em `automation/`, teste em Windows com SAP aberto.
- O job CN52N requer `pywin32` instalado: `pip install pywin32==310`.