from dataclasses import dataclass


@dataclass
class Produto:
    """Entidade do domínio: o produto cujo preço é monitorado.

    `preco_atual` é guardado em centavos (int) para garantir aritmética
    exata nas comparações de preço. A conversão para decimal acontece só
    na serialização da API.
    """

    nome: str
    url: str
    preco_atual: int | None = None
    id: int | None = None
    criado_em: str | None = None
