from logging import exception
import sv_ttk
import requests
from io import BytesIO
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from PIL import Image
from filtros import *
from imagem import *



class Download:
    @staticmethod
    def open_image(parent_window=None):
        file_path = filedialog.askopenfilename(
            title='Selecione uma Imagem',
            filetypes=(
                ("Imagens", "*.png *.jpg *.jpeg"),
                ("Todos os Arquivos", "*.*")
            ),
            parent=parent_window
        )

        if not file_path:
            return None

        try:
            return Image.open(file_path)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir a imagem.\nErro: {e}")
            return None


    @staticmethod
    def download_image(url: str):
        if not url:
            raise ValueError("URL vazia.")

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            image_data = BytesIO(response.content)
            img = Image.open(image_data)
            return img
        except requests.exceptions.MissingSchema:
            raise ValueError("A URL deve começar com http:// ou https://")
        except Exception as e:
            raise RuntimeError(f"Erro ao baixar imagem: {e}")


    @staticmethod
    def save_image(img: Image.Image, parent_window=None):
        if img is None:
            messagebox.showwarning("Aviso", "Nenhuma imagem disponível para salvar.")
            return False

        file_path = filedialog.asksaveasfilename(
            title='Salvar imagem',
            defaultextension='.png',
            filetypes=(
                ("PNG", "*.png"),
                ("JPG", "*.jpg"),
                ("JPEG", "*.jpeg"),
                ("Todos os arquivos", "*.*")
            ),
            parent=parent_window
        )

        if not file_path:
            return False

        try:
            if file_path.lower().endswith(('.jpg', '.jpeg')) and img.mode == 'RGBA':
                img = img.convert('RGB')

            img.save(file_path)
            messagebox.showinfo("Sucesso", "Imagem salva com sucesso.")
            return True

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar imagem:\n{e}")
            return False



class Principal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Aplicar filtro')
        self.geometry('800x450')
        _ = self.rowconfigure(0, weight=1)
        _ = self.columnconfigure(0, weight=1)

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
            self.frm_tb_left, text='Abrir', command=self.on_abrir_imagem
        )
        self.btn_abrir.pack(**TBL_DEFAULT_PACK)

        self.btn_url: ttk.Button = ttk.Button(
            self.frm_tb_left, text='Pesquisar na Internet', command=self.on_abrir_url
        )
        self.btn_url.pack(**TBL_DEFAULT_PACK)

        self.btn_salvar: ttk.Button = ttk.Button(
            self.frm_tb_left, text='Salvar', command=self.on_salvar_imagem
        )
        self.btn_salvar.pack(**TBL_DEFAULT_PACK)

        self.var_filtro_cob: tk.StringVar = tk.StringVar()
        self.cob_filtro: ttk.Combobox = ttk.Combobox(
            self.frm_tb_left,
            textvariable=self.var_filtro_cob,
            state='readonly',
        )
        self.cob_filtro.pack(**TBL_DEFAULT_PACK)
        _ = self.cob_filtro.bind('<<ComboboxSelected>>', lambda x: self.on_change_filtro())

        self.btn_aplicar: ttk.Button = ttk.Button(
            self.frm_tb_left,
            text='Aplicar Filtro',
            command=self.on_aplicar_filtro,
            style='Accent.TButton'
        )
        self.btn_aplicar.pack(**TBL_DEFAULT_PACK)

        self.btn_remover_filtro: ttk.Button = ttk.Button(
            self.frm_tb_left, text='Remover Filtro', command=self.on_remover_filtro, style='Toggle.TButton'
        )
        self.btn_remover_filtro.pack(**TBL_DEFAULT_PACK)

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
            filtros=[
                FiltroEscalaCinza,
                FiltroNegativo,
                FiltroPretoBranco,
                FiltroCartoon,
                FiltroCartoonv2,
                FiltroContorno,
                FiltroBlurred
            ]
        )
        self.cob_filtro['values'] = self.imagem_manager.get_nomes()

        _ = self.frm_img.bind('<Configure>', self.imagem.on_resize)

    def on_remover_filtro(self):
        self.imagem_manager.restaurar_imagem()

    def on_abrir_url(self):
        url = tk.simpledialog.askstring('Abrir URL', 'Cole o link da imagem: ', parent=self)

        if not url:
            return

        try:
            img = Download.download_image(url)
            self.imagem_manager.set_imagem(img)
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def on_abrir_imagem(self):
        img = Download.open_image(parent_window=self)

        if img is not None:
            self.imagem_manager.set_imagem(img)

    def on_salvar_imagem(self):
        img_to_save = self.imagem_manager.imagem_original
        Download.save_image(img_to_save, parent_window=self)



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

    sv_ttk.set_theme('dark')

    root.mainloop()


if __name__ == '__main__':
    main()