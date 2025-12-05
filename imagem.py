import tkinter as tk
from tkinter import IntVar, StringVar, ttk
from PIL import Image, ImageTk

from filtros import Filtro


class Imagem(ttk.Label):
    def __init__(self, parent: ttk.Frame):
        super().__init__(
            parent,
            anchor='center'
        )
        self.parent: ttk.Frame = parent
        self.imagem: Image.Image | None = None
        self.tk_image: ImageTk.PhotoImage | None = None
        self.curr_size: tuple[int, int] = (0, 0)

    def set_imagem(self, image: Image.Image):
        """Atualiza a imagem na interface."""
        self.imagem = image
        if self.curr_size > (0, 0):
            self.update_size(*self.curr_size)
        else:
            self.tk_image = ImageTk.PhotoImage(self.imagem)
            _ = self.configure(image=self.tk_image)

    def on_resize(self, event: tk.Event):
        """
        Executa quando a janela muda de tamanho.
        """
        if event.widget != self.parent:
            return
        if event.width <= 10 or event.height <= 10:
            return
        self.update_size(event.width, event.height)

    def update_size(self, width: int, height: int):
        """Redimenciona a imagem para que ela fique do tamanho certo e com a mesma proporção."""
        self.curr_size = (width, height)

        if self.imagem is None:
            return

        img_w, img_h = self.imagem.size
        ratio = min(width / img_w, height / img_h)
        new_width = img_w * ratio
        new_height = img_h * ratio
        
        if new_width <= 0 or new_height <= 0:
            return

        resized = self.imagem.resize(  # pyright: ignore[reportUnknownMemberType]
            (int(new_width), int(new_height)),
            Image.Resampling.LANCZOS
        )
        self.tk_image = ImageTk.PhotoImage(resized)
        _ = self.configure(image=self.tk_image)



class ImagemManager:
    def __init__(self, var_filtro: StringVar, var_previa: IntVar, imagem_gui: Imagem, filtros: list[type[Filtro]]):
        self.filtros: dict[str, Filtro] = {F.nome: F() for F in filtros}
        self.imagem_gui: Imagem = imagem_gui
        self.imagem_original: Image.Image | None = None
        self.imagem_filtrada: Image.Image | None = None
        self.var_filtro: StringVar = var_filtro
        self.var_previa: IntVar = var_previa

    def get_nomes(self):
        """Retorna a lista de nomes dos filtros."""
        return list(self.filtros.keys())

    def set_imagem(self, imagem: Image.Image):
        """Define a image a ser usada agora e atualiza na interface."""
        self.imagem_original = imagem
        self.imagem_gui.set_imagem(self.imagem_original)

    def update_previa(self):
        """Atualiza a prévia da imagem quando necessário."""
        if self.imagem_original is None:
            return
        if self.var_previa.get():
            if not self.var_filtro.get():
                return
            self.imagem_filtrada = self.filtros[self.var_filtro.get()].aplicar(self.imagem_original)
            self.imagem_gui.set_imagem(self.imagem_filtrada)
        else:
            self.imagem_gui.set_imagem(self.imagem_original)

    def aplicar_filtro(self):
        """Aplica o filtro na imagem atual. A imagem filtrada será então a atual."""
        if self.imagem_original is None:
            return
        if not self.var_filtro.get():
            return
        self.imagem_filtrada = self.filtros[self.var_filtro.get()].aplicar(self.imagem_original)
        self.imagem_gui.set_imagem(self.imagem_filtrada)
        self.imagem_original = self.imagem_filtrada
        self.var_filtro.set('')
