try:
    import tkinter as tk
except ImportError:
    tk = None

class GridViewer:

    def __init__(self, largura: int, altura: int, cell_size: int = 25):
        if tk is None:
            raise RuntimeError("tkinter não disponível")

        self.largura = largura
        self.altura = altura
        self.cell_size = cell_size

        self.root = tk.Tk()
        self.root.title("Simulador SMA")

        self.canvas = tk.Canvas(
            self.root,
            width=self.largura * self.cell_size,
            height=self.altura * self.cell_size,
            bg="white",
        )
        self.canvas.pack()

        # pequeno truque para manter a janela responsiva
        self.root.update()

    def desenhar(self, ambiente, agentes):
        self.canvas.delete("all")

        # desenhar células do ambiente; assumimos interface semelhante aos ambientes definidos
        if hasattr(ambiente, "grid"):
            for y in range(ambiente.altura):
                for x in range(ambiente.largura):
                    v = ambiente.grid[y][x]
                    cor = "white"
                    if v == getattr(ambiente, "OBSTACULO", -1):
                        cor = "black"
                    elif v == getattr(ambiente, "FAROL", -1):
                        cor = "yellow"
                    elif v == getattr(ambiente, "RECURSO", -1):
                        cor = "green"
                    elif v == getattr(ambiente, "NINHO", -1):
                        cor = "blue"

                    x0 = x * self.cell_size
                    y0 = y * self.cell_size
                    x1 = x0 + self.cell_size
                    y1 = y0 + self.cell_size
                    self.canvas.create_rectangle(x0, y0, x1, y1, fill=cor, outline="grey")

        # desenhar agentes por cima
        if hasattr(ambiente, "pos_agentes"):
            for i, agente in enumerate(agentes):
                if agente not in ambiente.pos_agentes:
                    continue
                x, y = ambiente.pos_agentes[agente]
                x0 = x * self.cell_size + 3
                y0 = y * self.cell_size + 3
                x1 = x0 + self.cell_size - 6
                y1 = y0 + self.cell_size - 6
                cores = ["red", "orange", "purple", "brown"]
                cor = cores[i % len(cores)]
                self.canvas.create_oval(x0, y0, x1, y1, fill=cor, outline="black")

        self.root.update()
