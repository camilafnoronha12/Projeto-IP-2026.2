
"""Reprodução de vídeos sem áudio usando OpenCV e Pygame."""

import os
import pygame

try:
    import cv2
except ImportError:
    cv2 = None

_para_imagem = getattr(pygame.image, "frombytes", None) or pygame.image.fromstring


class Video:
    def __init__(self, caminho, tamanho):
        self.tamanho = tamanho
        self.cap = None
        self.terminou = True
        self.imagem = None

        caminho = os.path.abspath(caminho)

        print("\n--- DIAGNÓSTICO DO VÍDEO ---")
        print("Caminho:", caminho)
        print("Arquivo existe:", os.path.isfile(caminho))

        if cv2 is None:
            print("ERRO: OpenCV não está instalado.")
            return

        print("OpenCV:", cv2.__version__)

        if not os.path.isfile(caminho):
            print("ERRO: arquivo não encontrado.")
            return

        # Força a utilização do FFmpeg.
        cap = cv2.VideoCapture(caminho, cv2.CAP_FFMPEG)

        if not cap.isOpened():
            print("ERRO: FFmpeg não conseguiu abrir o vídeo.")
            cap.release()
            return

        self.cap = cap
        self.fps = cap.get(cv2.CAP_PROP_FPS)

        if self.fps <= 0:
            self.fps = 30.0

        self.terminou = False
        self.inicio = None
        self.quadro = -1
        self.mostrado = -1

        print("Vídeo aberto com sucesso!")
        print("FPS:", self.fps)
        print("Backend:", cap.getBackendName())
        print("----------------------------")

    def desenhar(self, tela):
        if self.terminou:
            return True

        agora = pygame.time.get_ticks()

        if self.inicio is None:
            self.inicio = agora

        alvo = int((agora - self.inicio) * self.fps / 1000)

        while self.quadro < alvo:
            if not self.cap.grab():
                self.parar()
                return True

            self.quadro += 1

        if self.quadro != self.mostrado:
            ok, quadro = self.cap.retrieve()

            if ok:
                quadro = cv2.resize(
                    quadro,
                    self.tamanho,
                    interpolation=cv2.INTER_LINEAR
                )

                rgb = cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB)

                self.imagem = _para_imagem(
                    rgb.tobytes(),
                    self.tamanho,
                    "RGB"
                )

            self.mostrado = self.quadro

        tela.fill((0, 0, 0))

        if self.imagem is not None:
            tela.blit(self.imagem, (0, 0))

        return False

    def parar(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

        self.terminou = True
