from src.models.produto import Produto


class ProdutoRepository:
    def __init__(self, conexao):
        self.conexao = conexao

    def cadastrar(self, produto):
        cursor = self.conexao.execute(
            "INSERT INTO produtos (nome, url) VALUES (?, ?)",
            (produto.nome, produto.url),
        )
        self.conexao.commit()
        return self.obter_por_id(cursor.lastrowid)

    def obter_por_url(self, url):
        linha = self.conexao.execute(
            "SELECT * FROM produtos WHERE url = ?", (url,)
        ).fetchone()
        return self._para_produto(linha)

    def obter_por_id(self, produto_id):
        linha = self.conexao.execute(
            "SELECT * FROM produtos WHERE id = ?", (produto_id,)
        ).fetchone()
        return self._para_produto(linha)

    def listar(self):
        linhas = self.conexao.execute(
            "SELECT * FROM produtos ORDER BY id"
        ).fetchall()
        return [self._para_produto(linha) for linha in linhas]

    def remover(self, produto_id):
        self.conexao.execute(
            "DELETE FROM produtos WHERE id = ?", (produto_id,)
        )
        self.conexao.commit()

    def registrar_preco(self, produto_id, preco):
        self.conexao.execute(
            "INSERT INTO historico_precos (produto_id, preco) VALUES (?, ?)",
            (produto_id, preco),
        )
        self.conexao.commit()

    def listar_historico(self, produto_id):
        linhas = self.conexao.execute(
            "SELECT id, produto_id, preco, registrado_em "
            "FROM historico_precos WHERE produto_id = ? ORDER BY registrado_em",
            (produto_id,),
        ).fetchall()
        return [dict(linha) for linha in linhas]

    @staticmethod
    def _para_produto(linha):
        if linha is None:
            return None
        return Produto(
            id=linha["id"],
            nome=linha["nome"],
            url=linha["url"],
            preco_atual=linha["preco_atual"],
            criado_em=linha["criado_em"],
        )
