import sqlite3

from src.models.produto import Produto


class ProdutoDuplicado(Exception):
    pass


class ProdutoRepository:
    def __init__(self, conexao: sqlite3.Connection):
        self.conexao = conexao

    def cadastrar(self, produto: Produto) -> Produto:
        try:
            cursor = self.conexao.execute(
                "INSERT INTO produtos (nome, url) VALUES (?, ?)",
                (produto.nome, produto.url),
            )
        except sqlite3.IntegrityError as erro:
            raise ProdutoDuplicado(f"URL já cadastrada: {produto.url}") from erro

        produto_id = cursor.lastrowid
        if produto_id is None:
            raise RuntimeError("Produto recém-cadastrado não possui ID válido")

        self.conexao.commit()
        salvo = self.obter_por_id(produto_id)
        if salvo is None:
            raise RuntimeError("Produto recém-cadastrado não foi encontrado no banco")
        return salvo

    def obter_por_url(self, url: str) -> Produto | None:
        linha = self.conexao.execute(
            "SELECT * FROM produtos WHERE url = ?", (url,)
        ).fetchone()
        if linha is None:
            return None
        return self._para_produto(linha)

    def obter_por_id(self, produto_id: int) -> Produto | None:
        linha = self.conexao.execute(
            "SELECT * FROM produtos WHERE id = ?", (produto_id,)
        ).fetchone()
        if linha is None:
            return None
        return self._para_produto(linha)

    def listar(self) -> list[Produto]:
        linhas = self.conexao.execute("SELECT * FROM produtos ORDER BY id").fetchall()
        return [self._para_produto(linha) for linha in linhas]

    def remover(self, produto_id: int) -> None:
        self.conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
        self.conexao.commit()

    def registrar_preco(self, produto_id: int, preco: int) -> Produto:
        with self.conexao:
            self.conexao.execute(
                "UPDATE produtos SET preco_atual = ? WHERE id = ?",
                (preco, produto_id),
            )
            self.conexao.execute(
                "INSERT INTO historico_precos (produto_id, preco) VALUES (?, ?)",
                (produto_id, preco),
            )
        produto = self.obter_por_id(produto_id)
        if produto is None:
            raise ValueError(f"Produto {produto_id} não encontrado")
        return produto

    def listar_historico(self, produto_id: int) -> list[dict]:
        linhas = self.conexao.execute(
            "SELECT id, produto_id, preco, registrado_em "
            "FROM historico_precos WHERE produto_id = ? ORDER BY id",
            (produto_id,),
        ).fetchall()
        return [dict(linha) for linha in linhas]

    @staticmethod
    def _para_produto(linha: sqlite3.Row) -> Produto:
        return Produto(
            id=linha["id"],
            nome=linha["nome"],
            url=linha["url"],
            preco_atual=linha["preco_atual"],
            criado_em=linha["criado_em"],
        )
