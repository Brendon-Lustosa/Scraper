# book-price-scraper

Monitora o preço de vários produtos em lojas online, guarda o histórico de
preços em um banco relacional e avisa quando o preço cai.

## Problema

Acompanhar o preço de um produto todo dia para aproveitar uma promoção é
trabalhoso — a gente esquece e a queda passa despercebida. Este projeto
automatiza a tarefa: monitora vários produtos, guarda o preço atual e o
histórico e avisa quando o preço cai.

O domínio do projeto é o monitoramento de preços em geral; o primeiro caso
configurado é um livro da loja-exemplo books.toscrape.com.

## Stack

- Python 3.12
- FastAPI — API REST com documentação automática (Swagger)
- uvicorn — servidor da API
- sqlite3 — banco de dados relacional (biblioteca padrão)
- requests — baixa a página do produto
- BeautifulSoup — extrai o preço do HTML
- pytest — testes (metodologia TDD)
- ruff — lint e formatação

## Arquitetura

**Monolito Modular**: um único projeto, organizado por responsabilidade.

```
src/
├── models/        # Entidades
├── repositories/  # Acesso ao banco (SQL)
├── api/           # Rotas REST da API
├── services/      # Lógica de negócio
└── notificacoes/  # Avisos (e-mail e webhook)
```

Escolhi Monolito Modular porque o projeto é pequeno e os módulos são
isolados, então crescer é trocar um módulo sem reescrever os outros: uma
notificação por e-mail, por exemplo, mexe só em `notificacoes`.

## Banco de dados

SQLite, banco relacional real que dispensa configuração de servidor. As
tabelas são criadas automaticamente na primeira execução (lifespan do
FastAPI).

- `produtos` — cada produto monitorado (nome, url única, preço atual)
- `historico_precos` — histórico de preços de cada produto

Os preços são persistidos em **centavos** (inteiros) para garantir aritmética
exata na comparação; a API converte para decimal (`52.9`) na serialização.

## API

Os endpoints seguem o contrato em `CONTRATO_API.md`. A documentação
interativa fica em `http://localhost:8000/docs`.

| Método | Rota | Ação |
|--------|------|------|
| `POST` | `/produtos` | Cadastrar um produto |
| `GET` | `/produtos` | Listar produtos |
| `GET` | `/produtos/{id}` | Ver um produto |
| `GET` | `/produtos/{id}/historico` | Ver o histórico de preços |
| `DELETE` | `/produtos/{id}` | Remover um produto |

## Como rodar

Linux / WSL:

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/uvicorn src.api.main:app --reload
```

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn src.api.main:app --reload
```

Rodar os testes e o lint:

```bash
./venv/bin/python -m pytest
./venv/bin/python -m ruff check .
./venv/bin/python -m ruff format .
```

## Próximos passos

- Scraper: buscar o preço real da página e gravar no histórico
- Notificações: e-mail e webhook quando o preço cair
