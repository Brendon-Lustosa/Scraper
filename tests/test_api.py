from fastapi.testclient import TestClient

from src.api.main import criar_app
from src.repositories.database import obter_conexao


def criar_client(tmp_path):
    conexao = obter_conexao(tmp_path / "teste.db")
    app = criar_app(conexao)
    return TestClient(app)


def test_app_cria_tabelas_automaticamente(tmp_path):
    conexao = obter_conexao(tmp_path / "teste.db")
    TestClient(criar_app(conexao))

    tabelas = conexao.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    nomes = [t[0] for t in tabelas]

    assert "produtos" in nomes
    assert "historico_precos" in nomes


def test_cadastrar_produto(tmp_path):
    client = criar_client(tmp_path)

    resposta = client.post(
        "/produtos",
        json={"nome": "Livro A", "url": "https://example.com/a"},
    )

    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["id"] is not None
    assert dados["preco_atual"] is None


def test_cadastrar_produto_busca_http_409_quando_duplicado(tmp_path):
    client = criar_client(tmp_path)
    client.post("/produtos", json={"nome": "A", "url": "https://example.com/a"})

    resposta = client.post(
        "/produtos", json={"nome": "B", "url": "https://example.com/a"}
    )

    assert resposta.status_code == 409


def test_cadastrar_sem_url_retorna_422(tmp_path):
    client = criar_client(tmp_path)

    resposta = client.post("/produtos", json={"nome": "A"})

    assert resposta.status_code == 422


def test_listar_produtos(tmp_path):
    client = criar_client(tmp_path)
    client.post("/produtos", json={"nome": "A", "url": "https://example.com/a"})

    resposta = client.get("/produtos")

    assert resposta.status_code == 200
    assert len(resposta.json()) == 1


def test_obter_produto_por_id(tmp_path):
    client = criar_client(tmp_path)
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    resposta = client.get(f"/produtos/{criado['id']}")

    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "A"


def test_obter_produto_inexistente_retorna_404(tmp_path):
    client = criar_client(tmp_path)

    resposta = client.get("/produtos/999")

    assert resposta.status_code == 404


def test_historico_vazio_retorna_lista_vazia(tmp_path):
    client = criar_client(tmp_path)
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    resposta = client.get(f"/produtos/{criado['id']}/historico")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_remover_produto_retorna_204(tmp_path):
    client = criar_client(tmp_path)
    criado = client.post(
        "/produtos", json={"nome": "A", "url": "https://example.com/a"}
    ).json()

    resposta = client.delete(f"/produtos/{criado['id']}")

    assert resposta.status_code == 204
    assert client.get(f"/produtos/{criado['id']}").status_code == 404


def test_remover_produto_inexistente_retorna_404(tmp_path):
    client = criar_client(tmp_path)

    resposta = client.delete("/produtos/999")

    assert resposta.status_code == 404

def test_cadastrar_com_url_invalida_retorna_422(tmp_path):
    client = criar_client(tmp_path)

    resposta = client.post(
        "/produtos", json={"nome": "A", "url": "nao-e-url"}
    )

    assert resposta.status_code == 422
