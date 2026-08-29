import sqlite3

import pytest

from src.repositories.database import criar_tabelas, obter_conexao


def test_obter_conexao_cria_arquivo(tmp_path):
    caminho = tmp_path / "teste.db"
    conexao = obter_conexao(caminho)
    conexao.close()
    assert caminho.exists()


def test_criar_tabelas_produtos_e_historico(tmp_path):
    caminho = tmp_path / "teste.db"
    conexao = obter_conexao(caminho)
    criar_tabelas(conexao)

    tabelas = conexao.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    nomes = [t[0] for t in tabelas]

    assert "produtos" in nomes
    assert "historico_precos" in nomes
    conexao.close()


def test_tabela_produtos_tem_tipos_corretos(tmp_path):
    caminho = tmp_path / "teste.db"
    conexao = obter_conexao(caminho)
    criar_tabelas(conexao)

    colunas = conexao.execute("PRAGMA table_info(produtos)").fetchall()
    nomes = [c[1] for c in colunas]

    assert "id" in nomes
    assert "nome" in nomes
    assert "url" in nomes
    assert "preco_atual" in nomes
    assert "criado_em" in nomes
    conexao.close()


def test_tabela_historico_tem_chave_estrangeira_para_produtos(tmp_path):
    caminho = tmp_path / "teste.db"
    conexao = obter_conexao(caminho)
    criar_tabelas(conexao)

    colunas = conexao.execute("PRAGMA table_info(historico_precos)").fetchall()
    nomes = [c[1] for c in colunas]

    assert "produto_id" in nomes
    conexao.close()


def test_criar_tabelas_pode_rodar_duas_vezes(tmp_path):
    caminho = tmp_path / "teste.db"
    conexao = obter_conexao(caminho)
    criar_tabelas(conexao)
    criar_tabelas(conexao)
    conexao.close()


def test_url_e_unica(tmp_path):
    caminho = tmp_path / "teste.db"
    conexao = obter_conexao(caminho)
    criar_tabelas(conexao)

    conexao.execute(
        "INSERT INTO produtos (nome, url) VALUES (?, ?)",
        ("Livro A", "https://example.com/a"),
    )
    with pytest.raises(sqlite3.IntegrityError):
        conexao.execute(
            "INSERT INTO produtos (nome, url) VALUES (?, ?)",
            ("Livro B", "https://example.com/a"),
        )
    conexao.close()
