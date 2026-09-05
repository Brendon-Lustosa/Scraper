from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, HttpUrl

from src.models.produto import Produto
from src.repositories.database import (
    DEFAULT_CAMINHO_BANCO,
    criar_tabelas,
    gerenciar_conexao,
)
from src.repositories.produto_repo import ProdutoDuplicado, ProdutoRepository


class ProdutoEntrada(BaseModel):
    nome: str = Field(min_length=1)
    url: HttpUrl


def criar_app(caminho_banco=DEFAULT_CAMINHO_BANCO):
    @asynccontextmanager
    async def lifespan(app):
        with gerenciar_conexao(caminho_banco) as conexao:
            criar_tabelas(conexao)
        yield

    def obter_repo() -> Iterator[ProdutoRepository]:
        with gerenciar_conexao(caminho_banco) as conexao:
            yield ProdutoRepository(conexao)

    app = FastAPI(title="book-price-scraper", lifespan=lifespan)

    @app.post("/produtos", status_code=201)
    def cadastrar_produto(
        produto: ProdutoEntrada,
        repo: ProdutoRepository = Depends(obter_repo),
    ):
        if repo.obter_por_url(url=str(produto.url)) is not None:
            raise HTTPException(status_code=409, detail="URL já cadastrada")
        try:
            salvo = repo.cadastrar(Produto(nome=produto.nome, url=str(produto.url)))
        except ProdutoDuplicado:
            raise HTTPException(status_code=409, detail="URL já cadastrada") from None
        return _serializar_produto(salvo)

    @app.get("/produtos")
    def listar_produtos(repo: ProdutoRepository = Depends(obter_repo)):
        return [_serializar_produto(p) for p in repo.listar()]

    @app.get("/produtos/{produto_id}")
    def obter_produto(produto_id: int, repo: ProdutoRepository = Depends(obter_repo)):
        produto = repo.obter_por_id(produto_id)
        if produto is None:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        return _serializar_produto(produto)

    @app.get("/produtos/{produto_id}/historico")
    def obter_historico(produto_id: int, repo: ProdutoRepository = Depends(obter_repo)):
        if repo.obter_por_id(produto_id) is None:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        return _serializar_historico(repo.listar_historico(produto_id))

    @app.delete("/produtos/{produto_id}", status_code=204)
    def remover_produto(produto_id: int, repo: ProdutoRepository = Depends(obter_repo)):
        if repo.obter_por_id(produto_id) is None:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        repo.remover(produto_id)

    return app


def _serializar_produto(produto: Produto) -> dict:
    return {
        "id": produto.id,
        "nome": produto.nome,
        "url": produto.url,
        "preco_atual": _centavos_para_reais(produto.preco_atual),
        "criado_em": produto.criado_em,
    }


def _serializar_historico(registros: list[dict]) -> list[dict]:
    return [
        {
            "id": registro["id"],
            "produto_id": registro["produto_id"],
            "preco": _centavos_para_reais(registro["preco"]),
            "registrado_em": registro["registrado_em"],
        }
        for registro in registros
    ]


def _centavos_para_reais(preco: int | None) -> float | None:
    if preco is None:
        return None
    return preco / 100


app = criar_app()
