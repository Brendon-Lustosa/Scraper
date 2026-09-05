import pytest
from fastapi.testclient import TestClient

from src.api.main import criar_app
from src.repositories.database import gerenciar_conexao
from src.repositories.produto_repo import ProdutoRepository


@pytest.fixture
def caminho_teste(tmp_path):
    return tmp_path / "teste.db"


@pytest.fixture
def client(caminho_teste):
    app = criar_app(caminho_teste)
    with TestClient(app) as test_client:
        yield test_client


def test_app_cria_tabelas_automaticamente(caminho_teste):
    with TestClient(criar_app(caminho_teste)):
        pass

    with gerenciar_conexao(caminho_teste) as conexao:
        nomes = [
            t[0]
            for t in conexao.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        ]

    assert "produtos" in nomes
    assert "historico_precos" in nomes


def test_cadastrar_produto(client):
    resposta = client.post(
        "/produtos",
        json={"nome": "Livro A", "url": "https://example.com/a"},
    )

    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["id"] is not None
    assert dados["preco_atual"] is None


def test_cadastrar_produto_busca_http_409_quando_duplicado(client):
    client.post("/produtos", json={"nome": "A", "url": "https://example.com/a"})

    resposta = client.post(
        "/produtos", json={"nome": "B", "url": "https://example.com/a"}
    )

    assert resposta.status_code == 409


def test_cadastrar_sem_url_retorna_422(client):
    resposta = client.post("/produtos", json={"nome": "A"})

    assert resposta.status_code == 422


def test_cadastrar_sem_nome_retorna_422(client):
    resposta = client.post(
        "/produtos", json={"nome": "", "url": "https://example.com/a"}
    )

    assert resposta.status_code == 422


def test_listar_produtos(client):
    client.post("/produtos", json={"nome": "A", "url": "https://example.com/a"})

    resposta = client.get("/produtos")

    assert resposta.status_code == 200
    assert len(resposta.json()) == 1


def test_obter_produto_por_id(client):
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    resposta = client.get(f"/produtos/{criado['id']}")

    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "A"


def test_obter_produto_inexistente_retorna_404(client):
    resposta = client.get("/produtos/999")

    assert resposta.status_code == 404


def test_historico_vazio_retorna_lista_vazia(client):
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    resposta = client.get(f"/produtos/{criado['id']}/historico")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_remover_produto_retorna_204(client):
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    resposta = client.delete(f"/produtos/{criado['id']}")

    assert resposta.status_code == 204
    assert client.get(f"/produtos/{criado['id']}").status_code == 404


def test_remover_produto_inexistente_retorna_404(client):
    resposta = client.delete("/produtos/999")

    assert resposta.status_code == 404


def test_cadastrar_com_url_invalida_retorna_422(client):
    resposta = client.post("/produtos", json={"nome": "A", "url": "nao-e-url"})

    assert resposta.status_code == 422


def test_preco_atual_aparece_em_reais(client, caminho_teste):
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    with gerenciar_conexao(caminho_teste) as conexao:
        ProdutoRepository(conexao).registrar_preco(criado["id"], 5290)

    resposta = client.get(f"/produtos/{criado['id']}")

    assert resposta.status_code == 200
    assert resposta.json()["preco_atual"] == 52.9


def test_historico_devolve_precos_em_reais_nesta_ordem(client, caminho_teste):
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    with gerenciar_conexao(caminho_teste) as conexao:
        repo = ProdutoRepository(conexao)
        repo.registrar_preco(criado["id"], 5290)
        repo.registrar_preco(criado["id"], 5280)

    resposta = client.get(f"/produtos/{criado['id']}/historico")

    assert resposta.status_code == 200
    assert [preco["preco"] for preco in resposta.json()] == [52.9, 52.8]
