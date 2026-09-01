import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from src.models.produto import Produto
from src.repositories.database import (
    DEFAULT_CAMINHO_BANCO,
    criar_tabelas,
    obter_conexao,
)
from src.repositories.produto_repo import ProdutoRepository


class ProdutoEntrada(BaseModel):
    nome: str
    url: HttpUrl


def criar_app(conexao=None):
    if conexao is None:
        conexao = obter_conexao(DEFAULT_CAMINHO_BANCO)
    criar_tabelas(conexao)
    repo = ProdutoRepository(conexao)
    app = FastAPI(title="book-price-scraper")

    @app.post("/produtos", status_code=201)
    def cadastrar_produto(produto: ProdutoEntrada):
        existente = repo.obter_por_url(url=str(produto.url))
        if existente is not None:
            raise HTTPException(status_code=409, detail="URL já cadastrada")
        salvo = repo.cadastrar(
            Produto(nome=produto.nome, url=str(produto.url))
        )
        return _serializar_produto(salvo)

    @app.get("/produtos")
    def listar_produtos():
        return [_serializar_produto(p) for p in repo.listar()]

    @app.get("/produtos/{produto_id}")
    def obter_produto(produto_id: int):
        produto = repo.obter_por_id(produto_id)
        if produto is None:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        return _serializar_produto(produto)

    @app.get("/produtos/{produto_id}/historico")
    def obter_historico(produto_id: int):
        if repo.obter_por_id(produto_id) is None:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        return repo.listar_historico(produto_id)

    @app.delete("/produtos/{produto_id}", status_code=204)
    def remover_produto(produto_id: int):
        if repo.obter_por_id(produto_id) is None:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        repo.remover(produto_id)

    return app


def _serializar_produto(produto):
    return {
        "id": produto.id,
        "nome": produto.nome,
        "url": produto.url,
        "preco_atual": produto.preco_atual,
        "criado_em": produto.criado_em,
    }


app = criar_app()
