"""
sons.py - Efeitos sonoros e músicas do Agente CIncreto

Coloque os arquivos em assets/sons/ (a mesma pasta "assets" do jogo):
  - efeitos:  <nome>.wav        ex.: moeda.wav, dano.wav
  - músicas:  musica_<nome>.wav ex.: musica_menu.wav, musica_jogo.wav
Também funcionam .ogg e .mp3. Se um arquivo não existir, aquele som é
simplesmente ignorado (o jogo nunca quebra por falta de som).

Usei no jogo:
    sons = Sons()
    sons.tocar("moeda")        # efeito (toca por cima de tudo)
    sons.musica("jogo")        # troca a música de fundo (se já for ela, não faz nada)
    sons.musica(None)          # para a música
    sons.pausar_musica()       # ESC
    sons.continuar_musica()
    sons.alternar_mudo()       # tecla M
"""

import os
import pygame

CAMINHO = os.path.dirname(os.path.abspath(__file__))
PASTA_SONS = os.path.join(CAMINHO, "assets", "sons")
EXTENSOES = (".wav", ".ogg", ".mp3")

VOLUME_EFEITOS = 0.7  # de 0 a 1
VOLUME_MUSICA = 0.35  # a música fica mais baixa para não cobrir os efeitos


class Sons:
    def __init__(self):
        self.ativo = True
        self.mudo = False
        self.atual = None   # nome da música que está tocando (ou None)
        self.efeitos = {}   # cache: nome -> Sound (ou None se não existir)
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(16)  # vários efeitos ao mesmo tempo
        except pygame.error:
            self.ativo = False  # sem placa de som: o jogo roda mudo

    def _arquivo(self, nome):
        for extensao in EXTENSOES:
            caminho = os.path.join(PASTA_SONS, nome + extensao)
            if os.path.exists(caminho):
                return caminho
        return None

    def tocar(self, nome):
        """Toca um efeito sonoro uma vez."""
        if not self.ativo or self.mudo:
            return
        if nome not in self.efeitos:
            caminho = self._arquivo(nome)
            som = None
            if caminho:
                try:
                    som = pygame.mixer.Sound(caminho)
                    som.set_volume(VOLUME_EFEITOS)
                except pygame.error:
                    som = None  # arquivo estragado: ignora
            self.efeitos[nome] = som
        if self.efeitos[nome]:
            self.efeitos[nome].play()

    def musica(self, nome):
        """Toca a música de fundo em loop. Se já for essa, não reinicia."""
        if not self.ativo or nome == self.atual:
            return
        self.atual = nome
        pygame.mixer.music.stop()
        if nome is None:
            return
        caminho = self._arquivo("musica_" + nome)
        if not caminho:
            return
        try:
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.set_volume(0 if self.mudo else VOLUME_MUSICA)
            pygame.mixer.music.play(-1)  # -1 = repete para sempre
        except pygame.error:
            pass

    def pausar_musica(self):
        if self.ativo:
            pygame.mixer.music.pause()

    def continuar_musica(self):
        if self.ativo:
            pygame.mixer.music.unpause()

    def alternar_mudo(self):
        """Liga/desliga todo o som (tecla M)."""
        self.mudo = not self.mudo
        if self.ativo:
            pygame.mixer.music.set_volume(0 if self.mudo else VOLUME_MUSICA)
            if self.mudo:
                pygame.mixer.stop()  # corta os efeitos que ainda estão tocando