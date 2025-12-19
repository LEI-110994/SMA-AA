from .base import AmbienteBase
from .farol import AmbienteFarol
from .foraging import AmbienteForaging

def criar_ambiente(params: dict) -> AmbienteBase:
    nome = params.get("ambiente", "farol")
    largura = params.get("largura", 10)
    altura = params.get("altura", 10)

    if nome == "foraging":
        num_recursos = params.get("num_recursos", 5)
        return AmbienteForaging(largura, altura, num_recursos=num_recursos)
    else:
        usar_obstaculos = bool(params.get("usar_obstaculos", False))
        return AmbienteFarol(largura, altura, usar_obstaculos=usar_obstaculos)
