import sqlite3
from pathlib import Path

DEFAULT_CAMINHO_BANCO = Path("data") / "livros.db"


def obter_conexao(caminho=DEFAULT_CAMINHO_BANCO):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conexao = sqlite3.connect(caminho, check_same_thread=False)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabelas(conexao):
    conexao.executescript(
        """
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            preco_atual REAL,
            criado_em TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS historico_precos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            preco REAL NOT NULL,
            registrado_em TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (produto_id) REFERENCES produtos (id) ON DELETE CASCADE
        );
        """
    )
    conexao.commit()
