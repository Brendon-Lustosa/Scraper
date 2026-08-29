# Plano do Projeto

Documento vivo que registra as decisões de design e o progresso dos ciclos
de desenvolvimento deste projeto.

## Visão

Scraper que monitora o preço de **vários** produtos em lojas online, guarda o
histórico de preços em um banco relacional e avisa o usuário quando o preço
cai, por **email** e **webhook**.

## Fase atual

**Ciclo v1 — API + Banco de Dados**: criar a camada de persistência em SQLite
e a API REST (FastAPI) para cadastro e consulta de produtos. O scraper real
fica para o próximo ciclo.

## Decisões de design

- **Múltiplos produtos** — produto não é hardcoded; é entidade persistida.
- **API + banco** — SQLite com `sqlite3` (biblioteca padrão, para aprender SQL
  de verdade). Migrar para Postgres depois é trocar a string de conexão.
- **Framework** — FastAPI (Swagger automático + validação pydantic).
- **Persistência** — substitui o antigo `EstadoRepo` (JSON local) por SQLite.
- **Cadastro de produto sem preço** — `preco_atual` começa `null`; o scraper
  preenche no primeiro scrape. O dono do preço é o scraper, não o usuário.
- **URL duplicada** — retorna `409 Conflict`, padrão HTTP para recurso
  duplicado.
- **Notificações** — canais de e-mail e webhook implementam um contrato comum
  (polimorfismo). Não fazem parte da v1; apenas a interface é definida.

## Modelo de dados

`produtos` (1 → N) `historico_precos`

| Tabela | Campos |
|--------|--------|
| `produtos` | id, nome, url (unique), preco_atual, criado_em |
| `historico_precos` | id, produto_id (FK), preco, registrado_em |

## Fluxo

```
USUÁRIO cadastra produto  →  API grava PRODUTO no banco
SCRAPER (agendado)        →  pega lista de PRODUTOS, baixa preço, grava PREÇO/HISTÓRICO
NOVO preço < antigo?       →  notificação dispara EMAIL + WEBHOOK
QUALQUER UM consulta       →  API lê PRODUTOS + HISTÓRICO
```

## Progresso

- [x] Escopo e decisões definidos
- [x] Banco de dados (SQLite) e repositório
- [x] API REST (FastAPI)
- [x] Atualizar README
- [ ] Próximo ciclo: scraper (requests + BeautifulSoup)
- [ ] Próximo ciclo: notificações (email + webhook)

## Notas técnicas do ciclo v1

- `obter_conexao` usa `check_same_thread=False`: conexões SQLite não podem
  ser compartilhadas entre threads, e o FastAPI roda endpoints em threads do
  anyio. Sem isso, ocorre `sqlite3.ProgrammingError`.
- A app chama `criar_tabelas` na inicialização. Bug real pego no teste de
  ponta a ponta: sem essa chamada, o banco era criado vazio e os endpoints
  falhavam com `no such table: produtos`. Os testes unitários não pegaram
  porque não replicavam o fluxo real de inicialização.

## Como retomar o trabalho

Reler este arquivo e o `CONTRATO_API.md` restaura todo o contexto das
decisões. O `README.md` reflete o estado atual do código.
