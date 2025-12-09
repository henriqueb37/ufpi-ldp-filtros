import cv2
import numpy as np
from abc import ABC, abstractmethod
from typing import override
from PIL import Image, ImageOps, ImageFilter

class Filtro(ABC):
    nome: str

    @abstractmethod
    def aplicar(self, image: Image.Image) -> Image.Image:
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

            rgb_image = Image.merge('RGB', (r, g, b))

            r, g, b = ImageOps.invert(rgb_image).split()

            return Image.merge('RGBA', (r, g, b, a))
        else:
            return ImageOps.invert(image)


class FiltroPretoBranco(Filtro):
    nome: str = 'Preto e Branco'

    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        gray = image.convert('L')

        threshold = 128

        return gray.point(lambda x: 255 if x > threshold else 0, mode='1')


class FiltroCartoon(Filtro):
    nome: str = "Cartoon"

    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        img = np.array(image.convert("RGB"))
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        smooth = cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)

        Z = smooth.reshape((-1, 3))
        Z = np.float32(Z)

        K = 8
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        _, labels, centers = cv2.kmeans(Z, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

        centers = np.uint8(centers)
        poster = centers[labels.flatten()]
        poster = poster.reshape(img.shape)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 7)

        edges = cv2.Canny(gray, 40, 100)
        edges = cv2.dilate(edges, None)
        edges = cv2.GaussianBlur(edges, (3, 3), 0)

        edges_inv = cv2.bitwise_not(edges)
        edges_inv = cv2.cvtColor(edges_inv, cv2.COLOR_GRAY2BGR)

        cartoon = cv2.bitwise_and(poster, edges_inv)

        cartoon = cv2.cvtColor(cartoon, cv2.COLOR_BGR2RGB)
        return Image.fromarray(cartoon)


class FiltroCartoonv2(Filtro):
    nome: str = 'CartoonV2'
    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        if image.mode not in ['RGB', 'RGBA']:
            rgb_image = image.convert('RGB')
        else:
            rgb_image = image.copy()

        smoothed = rgb_image.filter(ImageFilter.SMOOTH_MORE)

        edges = smoothed.filter(ImageFilter.FIND_EDGES)
        edges = edges.convert('L')

        result = smoothed.quantize(colors=8).convert('RGB')

        result_img_data = result.getdata()
        edges_data = edges.getdata()

        new_pixels = []

        for i in range(len(result_img_data)):
            r, g, b = result_img_data[i]
            edge_val = edges_data[i]

            if edge_val > 30:
                r = max(0, r - 100)
                g = max(0, g - 100)
                b = max(0, b - 100)

            new_pixels.append((r, g, b))

        result.putdata(new_pixels)

        if image.mode == 'RGBA':
            alpha = image.getchannel('A')
            result = result.convert('RGBA')
            result.putalpha(alpha)

        return result


class FiltroContorno(Filtro):
    nome: str = 'Contorno'

    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        if image.mode != 'L':
            gray = image.convert('L')
        else:
            gray = image

        edges = gray.filter(ImageFilter.FIND_EDGES)

        inverted = ImageOps.invert(edges)
        return inverted


class FiltroBlurred(Filtro):
    nome: str = 'Blurred'

    @override
    def aplicar(self, image: Image.Image) -> Image.Image:
        return image.filter(ImageFilter.GaussianBlur(radius=5))
