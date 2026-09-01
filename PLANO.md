# Plano do Projeto

Documento vivo que registra as decisões de design e o progresso dos ciclos
de desenvolvimento deste projeto.

## Visão

Scraper que monitora o preço de **vários** produtos em lojas online, guarda o
histórico de preços em um banco relacional e avisa o usuário quando o preço
cai, por **email** e **webhook**.

## Fase atual

**Ciclo v1.5 — Revisão de qualidade do ciclo v1**: limpeza de código morto,
validação de entrada (`HttpUrl`), integridade referencial (`ON DELETE
CASCADE`) e ciclo de vida da conexão (`lifespan`). Em seguida, partimos para
o **Ciclo v2 — Scraper**.

## Revisão do ciclo v1 (checklist da revisão)

> Ferramentas e conceitos aprendidos: TDD (RED/GREEN), quando algo "roda no
> editor mas não no teste" (buffer vs disco, e o `git status` como prova),
> `Sqlite3.ProgrammingError` (tipos Pydantic não entram direto no banco).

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
- [ ] **PASSO 4 — Lifespan do FastAPI** *(em andamento — PONTO DE PARADA)*:
      substituir `app = criar_app()` (conexão aberta no import, nunca fechada)
      por `lifespan`, que abre a conexão no startup e fecha no shutdown.
      Ferramenta: `@contextmanager` (lesson: palavra-chave `with`, mesma do
      `with pytest.raises(...)`).
- [ ] **PASSO 5 — `registrar_preco` atômico + type hints**: gravar histórico
      E atualizar `preco_atual` num único commit (hoje o repo não atualiza
      `preco_atual` — o scraper decidirá quando chamar). Anotar retornos dos
      métodos do repo (`-> Produto`), o que também resolve o aviso "`id` não é
      atributo de `None`" do Pyright/VSCode.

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

## Progresso do ciclo v1

- [x] Escopo e decisões definidos
- [x] Banco de dados (SQLite) e repositório
- [x] API REST (FastAPI)
- [x] Atualizar README
- [x] Revisão de qualidade — passos 1, 2 e 3 (código morto, `HttpUrl`, CASCADE)
- [ ] Revisão de qualidade — passo 4 (`lifespan`) **← PARADO AQUI**
- [ ] Revisão de qualidade — passo 5 (`registrar_preco` atômico + type hints)

## Ciclo v2 — Scraper (planejado)

- [ ] `src/scraper/` com fetch (httpx) e parse (BeautifulSoup) separados
- [ ] Alvo de teste: página de livro de `books.toscrape.com`
- [ ] TDD com HTML de fixture (sem rede nos testes)
- [ ] Orquestrador: lista produtos → busca preço → compara → grava via
      `registrar_preco` → notificação (ficará para um ciclo posterior)
- [ ] Forma de rodar: CLI manual (`python -m src.scraper`) primeiro;
      agendamento depois

## Como retomar o trabalho

Reler **este arquivo** e o `CONTRATO_API.md` restaura todo o contexto das
decisões. O `README.md` reflete o estado geral do código.

**Ponto de parada atual:** PASSO 4 do checklist acima (`lifespan` do
FastAPI). Ao retomar: responder à pergunta socrática pendente — "qual a única
palavra-chave do Python que garante execução no final de um bloco, mesmo com
erro?" (a resposta leva ao `with`/`@contextmanager`, que implementa o
lifespan).
