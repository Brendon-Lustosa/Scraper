from pathlib import Path


class EstadoRepo():
    def __init__(self, caminho):
        self.caminho = caminho

    def ler(self):
        if not self.caminho.exists():
            return None
