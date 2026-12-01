class Titulo:
    def __init__(self, dados):
        self.titulo = dados["titulo"]
        self.tipo = dados["tipo"]
        self.ano = dados["ano"]
        self.minutos = dados["minutos"]
        self.temporadas = dados["temporadas"]
        self.classificacao = dados["classificacao"]
        self.pais = dados["pais"]
        self.generos = dados["generos"]

    def __str__(self):
        return self.titulo

    def faixa(self):
        if self.tipo == "Filme":
            if self.minutos < 90:
                return "Filme curto"
            if self.minutos <= 120:
                return "Filme medio"
            return "Filme longo"
        if self.temporadas == 1:
            return "Minisserie"
        if self.temporadas <= 3:
            return "Serie media"
        return "Serie longa"

    def generos_texto(self):
        return ", ".join(self.generos)


def criar_titulo(dados):
    return Titulo(dados)
