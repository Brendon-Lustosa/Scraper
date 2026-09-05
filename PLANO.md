# Plano do Projeto

Documento vivo que registra as decisões de design e o progresso dos ciclos
de desenvolvimento deste projeto.

## Visão

Scraper que monitora o preço de **vários** produtos em lojas online, guarda o
histórico de preços em um banco relacional e avisa o usuário quando o preço
cai, por **email** e **webhook**.

## Fase atual

**Ciclo v1.6 — Revisão de qualidade do ciclo v1 (concluído)**: limpeza de
código morto, validação de entrada (`HttpUrl`), integridade referencial
(`ON DELETE CASCADE`), ciclo de vida da conexão (`lifespan` + conexão por
request), preço em centavos, `registrar_preco` atômico e type hints.
Em seguida, partimos para o **Ciclo v2 — Scraper**.

## Revisão do ciclo v1 (checklist da revisão)

> Ferramentas e conceitos aprendidos: TDD (RED/GREEN), quando algo "roda no
> editor mas não no teste" (buffer vs disco, e o `git status` como prova),
> `Sqlite3.ProgrammingError` (tipos Pydantic não entram direto no banco),
> `@contextmanager` (execução garantida no final do bloco via `with`) e
> injeção de dependência com `Depends` do FastAPI.

- [x] **PASSO 1 — Código morto**: `EstadoRepo` (JSON) e seu teste removidos.
      Substituto: SQLite via `ProdutoRepository`. Sem código novo.
- [x] **PASSO 2 — Validação de URL**: `ProdutoEntrada.url` agora é `HttpUrl`
      (Pydantic). Converter com `str()` antes de tocar o banco. Teste novo:
      `test_cadastrar_com_url_invalida_retorna_422`. Regra documentada no
      `CONTRATO_API.md`.
- [x] **PASSO 3 — Integridade referencial**: `ON DELETE CASCADE` na FK de
      `historico_precos`. Descoberta: antes, deletar produto COM histórico
      estourava `IntegrityError` → a API devolveria erro 500. Teste novo:
      `test_remover_produto_apaga_historico`. Banco de dev recriado de forma
      definitiva (apagado `data/livros.db` e regenerado pelo `criar_tabelas`).
- [x] **PASSO 4 — Lifespan do FastAPI**: `app = criar_app()` não abre mais
      conexão no import. O `lifespan` cria as tabelas no startup; o banco é
      fechado no shutdown. Conexões são abertas **por request** via
      `Depends(obter_repo)` + `@contextmanager` (decisão H2). Efeito extra:
      importar o módulo nos testes não toca mais `data/livros.db` (H1).
      Aprendizado: o `TestClient` do Starlette só executa o lifespan dentro de
      `with TestClient(app) as client` — testes de API usam fixture com `with`.
- [x] **PASSO 5 — `registrar_preco` atômico + type hints**: num único
      `with self.conexao:` (transação) grava histórico E atualiza
      `preco_atual`, retornando `-> Produto`. Todos os métodos do repo têm
      hint de retorno — resolve o aviso "`id` não é atributo de `None`" do
      Pyright/VSCode. Exceção de domínio `ProdutoDuplicado` mapeia o
      `IntegrityError` do banco para o `409` da API (M2).

## Decisões de design

- **Múltiplos produtos** — produto não é hardcoded; é entidade persistida.
- **API + banco** — SQLite com `sqlite3` (biblioteca padrão, para aprender SQL
  de verdade). Migrar para Postgres depois é trocar a string de conexão.
- **Framework** — FastAPI (Swagger automático + validação pydantic).
- **Persistência** — substitui o antigo `EstadoRepo` (JSON local) por SQLite.
- **Cadastro de produto sem preço** — `preco_atual` começa `null`; o scraper
  preenche no primeiro scrape. O dono do preço é o scraper, não o usuário.
- **Preço em centavos (M4)** — banco guarda `INTEGER` em centavos para
  aritmética exata na comparação "preço caiu?". A conversão para decimal
  acontece só na serialização da API (`preco/100`).
- **Uma conexão por request (H2)** — `Depends(obter_repo)` abre e fecha uma
  conexão por request; elimina a corrida de threads numa conexão
  compartilhada do SQLite.
- **URL duplicada** — retorna `409 Conflict`, padrão HTTP para recurso
  duplicado. O banco garante pela constraint `UNIQUE`; a API trata o
  `ProdutoDuplicado` como `409` (sem janela de corrida).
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

## Progresso do ciclo v1

- [x] Escopo e decisões definidos
- [x] Banco de dados (SQLite) e repositório
- [x] API REST (FastAPI)
- [x] Atualizar README
- [x] Revisão de qualidade — passos 1, 2 e 3 (código morto, `HttpUrl`, CASCADE)
- [x] Revisão de qualidade — passo 4 (`lifespan` + conexão por request)
- [x] Revisão de qualidade — passo 5 (`registrar_preco` atômico + type hints)
- [x] Revisão de qualidade — extras (M4 centavos, M2 `ProdutoDuplicado`, M3
      `ORDER BY id`, M5 timestamp ISO, pyproject + ruff)

## Ciclo v2 — Scraper (planejado)

- [ ] `src/scraper/` com fetch (httpx) e parse (BeautifulSoup) separados
- [ ] Alvo de teste: página de livro de `books.toscrape.com`
- [ ] TDD com HTML de fixture (sem rede nos testes)
- [ ] Orquestrador: lista produtos → busca preço → compara → grava via
      `registrar_preco` → notificação (ficará para um ciclo posterior)
- [ ] Forma de rodar: CLI manual (`python -m src.scraper`) primeiro;
      agendamento depois
- [ ] Parser de preço: texto (`"£51.77"`) → centavos (`5177`) — a conversão
      de moeda pertence ao scraper, não à API

## Como retomar o trabalho

Reler **este arquivo** e o `CONTRATO_API.md` restaura todo o contexto das
decisões. O `README.md` reflete o estado geral do código.

**Ponto de parada atual:** Ciclo v1 concluído. Ao retomar: planejar o
**Ciclo v2 — Scraper** (`src/scraper/`, fetch com httpx + parse com
BeautifulSoup, TDD com HTML de fixture e orquestrador ligado a
`registrar_preco`).
