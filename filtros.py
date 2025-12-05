from abc import ABC, abstractmethod
from typing import override
from PIL import Image, ImageOps


class Filtro(ABC):
    nome: str
    @abstractmethod
    def aplicar(self, image: Image.Image) -> Image.Image:
        """Esse método recebe uma Image e retorna uma image com filtro."""
        pass


class FiltroEscalaCinza(Filtro):
    nome: str = 'Escala de Cinza'
    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        return image.convert('L')


class FiltroNegativo(Filtro):
    nome: str = 'Negativo'
    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        if image.mode == 'RGBA':
            r, g, b, a = image.split()
            rgb_image = Image.merge('RGB', (r,g,b))
            r, g, b = ImageOps.invert(rgb_image).split()
            return Image.merge('RGBA', (r,g,b,a))
        else:
            return ImageOps.invert(image)
