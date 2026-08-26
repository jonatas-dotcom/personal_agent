# Personal Agent v0.1

Assistente operacional local com:

- OpenAI Agents SDK como orquestrador
- pesquisa web nativa (`WebSearchTool`)
- navegador local via Playwright com perfil separado
- leitura e alteração controlada de arquivos
- leitura e alteração de planilhas `.xlsx`
- memória persistente via SQLite
- aprovação humana para ações que alteram dados ou interagem com páginas
- log local de atividade

## 1. Requisitos

- Python 3.11+
- uma chave da OpenAI API
- macOS, Linux ou Windows

## 2. Instalação

```bash
cd personal-agent-v0.1
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\\Scripts\\activate  # Windows

pip install -r requirements.txt
playwright install chromium
cp .env.example .env
```

Edite `.env` e coloque sua `OPENAI_API_KEY`.

## 3. Rodar

```bash
python main.py
```

Exemplos de comandos:

```text
Liste os arquivos do meu workspace.

Leia despesas.xlsx e me diga o total por categoria.

Pesquise as principais notícias de hoje sobre Nvidia e crie radar.xlsx com título, data, fonte, URL e resumo.

Abra https://example.com e me diga o que existe nessa página.
```

Quando o agente tentar alterar uma planilha, mover/escrever um arquivo, clicar ou preencher algo no navegador, o terminal mostrará uma aprovação antes de executar.

## 4. Dar acesso a outras pastas

Por segurança, a configuração inicial só permite `./workspace`.

No `.env`, você pode liberar pastas específicas. macOS/Linux:

```env
AGENT_READ_ROOTS=./workspace:/Users/seuusuario/Downloads:/Users/seuusuario/Documents
AGENT_WRITE_ROOTS=./workspace:/Users/seuusuario/Documents/AgentFiles
```

Evite liberar seu diretório Home inteiro. Comece com pastas específicas.

No Windows, separe os caminhos com `;`.

## 5. Browser

O navegador do agente usa `./browser_profile`, separado do seu Chrome pessoal.

Se um site exigir login:

1. peça ao agente para abrir o site;
2. faça o login manualmente na janela aberta;
3. a sessão/cookies ficam no perfil do agente para usos futuros.

Não configure `AGENT_BROWSER_PROFILE` apontando para o perfil do seu Chrome pessoal.

## 6. Permissões atuais

### Sem aprovação

- pesquisar web
- abrir e ler URLs
- listar arquivos
- ler arquivos de texto
- ler Excel
- listar abas
- ler links de uma página

### Exigem aprovação

- criar/alterar arquivo de texto
- mover arquivo
- criar workbook
- adicionar linhas em Excel
- alterar célula
- clicar em páginas
- preencher inputs

Não existe ferramenta de shell, exclusão de arquivos, envio de email ou pagamentos nesta versão.

## 7. Smoke test local

Depois de instalar as dependências:

```bash
python tests/test_permissions_and_spreadsheets.py
```

O teste cria `workspace/smoke_test.xlsx`, altera algumas células e valida o resultado.

## 8. Estrutura

```text
personal-agent-v0.1/
├── main.py
├── agent_core.py
├── config.py
├── permissions.py
├── activity_log.py
├── tools/
│   ├── browser.py
│   ├── files.py
│   └── spreadsheets.py
├── workspace/
├── browser_profile/
├── data/
├── logs/
└── tests/
```

## Próxima evolução recomendada

1. instalar uma UI local (web/desktop) em cima do core atual;
2. criar memória operacional estruturada: pessoas, projetos, empresas e decisões;
3. adicionar Gmail/Calendar/GitHub/Monday/Jira como tools;
4. adicionar scheduler para rotinas recorrentes;
5. converter grupos maduros de tools em servidores MCP;
6. criar agentes especialistas apenas quando o roteamento justificar a complexidade.
