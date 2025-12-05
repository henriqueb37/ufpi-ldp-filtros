import sv_ttk
import tkinter as tk
from tkinter import ttk
from PIL import Image
from filtros import *
from imagem import *

class Principal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Aplicar filtro')
        self.geometry('800x450')
        # self.resizable(True, False)
        _ = self.rowconfigure(0, weight=1)
        _ = self.columnconfigure(0, weight=1)

        # Frame principal
        self.frm: ttk.Frame = ttk.Frame(self, padding=10)
        _ = self.frm.rowconfigure(1, weight=1)
        _ = self.frm.columnconfigure(0, weight=1)
        self.frm.grid(sticky='nsew')

        self.frm_toolbar: ttk.Frame = ttk.Frame(self.frm)
        self.frm_toolbar.grid(row=0, column=0, sticky='nsew')
        _ = self.frm_toolbar.columnconfigure(0, weight=1)

        self.frm_tb_left: ttk.Frame = ttk.Frame(self.frm_toolbar)
        self.frm_tb_left.grid(row=0, column=0, sticky='nsew')

        self.frm_tb_right: ttk.Frame = ttk.Frame(self.frm_toolbar)
        self.frm_tb_right.grid(row=0, column=1, sticky='nsew')

        self.frm_img: ttk.Frame = ttk.Frame(self.frm)
        self.frm_img.grid(row=1, column=0, sticky='nsew')

        TBL_DEFAULT_PACK = {
            'side': 'left',
            'padx': 10,
        }

        self.btn_abrir: ttk.Button = ttk.Button(
            self.frm_tb_left, text='Abrir'
        )
        self.btn_abrir.pack(**TBL_DEFAULT_PACK)  # pyright: ignore[reportArgumentType]

        self.btn_salvar: ttk.Button = ttk.Button(
            self.frm_tb_left, text='Salvar'
        )
        self.btn_salvar.pack(**TBL_DEFAULT_PACK)  # pyright: ignore[reportArgumentType]

        self.var_filtro_cob: tk.StringVar = tk.StringVar()
        self.cob_filtro: ttk.Combobox = ttk.Combobox(
            self.frm_tb_left,
            textvariable=self.var_filtro_cob,
            state='readonly',
        )
        self.cob_filtro.pack(**TBL_DEFAULT_PACK)  # pyright: ignore[reportArgumentType]
        _ = self.cob_filtro.bind('<<ComboboxSelected>>', lambda x: self.on_change_filtro())

        self.btn_aplicar: ttk.Button = ttk.Button(
            self.frm_tb_left,
            text='Aplicar Filtro',
            command=self.on_aplicar_filtro,
            style='Accent.TButton'
        )
        self.btn_aplicar.pack(**TBL_DEFAULT_PACK)  # pyright: ignore[reportArgumentType]

        self.var_prev_chk: tk.IntVar = tk.IntVar()
        self.chb_prev: ttk.Checkbutton = ttk.Checkbutton(
            self.frm_tb_right,
            text='Prévia',
            variable=self.var_prev_chk,
            onvalue=1,
            offvalue=0,
            command=self.on_toggle_previa
        )
        self.chb_prev.pack(side='right')

        self.imagem: Imagem = Imagem(self.frm_img)
        self.imagem.pack(fill='both', expand=True)

        self.imagem_manager: ImagemManager = ImagemManager(
            var_filtro=self.var_filtro_cob,
            var_previa=self.var_prev_chk,
            imagem_gui=self.imagem,
            filtros=[FiltroEscalaCinza, FiltroNegativo]
        )
        self.cob_filtro['values'] = self.imagem_manager.get_nomes()

        # Mudar essa parte aqui:
        # Tô usando um caminho estático
        self.imagem_manager.set_imagem(Image.open('/home/henrique/Imagens/omori-otherworld-telescope-wallpaper.png'))

        # Aciona o método de redimencionar imagem quando o tamanho muda
        _ = self.frm_img.bind('<Configure>', self.imagem.on_resize)

    def on_toggle_previa(self):
        self.imagem_manager.update_previa()

    def on_change_filtro(self):
        self.imagem_manager.update_previa()

    def on_aplicar_filtro(self):
        self.imagem_manager.aplicar_filtro()


        


def main():
    root = Principal()
    s = ttk.Style()
    s.configure('My.TFrame', background='orange')

    # Tema novo:
    sv_ttk.set_theme('dark')

    root.mainloop()

if __name__ == '__main__':
    main()
