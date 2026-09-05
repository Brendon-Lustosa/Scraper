import sqlite3

import pytest

from src.models.produto import Produto
from src.repositories.database import criar_tabelas, obter_conexao
from src.repositories.produto_repo import ProdutoDuplicado, ProdutoRepository


def criar_repo(tmp_path):
    conexao = obter_conexao(tmp_path / "teste.db")
    criar_tabelas(conexao)
    return ProdutoRepository(conexao), conexao


def test_cadastrar_produto(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    produto = Produto(nome="Livro A", url="https://example.com/a")

    salvo = repo.cadastrar(produto)

    assert salvo.id is not None
    assert salvo.preco_atual is None
    conexao.close()


def test_obter_por_url_retorna_produto(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))

    encontrado = repo.obter_por_url("https://example.com/a")

    assert encontrado is not None
    assert encontrado.nome == "Livro A"
    conexao.close()


def test_obter_por_url_inexistente_retorna_none(tmp_path):
    repo, conexao = criar_repo(tmp_path)

    assert repo.obter_por_url("https://example.com/nao-existe") is None
    conexao.close()


def test_cadastrar_url_duplicada_levanta_produto_duplicado(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))

    with pytest.raises(ProdutoDuplicado):
        repo.cadastrar(Produto(nome="Livro B", url="https://example.com/a"))
    conexao.close()


def test_listar_produtos(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    repo.cadastrar(Produto(nome="Livro B", url="https://example.com/b"))

    produtos = repo.listar()

    assert len(produtos) == 2
    conexao.close()


def test_obter_por_id(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None

    encontrado = repo.obter_por_id(salvo.id)

    assert encontrado is not None
    assert encontrado.id == salvo.id
    conexao.close()


def test_obter_por_id_inexistente_retorna_none(tmp_path):
    repo, conexao = criar_repo(tmp_path)

    assert repo.obter_por_id(999) is None
    conexao.close()


def test_registrar_preco_no_historico(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None

    repo.registrar_preco(salvo.id, 5290)

    historico = repo.listar_historico(salvo.id)
    assert len(historico) == 1
    assert historico[0]["preco"] == 5290
    conexao.close()


def test_registrar_preco_atualiza_preco_atual(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None

    atualizado = repo.registrar_preco(salvo.id, 5290)

    assert atualizado is not None
    assert atualizado.preco_atual == 5290

    encontrado = repo.obter_por_id(salvo.id)
    assert encontrado is not None
    assert encontrado.preco_atual == 5290
    conexao.close()


def test_historico_mantem_ordem_de_insercao(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None
    repo.registrar_preco(salvo.id, 5290)
    repo.registrar_preco(salvo.id, 5280)

    historico = repo.listar_historico(salvo.id)

    assert [preco["preco"] for preco in historico] == [5290, 5280]
    conexao.close()


def test_remover_produto_apaga_historico(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None
    repo.registrar_preco(salvo.id, 5290)

    repo.remover(salvo.id)

    assert repo.listar_historico(salvo.id) == []
    conexao.close()


def test_registrar_preco_de_produto_inexistente_levanta_erro(tmp_path):
    repo, conexao = criar_repo(tmp_path)

    with pytest.raises(sqlite3.IntegrityError):
        repo.registrar_preco(999, 5290)
    conexao.close()


def test_listar_historico_sem_registros_retorna_vazio(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None

    assert repo.listar_historico(salvo.id) == []
    conexao.close()


def test_remover_produto(tmp_path):
    repo, conexao = criar_repo(tmp_path)
    salvo = repo.cadastrar(Produto(nome="Livro A", url="https://example.com/a"))
    assert salvo.id is not None

    repo.remover(salvo.id)

    assert repo.obter_por_id(salvo.id) is None
    conexao.close()
