# Contrato da API

Especificação dos endpoints REST do `book-price-scraper`. Define, antes do
código, o que cada rota faz, o que recebe e o que devolve. O FastAPI gera a
documentação Swagger automaticamente a partir desta API.

## Endpoints

| Método | Rota | Recebe (body) | Sucesso | Erros |
|--------|------|---------------|---------|-------|
| `POST` | `/produtos` | `{nome, url}` | `201` + produto criado (com `id`) | `409` se URL duplicada, `422` se payload inválido |
| `GET` | `/produtos` | — | `200` + lista de produtos | — |
| `GET` | `/produtos/{id}` | — | `200` + produto | `404` |
| `GET` | `/produtos/{id}/historico` | — | `200` + lista de preços | `404` |
| `DELETE` | `/produtos/{id}` | — | `204` (sem corpo) | `404` |

## Definições

### Produto

Cadastro envia apenas `nome` e `url`. O `preco_atual` começa como `null` e é
preenchido pelo scraper no primeiro scrape.

```json
{
  "nome": "string",
  "url": "string"
}
```

Resposta de um produto:

```json
{
  "id": 1,
  "nome": "string",
  "url": "string",
  "preco_atual": null,
  "criado_em": "2026-08-29T00:00:00"
}
```

### Histórico de preços

```json
[
  {
    "id": 1,
    "produto_id": 1,
    "preco": 42.9,
    "registrado_em": "2026-08-29T00:00:00"
  }
]
```

## Regras

- **URL duplicada** retorna `409 Conflict` (padrão HTTP para recurso
  duplicado).
- **`preco_atual`** não é enviado no cadastro — é gerenciado pelo scraper.
- Identificar produto inexistente retorna `404 Not Found`.
- **URL inválida** entrada que não é `http://` ou `https://` retorna
  `422 Unprocessable Entity` (validada pelo `HttpUrl` do Pydantic).
- **`nome` vazio** retorna `422 Unprocessable Entity` (`min_length=1`).
- **Preços em reais na API** — a API recebe e devolve preços como decimal
  (`52.9`). No banco os preços são persistidos em **centavos** (`INTEGER`,
  `5290`) para aritmética exata; a conversão `/100` acontece apenas na
  serialização.
- **Timestamps** no formato ISO 8601 sem fuso: `YYYY-MM-DDTHH:MM:SS`
  (UTC, banco usa `strftime('%Y-%m-%dT%H:%M:%S','now')`).
- **Histórico** é retornado em ordem de inserção (mais antigo primeiro),
  garantida pelo `id`.
