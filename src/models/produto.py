from dataclasses import dataclass


@dataclass
class Produto:
    """Entidade do domínio: o produto cujo preço é monitorado."""

    nome: str
    url: str
    preco_atual: float | None = None
    id: int | None = None
    criado_em: str | None = None
