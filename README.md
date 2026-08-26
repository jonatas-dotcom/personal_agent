# Personal Agent v0.1

Assistente operacional local com:

- OpenAI Agents SDK como orquestrador
- pesquisa web nativa (`WebSearchTool`)
- navegador local via Playwright com perfil separado
- leitura e alteração controlada de arquivos
- leitura e alteração de planilhas `.xlsx`
- Gmail (ler e enviar) e Google Calendar (ler, criar e excluir eventos)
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

## 6. Gmail e Google Calendar

As tools de Gmail/Calendar usam OAuth do seu próprio Google, sem senha em texto.

1. No [Google Cloud Console](https://console.cloud.google.com), crie (ou reutilize) um projeto e ative a **Gmail API** e a **Google Calendar API** em "APIs e Serviços > Biblioteca".
2. Em "APIs e Serviços > Tela de consentimento OAuth", escolha tipo **Externo**, adicione os escopos `gmail.readonly`, `gmail.send`, `calendar.readonly`, `calendar.events`, e adicione seu próprio email em "Usuários de teste" (o app não precisa ser verificado publicamente para uso pessoal).
3. Em "APIs e Serviços > Credenciais > Criar credenciais > ID do cliente OAuth", escolha **App para computador** e baixe o JSON gerado.
4. Salve esse arquivo como `google_credentials.json` na raiz do projeto (ou aponte `GOOGLE_CREDENTIALS_PATH` no `.env` para outro caminho).

Na primeira chamada de uma tool de Gmail ou Calendar, uma janela do navegador abre para você autorizar o acesso; o token fica salvo em `data/google_token.json` (fora do git) para as próximas execuções.

## 7. Permissões atuais

### Sem aprovação

- pesquisar web
- abrir e ler URLs
- listar arquivos
- ler arquivos de texto
- ler Excel
- listar abas
- ler links de uma página
- listar e ler emails do Gmail
- listar eventos do Google Calendar

### Exigem aprovação

- criar/alterar arquivo de texto
- mover arquivo
- criar workbook
- adicionar linhas em Excel
- alterar célula
- clicar em páginas
- preencher inputs
- enviar email pelo Gmail
- criar ou excluir evento no Google Calendar

Não existe ferramenta de shell, exclusão de arquivos ou pagamentos nesta versão.

## 8. Smoke test local

Depois de instalar as dependências:

```bash
python tests/test_permissions_and_spreadsheets.py
```

O teste cria `workspace/smoke_test.xlsx`, altera algumas células e valida o resultado.

## 9. Estrutura

```text
personal-agent-v0.1/
├── main.py
├── agent_core.py
├── config.py
├── permissions.py
├── activity_log.py
├── tools/
│   ├── browser.py
│   ├── calendar.py
│   ├── files.py
│   ├── gmail.py
│   ├── google_auth.py
│   └── spreadsheets.py
├── workspace/
├── browser_profile/
├── data/
├── logs/
└── tests/
```

## Próxima evolução recomendada

1. criar memória operacional estruturada: pessoas, projetos, empresas e decisões;
2. adicionar GitHub/Monday/Jira como tools;
3. adicionar scheduler para rotinas recorrentes;
4. converter grupos maduros de tools em servidores MCP;
5. criar agentes especialistas apenas quando o roteamento justificar a complexidade.
