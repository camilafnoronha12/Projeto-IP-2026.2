"""
fase_cannes.py - Fase 3 do Agente CIncreto: Cannes, do aeroporto ao Palais des Festivals

A Perna desce do jatinho no Aeroporto de Cannes-Mandelieu (embaixo),
atravessa as avenidas (limusines), as ruas de compras (lambretas), o Vieux
Port e a marina pulando nos IATES (cair na água tira uma vida), passa pelos
cafés (onde está o SMOKING), pelos trilhos do TREM (o sinal pisca antes de
ele passar), pela Croisette e chega ao tapete vermelho do Palais des
Festivals (em cima). O segurança só deixa entrar quem estiver de smoking.

Usa a MESMA estrutura do mapa.py e do fase_boa_viagem.py (classe Mapa,
faixas de 72 px, desenho em "pixels grandes" 2x2), então vidas, mochila,
coletáveis, sons e a Perna funcionam do mesmo jeito das outras fases.

- Os IATES usam a classe Canal da fase 2 (só muda o desenho: tronco -> iate).
- Os veículos são os desenhos do Lucas: LIMUSINES nas ruas e na Croisette
  (assets/limu_*.png) e LAMBRETAS nas ruas de compras (assets/lambreta.png).
- O TREM fica na classe Trilho e o frevo na frente do Palais na classe Frevo,
  no fim deste arquivo. O AgenteCIncreto.py pega os dois com
  fase.criar_perigos().
"""

import math
import os
import random
import pygame

import mapa
from mapa import (Mapa, LARG_P, FAIXA_P, PIXEL, SEMENTE, TAMANHO_ITEM,
                  ALTURA_FAIXA, LARGURA, COR, _ruido, _texto,
                  _base_grama, _base_calcada, _base_rua, _base_patio,
                  _bici_pintada, _seta, _coqueiro, _arbusto, _poste,
                  _floreira, VERDES_ARVORE)
from fase_boa_viagem import Canal, CBV

# ---------------------------------------------------------------------------
# Letras novas (as das outras fases continuam valendo: C, R, G ...)
# ---------------------------------------------------------------------------
NOVAS_LETRAS = {
    "J": "aeroporto_cannes",  # aeroporto de Cannes (use "J", "J"): a Perna começa aqui
    "W": "cais",              # cais de pedra do porto (seguro)
    "V": "porto",             # água do Vieux Port com IATES (use "V", "V", "V")
    "D": "cafes",             # calçada dos cafés com mesinhas (o smoking fica aqui)
    "T": "trilho",            # trilho do TREM
    "N": "rue_antibes",       # Rue d'Antibes: bicicletas e patinetes
    "L": "croisette",         # Boulevard de la Croisette: carros e limusines
    "Y": "canteiro",          # canteiro com palmeiras e bandeiras
    "S": "palais",            # Palais des Festivals (use "S", "S", "S":
                              # as de cima são o prédio, a de baixo é o tapete)
}
mapa.LETRAS.update(NOVAS_LETRAS)
# o mapa.py usa este dicionário para alternar a direção das faixas perigosas
mapa.INIMIGO_DA_FAIXA["rue_antibes"] = "lambreta"
mapa.INIMIGO_DA_FAIXA["croisette"] = "limusine"
mapa.CORES.update({"aeroporto_cannes": (150, 150, 146), "cais": (214, 196, 160),
                   "porto": (28, 120, 170), "cafes": (220, 206, 180),
                   "trilho": (128, 118, 108), "rue_antibes": (96, 94, 100),
                   "croisette": (58, 58, 64), "canteiro": (88, 160, 72),
                   "palais": (236, 226, 206)})

# Faixas onde os coletáveis podem aparecer nesta fase
FAIXAS_DE_ITEM = ("calcada", "rua", "faixa_onibus", "croisette", "rue_antibes", "cafes",
                  "cais", "canteiro")
PISTAS = ("rua", "croisette", "rue_antibes", "faixa_onibus")

# Iates do Vieux Port (mesmo formato da lista CANAIS da fase 2).
# É a fase mais difícil: os iates andam mais rápido que os troncos.
PORTOS = [  # de cima para baixo no mapa
    {"nome": "MARINA",                 # perto da Croisette: um pouco mais calma
     "velocidades": (1.6, 2.2),
     "tronco": (130, 190),
     "espaco": (150, 230)},
    {"nome": "VIEUX PORT",
     "velocidades": (2.0, 2.6, 3.2),   # px por quadro de cada faixa (de cima pra baixo)
     "tronco": (130, 190),             # tamanho dos iates (px)
     "espaco": (160, 250)},            # espaço entre iates (px)
]

# Trem: (quadros) 60 quadros = 1 segundo
TREM_ESPERA = (150, 300)   # tempo sem trem (sorteado entre os dois)
TREM_AVISO = 75            # o sinal pisca 1,25 s antes do trem passar
TREM_VELOCIDADE = 26       # px por quadro: bem mais rápido que um carro


# Iates: o casco tem 2 x CASCO_METADE pixels de desenho de altura (a faixa tem 36).
# A "sola" do pé da Perna precisa estar em cima do casco; fora dele, ela cai na água.
CASCO_METADE = 15
# quadros de tolerância com o pé fora do casco (só dá tempo de passar de um iate
# para o outro; parada com o pé na água, a Perna cai)
TOLERANCIA_PULO = 6

# Inimigo de cada faixa NESTA fase (os desenhos do Lucas).
# O AgenteCIncreto.py procura as imagens em IMAGENS_INIMIGO com esses nomes.
INIMIGOS_CANNES = {
    "rua": "limusine",
    "croisette": "limusine",
    "rue_antibes": "lambreta",
}


# Paleta desta fase
CCN = {
    "pista": (112, 112, 116), "pista_clara": (124, 124, 128), "pista_escura": (100, 100, 104),
    "cais": (214, 196, 160), "cais_claro": (228, 212, 178), "cais_escuro": (196, 178, 142),
    "pedra": (176, 158, 124),
    # a mesma cor da ondinha no desenho do iate do Lucas
    "mar": (46, 25, 247), "mar_claro": (70, 52, 250), "mar_escuro": (36, 18, 214),
    "cafe": (220, 206, 180), "cafe_claro": (232, 220, 196), "cafe_escuro": (204, 190, 164),
    "brita": (128, 118, 108), "brita_clara": (150, 140, 128), "brita_escura": (104, 96, 88),
    "dormente": (96, 66, 40), "trilho": (170, 174, 182),
    "antibes": (96, 94, 100), "antibes_claro": (108, 106, 112), "antibes_escuro": (84, 82, 88),
    "verde_ciclo": (60, 150, 90),
    "tapete": (190, 30, 40), "tapete_claro": (216, 52, 60), "tapete_escuro": (150, 20, 30),
    "dourado": (222, 176, 40), "palais": (236, 226, 206), "palais_sombra": (214, 202, 180),
    "degrau": (226, 214, 190),
}
# As cores da sombrinha de frevo
CORES_FREVO = [(220, 32, 40), (250, 196, 20), (30, 150, 70), (30, 90, 200)]
CORES_GUARDA_SOL = [((200, 30, 40), (250, 250, 250)), ((30, 70, 150), (250, 250, 250)),
                    ((40, 120, 70), (240, 230, 200))]
CORES_PUBLICO = [(110, 90, 150), (40, 70, 90), (180, 100, 30), (160, 40, 60),
                 (60, 110, 60), (30, 30, 36)]


def _pista(tipo):
    return tipo in PISTAS


# ---------------------------------------------------------------------------
# Fundo das faixas novas
# ---------------------------------------------------------------------------
def _base_pista_aviao(s, r, rng):
    """Pista do aeroporto: asfalto claro com a linha amarela do táxi."""
    s.fill(CCN["pista"], r)
    _ruido(s, r, (CCN["pista_clara"], CCN["pista_escura"]), 0.12, rng)
    s.fill((240, 196, 40), (r.x, r.centery, r.w, 2))
    for x in range(10, r.right, 40):  # marcas brancas
        s.fill((236, 236, 230), (x, r.y + 4, 20, 2))
        s.fill((236, 236, 230), (x, r.bottom - 6, 20, 2))


def _base_cais(s, r, rng, borda_cima, borda_baixo):
    """Cais de pedra clara do porto."""
    s.fill(CCN["cais"], r)
    _ruido(s, r, (CCN["cais_claro"], CCN["cais_escuro"]), 0.08, rng)
    for y in range(r.y + 6, r.bottom, 12):  # blocos de pedra
        desloca = 0 if (y // 12) % 2 else 14
        pygame.draw.line(s, CCN["pedra"], (r.x, y), (r.right, y))
        for x in range(r.x + desloca, r.right, 28):
            pygame.draw.line(s, CCN["pedra"], (x, y - 6), (x, y))
    for y0, tem in ((r.y, borda_cima), (r.bottom - 3, borda_baixo)):
        if tem:  # beirada do cais
            s.fill((160, 144, 112), (r.x, y0, r.w, 3))
            s.fill((240, 228, 200), (r.x, y0, r.w, 1))


def _base_porto(s, r, rng, muro_cima, muro_baixo):
    """Água do porto (os iates passam por cima). A faixa é toda de água: o
    concreto fica só nas faixas de cais em volta, para os iates não passarem
    por cima dele."""
    s.fill(CCN["mar"], r)
    _ruido(s, r, (CCN["mar_claro"], CCN["mar_escuro"]), 0.12, rng)
    for _ in range(r.w // 14):  # marolinhas
        x, y = rng.randrange(0, r.right - 8), rng.randrange(r.y + 3, r.bottom - 3)
        s.fill((120, 110, 255), (x, y, rng.randrange(4, 9), 1))
    for y0, tem in ((r.y, muro_cima), (r.bottom - 1, muro_baixo)):
        if tem:  # sombra fininha onde a água encosta no cais
            s.fill(CCN["mar_escuro"], (0, y0, r.w, 1))


def _base_cafes(s, r, rng):
    """Calçada de pedra portuguesa clara dos cafés."""
    s.fill(CCN["cafe"], r)
    _ruido(s, r, (CCN["cafe_claro"], CCN["cafe_escuro"]), 0.10, rng)
    for x in range(r.x, r.right, 16):
        for y in range(r.y + 4, r.bottom, 8):
            s.set_at((x + (y // 8 % 2) * 8, y), CCN["cafe_escuro"])
    s.fill(COR["meio_fio"], (r.x, r.y, r.w, 2))
    s.fill(COR["meio_fio"], (r.x, r.bottom - 2, r.w, 2))


def _base_trilho(s, r, rng):
    """Brita, dormentes e os dois trilhos do trem."""
    s.fill(CCN["brita"], r)
    _ruido(s, r, (CCN["brita_clara"], CCN["brita_escura"]), 0.30, rng)
    for x in range(2, r.right, 12):  # dormentes
        s.fill(CCN["dormente"], (x, r.y + 5, 5, r.h - 10))
        s.fill((120, 86, 56), (x, r.y + 5, 1, r.h - 10))
    for y in (r.y + 10, r.bottom - 12):  # trilhos
        s.fill((80, 82, 90), (r.x, y, r.w, 3))
        s.fill(CCN["trilho"], (r.x, y, r.w, 1))


def _base_faixa_bus(s, r, rng, linha_cima, linha_baixo):
    """Faixa de ônibus como as da França: a mesma faixa azul da fase 2,
    mas escrito "BUS" no chão (em vez de "ÔNIBUS")."""
    s.fill(CBV["azul_onibus"], r)
    _ruido(s, r, (CBV["azul_claro"], CBV["azul_escuro"]), 0.15, rng)
    if linha_cima:
        s.fill(COR["branca"], (r.x, r.y + 2, r.w, 1))
    else:
        s.fill(COR["branca"], (r.x, r.y - 1, r.w, 2))
    if linha_baixo:
        s.fill(COR["branca"], (r.x, r.bottom - 3, r.w, 1))
    for x in range(rng.randrange(40, 120), r.right - 40, 220):
        _texto(s, "BUS", (240, 240, 230), (x, r.centery), 40, 18)


def _base_rue_antibes(s, r, rng, direcao, borda_cima, borda_baixo):
    """Rua de compras: asfalto mais claro, só com o tracejado entre as faixas."""
    s.fill(CCN["antibes"], r)
    _ruido(s, r, (CCN["antibes_claro"], CCN["antibes_escuro"]), 0.12, rng)
    if borda_cima:
        s.fill(COR["branca"], (r.x, r.y + 2, r.w, 1))
    else:  # entre duas faixas: tracejado
        for x in range(rng.randrange(0, 12), r.right, 22):
            s.fill(COR["branca"], (x, r.y - 1, 12, 2))
    if borda_baixo:
        s.fill(COR["branca"], (r.x, r.bottom - 3, r.w, 1))


def _base_tapete(s, r, rng):
    """Faixa do tapete vermelho: calçada clara com o tapete no meio."""
    s.fill(CCN["palais_sombra"], r)
    _ruido(s, r, (CCN["palais"], CCN["cafe_escuro"]), 0.06, rng)
    cx = LARG_P // 2
    tapete = pygame.Rect(cx - 45, r.y, 90, r.h)
    s.fill(CCN["tapete"], tapete)
    _ruido(s, tapete, (CCN["tapete_claro"], CCN["tapete_escuro"]), 0.10, rng)
    s.fill(CCN["tapete_escuro"], (tapete.x, r.y, 2, r.h))
    s.fill(CCN["tapete_escuro"], (tapete.right - 2, r.y, 2, r.h))


# ---------------------------------------------------------------------------
# Enfeites novos
# ---------------------------------------------------------------------------
def _palmeira(s, x, yb, inclina):
    """As palmeiras da Croisette (o coqueiro do mapa.py, sem os cocos)."""
    _coqueiro(s, x, yb, inclina)


def _mastro(s, x, yb, cor):
    """Mastro com bandeira do festival."""
    pygame.draw.ellipse(s, COR["sombra_grama"], (x - 3, yb - 2, 7, 3))
    s.fill((200, 200, 206), (x, yb - 40, 2, 40))
    s.fill(cor, (x + 2, yb - 40, 12, 8))
    s.fill(CCN["dourado"], (x + 2, yb - 33, 12, 1))


def _mesa_cafe(s, x, yb, cores):
    """Mesinha redonda com duas cadeiras e guarda-sol."""
    cor1, cor2 = cores
    pygame.draw.ellipse(s, CCN["cafe_escuro"], (x - 16, yb - 4, 32, 6))
    for cx in (x - 10, x + 10):  # cadeiras de vime
        s.fill((150, 98, 52), (cx - 3, yb - 9, 6, 6))
        s.fill((120, 76, 40), (cx - 3, yb - 12, 6, 3))
    pygame.draw.ellipse(s, (240, 240, 236), (x - 7, yb - 12, 14, 6))  # mesa
    s.fill((70, 70, 76), (x, yb - 8, 1, 6))
    copa = pygame.Surface((31, 10), pygame.SRCALPHA)  # guarda-sol
    pygame.draw.ellipse(copa, cor1, (0, 0, 31, 18))
    for k in (-11, -3, 5, 13):
        pygame.draw.line(copa, cor2, (15, 0), (15 + k, 10), 3)
    s.blit(copa, (x - 15, yb - 33))
    s.fill((90, 90, 96), (x, yb - 24, 1, 12))


def _toldo_loja(s, x0, x1, y, cor):
    """Toldo listrado das lojas da Rue d'Antibes (enfeite de beirada)."""
    for x in range(x0, x1, 6):
        s.fill(cor if (x // 6) % 2 == 0 else (246, 240, 230), (x, y, 6, 5))
    s.fill(COR["contorno"], (x0, y + 5, x1 - x0, 1))


def _cabeco(s, x, yb):
    """Cabeço de amarrar barco no cais."""
    s.fill((60, 60, 66), (x - 3, yb - 6, 6, 6))
    s.fill((96, 96, 104), (x - 4, yb - 8, 8, 3))


def _sinal_trem(s, x, yb):
    """Poste do sinal do trem (a luz é acesa pela classe Trilho)."""
    s.fill(COR["poste"], (x - 1, yb - 30, 3, 30))
    s.fill((30, 30, 34), (x - 5, yb - 34, 10, 14))
    pygame.draw.circle(s, (90, 30, 30), (x, yb - 27), 3)
    s.fill((240, 240, 240), (x - 8, yb - 18, 16, 3))  # placa em X
    s.fill((200, 30, 30), (x - 8, yb - 17, 16, 1))


def _jatinho(s, cx, cy):
    """Jatinho particular branco com faixa dourada (a Perna chegou nele)."""
    branco, dourado = (246, 246, 250), CCN["dourado"]
    pygame.draw.polygon(s, (214, 214, 220), [(cx - 6, cy), (cx + 12, cy), (cx - 14, cy + 18)])
    pygame.draw.polygon(s, (214, 214, 220), [(cx - 6, cy), (cx + 12, cy), (cx - 14, cy - 18)])
    pygame.draw.ellipse(s, branco, (cx - 40, cy - 6, 80, 12))
    pygame.draw.ellipse(s, COR["contorno"], (cx - 40, cy - 6, 80, 12), 1)
    s.fill(dourado, (cx - 34, cy + 1, 66, 2))
    for jx in range(cx - 20, cx + 24, 6):  # janelinhas
        s.fill((60, 90, 130), (jx, cy - 3, 3, 2))
    s.fill((60, 90, 130), (cx + 30, cy - 3, 6, 3))   # cabine
    pygame.draw.polygon(s, branco, [(cx - 40, cy), (cx - 32, cy), (cx - 44, cy - 14)])  # cauda
    pygame.draw.polygon(s, COR["contorno"], [(cx - 40, cy), (cx - 32, cy), (cx - 44, cy - 14)], 1)
    s.fill((30, 30, 34), (cx - 14, cy + 6, 3, 3))  # escadinha
    s.fill((30, 30, 34), (cx - 12, cy + 9, 3, 3))


def _terminal_cannes(s, x0, topo, x1, base):
    """Terminal pequeno do aeroporto de Cannes-Mandelieu."""
    corpo = pygame.Rect(x0, topo + 10, x1 - x0, base - topo - 10)
    s.fill((246, 240, 228), corpo)
    s.fill((222, 214, 198), (corpo.x, corpo.bottom - 3, corpo.w, 3))
    pygame.draw.rect(s, COR["contorno"], corpo, 1)
    s.fill((196, 110, 70), (x0 - 3, topo + 6, x1 - x0 + 6, 5))  # telhado de telha
    pygame.draw.rect(s, COR["contorno"], (x0 - 3, topo + 6, x1 - x0 + 6, 5), 1)
    letreiro = pygame.Rect(x0 + 8, topo + 13, x1 - x0 - 16, 7)
    s.fill((30, 60, 120), letreiro)
    _texto(s, "AIRPORT", (255, 255, 255), letreiro.center,
           letreiro.w - 4, 10)
    for jx in range(x0 + 6, x1 - 8, 12):
        s.fill(COR["moldura"], (jx - 1, topo + 22, 9, 7))
        s.fill(COR["vidro"], (jx, topo + 23, 7, 5))


def _palais(s, topo, base):
    """Fachada do Palais des Festivals com a escadaria do tapete vermelho."""
    cx = LARG_P // 2
    x0, x1 = 40, LARG_P - 40
    corpo = pygame.Rect(x0, topo + 6, x1 - x0, base - topo - 6)
    s.fill(CCN["palais"], corpo)
    s.fill(CCN["palais_sombra"], (corpo.x, corpo.bottom - 4, corpo.w, 4))
    pygame.draw.rect(s, COR["contorno"], corpo, 1)
    s.fill((200, 190, 170), (x0 - 4, topo + 2, x1 - x0 + 8, 5))  # marquise
    pygame.draw.rect(s, COR["contorno"], (x0 - 4, topo + 2, x1 - x0 + 8, 5), 1)
    # letreiro
    letreiro = pygame.Rect(cx - 90, topo + 10, 180, 11)
    s.fill((24, 24, 30), letreiro)
    pygame.draw.rect(s, CCN["dourado"], letreiro, 1)
    _texto(s, "PALAIS DES FESTIVALS", CCN["dourado"], letreiro.center, letreiro.w - 8, 12)
    # cartazes de filme dos dois lados
    cores = [(40, 70, 90), (110, 40, 40), (50, 90, 60), (80, 60, 120)]
    xs = [x0 + 14, x0 + 64, x1 - 54, x1 - 104]
    for n, x in enumerate(xs):
        cartaz = pygame.Rect(x, topo + 12, 30, 40)
        s.fill(cores[n], cartaz)
        pygame.draw.rect(s, COR["contorno"], cartaz, 1)
        pygame.draw.circle(s, (232, 190, 140), (cartaz.centerx, cartaz.y + 15), 7)  # rosto
        s.fill(CCN["dourado"], (cartaz.x + 3, cartaz.bottom - 9, cartaz.w - 6, 2))
        s.fill((240, 240, 240), (cartaz.x + 5, cartaz.bottom - 5, cartaz.w - 10, 1))
    # vidraças (só nas pontas) e as faixas da première no meio
    for jx in list(range(x0 + 120, cx - 160, 14)) + list(range(cx + 160, x1 - 125, 14)):
        s.fill(COR["moldura"], (jx - 1, topo + 30, 12, 20))
        s.fill(COR["vidro_escuro"], (jx, topo + 31, 10, 18))
    _faixa_premiere(s, pygame.Rect(cx - 150, topo + 28, 92, 16), "PREMIÈRE")
    _faixa_premiere(s, pygame.Rect(cx + 58, topo + 28, 92, 16), "O AGENTE SECRETO")
    _bandeirinhas(s, x0 - 4, cx - 92, topo + 7)
    _bandeirinhas(s, cx + 94, x1 + 4, topo + 7)
    # escadaria com o tapete vermelho subindo até a porta
    for k in range(6):
        y = base - 4 - k * 4
        s.fill(CCN["degrau"], (cx - 60 + k * 2, y, 120 - k * 4, 4))
        s.fill(CCN["palais_sombra"], (cx - 60 + k * 2, y + 3, 120 - k * 4, 1))
    s.fill(CCN["tapete"], (cx - 45, base - 28, 90, 28))
    for k in range(6):
        s.fill(CCN["tapete_escuro"], (cx - 45, base - 4 - k * 4, 90, 1))
    porta = pygame.Rect(cx - 22, base - 52, 44, 26)
    s.fill(COR["moldura"], porta)
    s.fill((50, 30, 30), porta.inflate(-4, -2).move(0, 1))
    s.fill(CCN["dourado"], (cx - 1, porta.y + 2, 2, porta.h - 2))
    # segurança de terno ao lado da porta
    sx = cx + 36
    s.fill((24, 24, 28), (sx - 5, base - 40, 10, 14))
    pygame.draw.circle(s, (150, 110, 80), (sx, base - 44), 4)
    s.fill((240, 240, 240), (sx - 1, base - 39, 2, 4))
    s.fill((24, 24, 28), (sx - 4, base - 26, 3, 6))
    s.fill((24, 24, 28), (sx + 1, base - 26, 3, 6))


def _sombrinha(s, cx, cy, raio):
    """Sombrinha de frevo aberta (vista de frente): gomos coloridos e cabo."""
    gomos = 8
    for k in range(gomos):  # meia-lua dividida em gomos (de 180° a 360°)
        a0 = math.pi + k * math.pi / gomos
        a1 = math.pi + (k + 1) * math.pi / gomos
        pontos = [(cx, cy)] + [(cx + raio * math.cos(a0 + (a1 - a0) * t / 4),
                                cy + raio * math.sin(a0 + (a1 - a0) * t / 4)) for t in range(5)]
        pygame.draw.polygon(s, CORES_FREVO[k % len(CORES_FREVO)], pontos)
    pygame.draw.arc(s, COR["contorno"], (cx - raio, cy - raio, 2 * raio, 2 * raio),
                    0, math.pi, 1)
    pygame.draw.line(s, COR["contorno"], (cx - raio, cy), (cx + raio, cy))
    s.fill((240, 240, 240), (cx, cy - raio - 2, 1, 2))   # ponteira
    s.fill((240, 240, 240), (cx, cy, 1, max(2, raio // 2)))  # cabo


def _sombrinha_gigante(s, x, yb):
    """Poste com uma sombrinha de frevo gigante em cima (enfeite do tapete)."""
    pygame.draw.ellipse(s, CCN["cafe_escuro"], (x - 4, yb - 2, 9, 3))
    s.fill((90, 90, 96), (x - 1, yb - 44, 3, 44))
    s.fill(CCN["dourado"], (x - 2, yb - 4, 5, 4))
    _sombrinha(s, x, yb - 44, 16)


def _estandarte(s, x, yb):
    """Porta-estandarte de clube de frevo: mastro com o estandarte azul,
    cortinas vermelhas, borda e franja douradas."""
    ouro, azul, vermelho = CCN["dourado"], (30, 40, 120), (200, 30, 40)
    # quem carrega: roupa branca
    s.fill((244, 244, 240), (x - 4, yb - 14, 8, 14))
    s.fill((236, 236, 232), (x - 4, yb - 20, 8, 7))
    pygame.draw.circle(s, (176, 120, 80), (x, yb - 23), 3)
    s.fill((240, 240, 240), (x - 3, yb - 27, 7, 2))          # bonezinho branco
    s.fill((90, 60, 30), (x + 4, yb - 64, 2, 52))            # mastro
    s.fill((176, 120, 80), (x + 3, yb - 18, 4, 2))           # mão no mastro
    topo = yb - 62
    s.fill(ouro, (x - 8, topo - 2, 28, 2))                   # travessa
    pano = pygame.Rect(x - 6, topo, 24, 22)
    s.fill(ouro, pano)
    s.fill(azul, pano.inflate(-4, -4))
    pygame.draw.polygon(s, vermelho, [(pano.x + 2, pano.y + 2), (pano.centerx - 1, pano.y + 2),
                                      (pano.x + 2, pano.y + 12)])  # cortinas
    pygame.draw.polygon(s, vermelho, [(pano.right - 2, pano.y + 2), (pano.centerx + 1, pano.y + 2),
                                      (pano.right - 2, pano.y + 12)])
    pygame.draw.ellipse(s, (240, 236, 220), (pano.centerx - 4, pano.y + 8, 8, 9))  # brasão
    s.fill(vermelho, (pano.centerx - 1, pano.y + 10, 2, 5))
    pygame.draw.polygon(s, ouro, [(pano.x, pano.bottom), (pano.right, pano.bottom),
                                  (pano.centerx, pano.bottom + 7)])  # ponta de baixo
    pygame.draw.polygon(s, azul, [(pano.x + 4, pano.bottom), (pano.right - 4, pano.bottom),
                                  (pano.centerx, pano.bottom + 4)])
    for k in range(pano.x, pano.right + 1, 3):               # franja
        s.fill(ouro, (k, pano.bottom + 1, 1, 2))
    for k in (pano.x - 1, pano.right):                        # borlas vermelhas
        s.fill(vermelho, (k, pano.y + 4, 2, 3))


def _bandeirinhas(s, x0, x1, y):
    """Varal de bandeirinhas nas cores do frevo."""
    pygame.draw.line(s, (90, 90, 96), (x0, y), (x1, y))
    for n, x in enumerate(range(x0 + 2, x1 - 6, 9)):
        cor = CORES_FREVO[n % len(CORES_FREVO)]
        pygame.draw.polygon(s, cor, [(x, y + 1), (x + 7, y + 1), (x + 3, y + 7)])


def _faixa_premiere(s, rect, texto):
    """Faixa pendurada na fachada, com borda nas cores do frevo."""
    s.fill((250, 240, 214), rect)
    for n, x in enumerate(range(rect.x, rect.right, 6)):
        cor = CORES_FREVO[n % len(CORES_FREVO)]
        s.fill(cor, (x, rect.y, min(6, rect.right - x), 2))
        s.fill(cor, (x, rect.bottom - 2, min(6, rect.right - x), 2))
    pygame.draw.rect(s, COR["contorno"], rect, 1)
    _texto(s, texto, (150, 20, 30), (rect.centerx, rect.centery + 1), rect.w - 6, 12)


def _publico(s, x0, x1, yb, rng):
    """Fãs atrás da cordinha dourada (de um lado do tapete)."""
    for x in range(x0 + 6, x1 - 4, 9):
        y = yb - 10 - rng.randrange(0, 6)
        cor = rng.choice(CORES_PUBLICO)
        s.fill(cor, (x - 3, y, 7, 10))
        pygame.draw.circle(s, rng.choice(((232, 190, 140), (190, 140, 100), (140, 96, 66))),
                           (x, y - 3), 3)
        if rng.random() < 0.25:  # celular levantado
            s.fill((20, 20, 24), (x + 2, y - 9, 2, 4))
    # cordinha dourada com pedestais
    s.fill(CCN["dourado"], (x0, yb - 2, x1 - x0, 1))
    for x in (x0, x1 - 2):
        s.fill(CCN["dourado"], (x, yb - 8, 2, 8))


def _fotografo(s, x, yb):
    """Fotógrafo com a câmera, na beira do tapete (só enfeite)."""
    s.fill((40, 40, 46), (x - 4, yb - 14, 8, 12))
    pygame.draw.circle(s, (210, 170, 130), (x, yb - 17), 3)
    s.fill((20, 20, 22), (x - 5, yb - 20, 10, 6))   # câmera
    s.fill((90, 90, 100), (x - 2, yb - 18, 4, 2))
    s.fill((40, 40, 46), (x - 4, yb - 2, 3, 2))
    s.fill((40, 40, 46), (x + 1, yb - 2, 3, 2))


# ---------------------------------------------------------------------------
# Desenhos que se mexem (inimigos, iate e trem)
# ---------------------------------------------------------------------------
def _contornar(s, cor):
    """Pinta um contorno de 1 pixel em volta de tudo o que já foi desenhado."""
    w, h = s.get_size()
    cheio = [[s.get_at((x, y)).a > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not cheio[y][x] and any(
                    0 <= x + dx < w and 0 <= y + dy < h and cheio[y + dy][x + dx]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s.set_at((x, y), cor)


def imagem_patinete():
    """Pessoa de camisa listrada e óculos escuros num patinete elétrico
    (vista de lado, andando para a direita)."""
    s = pygame.Surface((34, 36), pygame.SRCALPHA)
    pele, pele_sombra = (232, 184, 140), (204, 152, 110)
    cabelo, oculos = (92, 56, 30), (20, 20, 26)
    azul, branco = (30, 52, 116), (244, 244, 240)
    jeans, jeans_sombra = (64, 92, 150), (46, 68, 118)
    verde, verde_escuro, metal = (46, 168, 108), (28, 116, 72), (160, 164, 174)
    pneu = (26, 26, 30)

    # --- patinete ---
    pygame.draw.line(s, verde, (27, 30), (24, 9), 2)           # coluna do guidão
    s.fill(verde_escuro, (20, 7, 8, 2))                        # guidão
    s.fill(pneu, (19, 7, 2, 2))                                # manopla
    s.fill(verde, (6, 28, 21, 3))                              # base
    s.fill(verde_escuro, (6, 30, 21, 1))
    s.fill((255, 236, 150), (27, 14, 1, 2))                    # farolzinho
    s.fill(verde_escuro, (3, 27, 4, 2))                        # para-lama de trás
    for cx in (5, 27):                                         # rodas
        pygame.draw.circle(s, pneu, (cx, 31), 3)
        s.fill(metal, (cx - 1, 30, 2, 2))

    # --- pessoa ---
    s.fill(jeans_sombra, (11, 19, 3, 9))                       # perna de trás
    s.fill(jeans, (15, 19, 3, 9))                              # perna da frente
    s.fill(jeans, (11, 19, 7, 2))                              # quadril
    s.fill(branco, (9, 26, 5, 2))                              # tênis
    s.fill(branco, (15, 26, 6, 2))
    s.fill((200, 40, 44), (15, 27, 6, 1))
    s.fill((200, 40, 44), (9, 27, 5, 1))
    for k, y in enumerate(range(10, 19)):                      # camisa listrada
        s.fill(azul if k % 2 == 0 else branco, (10, y, 9, 1))
    s.fill(pele, (13, 8, 3, 2))                                # pescoço
    s.fill(azul, (17, 10, 3, 2))                               # manga
    pygame.draw.line(s, pele, (19, 11), (21, 8), 2)            # braço até o guidão
    s.fill(pele_sombra, (20, 7, 2, 2))                         # mão
    pygame.draw.circle(s, cabelo, (14, 4), 4)                  # cabeça
    s.fill(pele, (14, 3, 4, 5))                                # rosto
    s.fill(pele_sombra, (14, 7, 3, 1))
    s.fill(cabelo, (12, 0, 6, 2))                              # franja
    s.fill(oculos, (15, 3, 3, 2))                              # óculos escuros
    s.fill(oculos, (13, 3, 2, 1))
    s.fill(pele, (18, 5, 1, 1))                                # nariz

    _contornar(s, (28, 24, 32))
    return pygame.transform.scale(s, (68, 72))


def carregar_lambreta(pasta_assets):
    """A lambreta desenhada pelo Lucas (assets/lambreta.png), já virada para a
    direita. Sem o arquivo, usa o patinete desenhado por código."""
    caminho = os.path.join(pasta_assets, "lambreta.png")
    if not os.path.exists(caminho):
        return [imagem_patinete()]
    img = pygame.image.load(caminho).convert_alpha()
    return [pygame.transform.scale(img, (72, 72))]


def caixas_da_limusine(imagem, recuo=3):
    """Duas caixas de batida tiradas do próprio desenho (já no tamanho da tela):
    uma para o TETO (a parte de cima, mais estreita) e outra para a CARROCERIA
    com as rodas (a parte de baixo, mais larga). Assim o vazio em cima do carro
    e os cantos do lado do teto não contam como batida.
    As caixas ficam em relação ao canto de cima/esquerda do desenho."""
    w, h = imagem.get_size()
    linhas = []  # (y, x da esquerda, x da direita) de cada linha desenhada
    for y in range(h):
        xs = [x for x in range(w) if imagem.get_at((x, y)).a > 0]
        if xs and max(xs) - min(xs) + 1 >= w * 0.15:  # ignora antena e pontinhos
            linhas.append((y, min(xs), max(xs)))
    if not linhas:
        return []
    mais_larga = max(x1 - x0 for _, x0, x1 in linhas)
    # o teto termina na primeira linha que já tem quase a largura toda do carro
    corte = next(k for k, (_, x0, x1) in enumerate(linhas)
                 if x1 - x0 >= mais_larga * 0.75)

    def caixa(parte):
        x0 = min(l[1] for l in parte)
        x1 = max(l[2] for l in parte)
        y0, y1 = parte[0][0], parte[-1][0]
        return pygame.Rect(x0 + recuo, y0 + recuo,
                           max(1, x1 - x0 + 1 - 2 * recuo), max(1, y1 - y0 + 1 - 2 * recuo))

    caixas = []
    if corte > 0:
        caixas.append(caixa(linhas[:corte]))   # teto
    caixas.append(caixa(linhas[corte:]))       # carroceria e rodas
    return caixas


def carregar_limusines(pasta_assets):
    """As limusines desenhadas pelo Lucas (assets/limu_1.png, limu_2.png...).
    Os desenhos estão virados para a ESQUERDA, e o jogo espera tudo virado
    para a direita (como os carros), então aqui eles são espelhados.
    Sem os arquivos, usa a limusine desenhada por código."""
    nomes = sorted(n for n in os.listdir(pasta_assets)
                   if n.startswith("limu_") and n.endswith(".png"))
    if not nomes:
        return [imagem_limusine()]
    limusines = []
    for nome in nomes:
        img = pygame.image.load(os.path.join(pasta_assets, nome)).convert_alpha()
        img = pygame.transform.scale(img, (230, 72))
        limusines.append(pygame.transform.flip(img, True, False))
    return limusines


def imagem_limusine():
    """Limusine preta, bem comprida (anda para a direita)."""
    s = pygame.Surface((110, 30), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (30, 30, 34), (2, 24, 106, 6))       # sombra
    corpo = pygame.Rect(2, 8, 104, 18)
    pygame.draw.rect(s, (22, 22, 26), corpo, border_radius=5)
    pygame.draw.rect(s, (60, 60, 70), corpo, 1, border_radius=5)
    s.fill((48, 48, 56), (6, 9, 96, 2))                         # brilho
    for x in range(16, 84, 14):                                  # vidros escuros
        s.fill((70, 80, 96), (x, 12, 10, 6))
    s.fill((90, 110, 130), (88, 11, 8, 8))                      # para-brisa
    s.fill((255, 236, 150), (103, 12, 3, 3))                    # farol
    s.fill((200, 30, 30), (2, 12, 2, 3))                        # lanterna
    for x in (20, 86):
        pygame.draw.circle(s, (12, 12, 14), (x, 26), 4)
        pygame.draw.circle(s, (150, 150, 156), (x, 26), 1)
    return pygame.transform.scale(s, (230, 62))


def _iate(s, x, cy, comp, cor):
    """Iate branco visto de cima, com a proa para a direita (pixels de desenho).
    O casco ocupa quase a faixa toda (CASCO_METADE para cima e para baixo do meio),
    para a Perna sempre parecer pisando no barco e não na água."""
    h = CASCO_METADE
    proa = 18
    casco = [(x + 2, cy - h), (x + comp - proa, cy - h), (x + comp - 1, cy),
             (x + comp - proa, cy + h), (x + 2, cy + h), (x, cy + h - 3), (x, cy - h + 3)]
    pygame.draw.polygon(s, (248, 248, 250), casco)
    s.fill((226, 228, 234), (x + 2, cy + h - 4, comp - proa, 3))     # sombra do casco
    s.fill(cor, (x + 2, cy + h - 6, comp - proa - 2, 2))             # faixa colorida
    pygame.draw.polygon(s, (110, 120, 132), casco, 1)
    deck = pygame.Rect(x + 4, cy - h + 4, comp - proa - 6, 2 * h - 11)
    s.fill((214, 190, 150), deck)                                     # deck de madeira
    for k in range(deck.y + 3, deck.bottom, 3):
        s.fill((196, 170, 130), (deck.x, k, deck.w, 1))
    cabine = pygame.Rect(x + comp // 3, cy - h + 6, comp // 3, 2 * h - 15)
    s.fill((236, 236, 240), cabine)
    pygame.draw.rect(s, (110, 120, 132), cabine, 1)
    s.fill((50, 70, 96), (cabine.right - 7, cabine.y + 2, 5, cabine.h - 4))  # vidro
    s.fill((200, 200, 206), (x + comp - proa, cy - 1, 8, 2))          # corrimão na proa
    for k in range(3):                                                # espuma na popa
        s.fill((236, 248, 252), (x - 4 - k * 3, cy - h + 4 + k * 8, 3, 2))


def imagem_trem(comprimento):
    """Trem regional azul e branco com vários vagões (anda para a direita)."""
    w = comprimento // PIXEL
    s = pygame.Surface((w, FAIXA_P), pygame.SRCALPHA)
    vagao = 100
    for x0 in range(0, w, vagao):
        x1 = min(x0 + vagao - 3, w)
        corpo = pygame.Rect(x0, 5, x1 - x0, 26)
        s.fill((236, 238, 242), corpo)
        s.fill((30, 70, 150), (corpo.x, corpo.y + 15, corpo.w, 6))
        s.fill((200, 30, 40), (corpo.x, corpo.y + 21, corpo.w, 2))
        for jx in range(x0 + 6, x1 - 8, 12):
            s.fill((60, 80, 110), (jx, corpo.y + 4, 8, 8))
        pygame.draw.rect(s, COR["contorno"], corpo, 1)
    frente = pygame.Rect(w - 12, 5, 12, 26)  # nariz da locomotiva
    pygame.draw.rect(s, (30, 70, 150), frente, border_radius=5)
    s.fill((255, 236, 150), (w - 3, 10, 2, 3))
    s.fill((255, 236, 150), (w - 3, 23, 2, 3))
    return pygame.transform.scale(s, (comprimento, ALTURA_FAIXA))


# ---------------------------------------------------------------------------
class MapaCannes(Mapa):
    """A fase 3: mesma classe Mapa das outras fases, com as faixas de Cannes."""

    # ---------- interface usada pelo AgenteCIncreto.py ----------
    def faixas_inimigos(self):
        """Igual ao mapa.py, mas com os inimigos desta fase (INIMIGOS_CANNES)."""
        resultado = []
        for i, faixa in enumerate(self.faixas):
            if faixa.tipo in mapa.INIMIGO_DA_FAIXA:
                velocidade, intervalo = self.velocidades[faixa.tipo]
                tipo_inimigo = INIMIGOS_CANNES.get(faixa.tipo,
                                                   mapa.INIMIGO_DA_FAIXA[faixa.tipo])
                resultado.append((faixa.rect.centery, self.direcoes[i],
                                  velocidade, intervalo, tipo_inimigo))
        return resultado

    def criar_canal(self):
        """Os iates do porto (o AgenteCIncreto.py trata como os troncos da fase 2)."""
        return Porto([f.rect for f in self.faixas if f.tipo == "porto"], PORTOS)

    def criar_perigos(self):
        """Trem e frevo (o AgenteCIncreto.py atualiza e desenha os dois)."""
        trilhos = [f.rect for f in self.faixas if f.tipo == "trilho"]
        perigos = [Trilho(trilhos, self._sinais)]
        if self._passistas:
            perigos.append(Frevo(self._passistas))  # só enfeite: não machuca
        return perigos

    def pode_entrar(self, mochila):
        """O segurança do Palais só deixa entrar de smoking."""
        return mochila.tem("smoking")

    def dica_entrada(self, mochila):
        """O que o segurança fala quando a Perna chega sem o smoking."""
        return "Segurança: aqui só entra de smoking!"

    # ---------- montagem do cenário ----------
    def _planejar_cenario(self, rng):
        self._sinais = []       # (x, y) na tela da luz de cada sinal do trem
        self._passistas = []    # (x, y do pé) na tela de cada passista de frevo
        super()._planejar_cenario(rng)  # calçadas e grama iguais às outras fases
        for tipo, ini, fim in self._grupos():
            if tipo == "palais":
                self._planejar_palais(ini, fim, rng)
            elif tipo == "aeroporto_cannes":
                self._planejar_aeroporto(ini, fim)
            for i in range(ini, fim + 1):
                yb = (i + 1) * FAIXA_P
                if tipo == "canteiro":
                    self._planejar_canteiro(i, rng)
                elif tipo == "cafes":
                    self._planejar_cafes(i, rng)
                elif tipo == "cais":
                    for x in range(40, LARG_P, 110):
                        perto_agua = "porto" in (self._vizinho(i - 1), self._vizinho(i + 1))
                        if perto_agua:
                            y = yb - 4 if self._vizinho(i + 1) == "porto" else i * FAIXA_P + 10
                            self._add(y, _cabeco, x, y, hitbox=(x - 4, y - 5, 8, 5))
                elif tipo == "trilho":
                    x = LARG_P - 14
                    self._add(yb - 4, _sinal_trem, x, yb - 4, hitbox=(x - 2, yb - 6, 5, 4))
                    self._sinais.append((x * PIXEL, (yb - 31) * PIXEL))

    def _planejar_calcada(self, i, rng):
        """Calçada encostada na Rue d'Antibes ganha toldos de lojas na beirada."""
        super()._planejar_calcada(i, rng)
        if self._vizinho(i - 1) == "rue_antibes" or self._vizinho(i + 1) == "rue_antibes":
            for x0 in range(0, LARG_P - 60, 160):
                self._add(i * FAIXA_P, _toldo_loja, x0 + 10, x0 + 60, i * FAIXA_P + 1,
                          rng.choice(((200, 30, 40), (30, 70, 150), (40, 120, 70))))

    def _planejar_canteiro(self, i, rng):
        """Palmeiras e bandeiras do festival no meio da Croisette."""
        yb = (i + 1) * FAIXA_P - 4
        x = rng.randrange(20, 50)
        n = 0
        while x < LARG_P - 20:
            if n % 3 == 2:
                cor = ((200, 30, 40), (222, 176, 40), (30, 70, 150))[n % 3]
                self._add(yb, _mastro, x, yb, cor, hitbox=(x - 1, yb - 3, 4, 3))
            else:
                inclina = rng.choice((-1, 1)) * rng.randint(2, 5)
                self._add(yb, _palmeira, x, yb, inclina, hitbox=(x - 3, yb - 5, 6, 5))
            x += rng.randrange(70, 120)
            n += 1

    def _planejar_cafes(self, i, rng):
        """Mesinhas dos cafés: bloqueiam, mas sempre sobra caminho entre elas."""
        yb = (i + 1) * FAIXA_P - 5
        x = rng.randrange(30, 60)
        while x < LARG_P - 30:
            if abs(x - LARG_P // 2) > 40:  # o meio fica livre (o smoking fica ali)
                self._add(yb, _mesa_cafe, x, yb, rng.choice(CORES_GUARDA_SOL),
                          hitbox=(x - 14, yb - 10, 28, 10))
            x += rng.randrange(64, 84)  # passagens apertadas, como os becos da fase 2

    def _planejar_aeroporto(self, ini, fim):
        """Terminal (faixa de cima) e o jatinho na pista (faixa de baixo)."""
        topo, base = ini * FAIXA_P, (fim + 1) * FAIXA_P
        x0, x1 = 20, 230
        self._add(base, _terminal_cannes, x0, topo + 2, x1, topo + FAIXA_P,
                  hitbox=(x0, topo + 10, x1 - x0, FAIXA_P - 10))
        cx = LARG_P - 140
        self._add(base, _jatinho, cx, base - FAIXA_P // 2,
                  hitbox=(cx - 40, base - FAIXA_P // 2 - 6, 80, 12))
        for x in (260, 300, LARG_P - 30):
            self._add(topo + FAIXA_P - 3, _palmeira, x, topo + FAIXA_P - 3, 3,
                      hitbox=(x - 3, topo + FAIXA_P - 8, 6, 5))

    def _planejar_palais(self, ini, fim, rng):
        """As faixas de cima são o prédio; a de baixo é o tapete com fãs e paparazzi."""
        cx = LARG_P // 2
        topo, base = ini * FAIXA_P, fim * FAIXA_P  # o prédio vai até a faixa do tapete
        self._add(base, _palais, topo, base)
        # a faixa de baixo do prédio bloqueia tudo, menos a porta
        y = (fim - 1) * ALTURA_FAIXA
        self.obstaculos.append(pygame.Rect(0, y, (cx - 22) * PIXEL, ALTURA_FAIXA))
        self.obstaculos.append(pygame.Rect((cx + 22) * PIXEL, y,
                                           (LARG_P - cx - 22) * PIXEL, ALTURA_FAIXA))
        # tapete: fãs dos dois lados, depois os passistas de frevo (desenhados
        # pela classe Frevo) e as sombrinhas gigantes; paparazzi na beira do tapete.
        # Tudo isso bloqueia: a Perna passa pelo tapete.
        yb = (fim + 1) * FAIXA_P - 4
        for a, b in ((0, cx - 202), (cx + 172, LARG_P)):
            self._add(yb, _publico, a, b, yb, rng)
        for a, b in ((0, cx - 66), (cx + 66, LARG_P)):
            self.obstaculos.append(pygame.Rect(a * PIXEL, (yb - 22) * PIXEL,
                                               (b - a) * PIXEL, 22 * PIXEL))
        self._add(yb, _estandarte, cx - 186, yb)
        self._add(yb, _sombrinha_gigante, cx - 130, yb)
        # (tipo, x, y do pé) na tela: passistas e a orquestra de frevo
        self._passistas = [("passista", (cx - 92) * PIXEL, yb * PIXEL),
                           ("passista_vestido", (cx + 92) * PIXEL, yb * PIXEL),
                           ("trompete", (cx + 128) * PIXEL, yb * PIXEL),
                           ("caixa", (cx + 154) * PIXEL, yb * PIXEL)]
        for x in (cx - 58, cx + 58):
            self._add(yb, _fotografo, x, yb, hitbox=(x - 5, yb - 6, 10, 6))

    # ---------- coletáveis ----------
    def posicoes_coletaveis(self):
        """Moedas e bolos espalhados; o SMOKING fica no meio dos cafés."""
        rng = random.Random(SEMENTE + 3)
        livres = [i for i, t in enumerate(self.tipos) if t in FAIXAS_DE_ITEM]
        posicoes = []
        cafes = [i for i, t in enumerate(self.tipos) if t == "cafes"]
        if cafes:
            posicoes.append(("smoking", LARGURA // 2, self.faixas[cafes[0]].rect.centery))
        for tipo, quantidade in self.itens.items():
            if tipo == "smoking":
                continue
            for _ in range(quantidade):
                for _ in range(300):
                    i = rng.choice(livres)
                    x = rng.randrange(90, LARGURA - 90)
                    y = self.faixas[i].rect.centery
                    area = pygame.Rect(0, 0, TAMANHO_ITEM + 60, TAMANHO_ITEM + 20)
                    area.center = (x, y)
                    perto_de_outro = any(abs(x - ox) < 120 and abs(y - oy) < ALTURA_FAIXA
                                         for _, ox, oy in posicoes)
                    if not self.bloqueia(area) and not perto_de_outro:
                        posicoes.append((tipo, x, y))
                        break
        return posicoes

    # ---------- desenho ----------
    def _renderizar(self):
        rng = random.Random(SEMENTE + 1)
        s = pygame.Surface((LARG_P, len(self.tipos) * FAIXA_P))
        for i, tipo in enumerate(self.tipos):
            r = pygame.Rect(0, i * FAIXA_P, LARG_P, FAIXA_P)
            acima, abaixo = self._vizinho(i - 1), self._vizinho(i + 1)
            if tipo in ("grama", "canteiro"):
                _base_grama(s, r, rng)
            elif tipo == "calcada":
                _base_calcada(s, r, rng, _pista(acima), _pista(abaixo))
            elif tipo in ("rua", "croisette"):
                _base_rua(s, r, rng, acima != tipo, abaixo != tipo, acima == tipo)
            elif tipo == "faixa_onibus":  # faixa azul da fase 2, escrito "BUS"
                _base_faixa_bus(s, r, rng, not _pista(acima), not _pista(abaixo))
            elif tipo == "rue_antibes":
                _base_rue_antibes(s, r, rng, self.direcoes[i], acima != tipo, abaixo != tipo)
            elif tipo == "aeroporto_cannes":
                if abaixo == "aeroporto_cannes":
                    _base_patio(s, r, rng)
                else:
                    _base_pista_aviao(s, r, rng)
            elif tipo == "cais":
                _base_cais(s, r, rng, acima != "porto", abaixo != "porto")
            elif tipo == "porto":
                _base_porto(s, r, rng, acima != "porto", abaixo != "porto")
            elif tipo == "cafes":
                _base_cafes(s, r, rng)
            elif tipo == "trilho":
                _base_trilho(s, r, rng)
            elif tipo == "palais":
                if abaixo == "palais":  # atrás do prédio: só a calçada clara
                    s.fill(CCN["palais_sombra"], r)
                    _ruido(s, r, (CCN["palais"], CCN["cafe_escuro"]), 0.06, rng)
                else:                   # a faixa de baixo é a do tapete
                    _base_tapete(s, r, rng)
        for _, funcao, args in sorted(self._enfeites, key=lambda e: e[0]):
            funcao(s, *args)
        imagem = pygame.transform.scale(s, (LARGURA, len(self.tipos) * ALTURA_FAIXA))
        for faixa in self.faixas:  # imagens prontas substituem o desenho
            if faixa.imagem:
                imagem.blit(faixa.imagem, faixa.rect)
        return imagem


# ---------------------------------------------------------------------------
# IATES DO PORTO
# ---------------------------------------------------------------------------
class Porto(Canal):
    """Os iates funcionam igualzinho aos troncos do Canal da fase 2:
    em cima do iate a Perna anda junto; na água, perde uma vida.
    Só muda o desenho, e a proa aponta para o lado em que o iate anda."""

    CORES_FAIXA = [(30, 70, 150), (200, 30, 40), (222, 176, 40), (40, 120, 70)]
    # a água vai até a beira da faixa: o concreto fica nas faixas de cais
    MURO = 0

    def __init__(self, faixas, configuracoes):
        if self.desenho_barco() is not None:
            # com o desenho do Lucas, todos os iates têm o mesmo tamanho
            # (esticar um desenho de lado deixaria ele torto)
            largura = self.largura_barco()
            configuracoes = [{**c, "tronco": (largura, largura + 1)} for c in configuracoes]
        super().__init__(faixas, configuracoes)
        for n, t in self.troncos:
            if self.velocidade[n] < 0:
                t.imagem = pygame.transform.flip(t.imagem, True, False)
        self.quadro = 0               # conta os quadros
        self.ultimo_iate = None       # faixa do último iate em que a Perna pisou
        self.quadro_no_iate = -999    # quando ela estava com o pé no casco
        self.quadro_na_agua = -999    # último quadro em que ela estava na água
        self.entrou_na_agua = -999    # quando ela saiu do cais e entrou na água

    def atualizar(self):
        super().atualizar()
        self.quadro += 1

    @staticmethod
    def casco(t):
        """Só a parte do iate em que dá para pisar (sem a ponta da proa)."""
        altura = 2 * CASCO_METADE * PIXEL
        return pygame.Rect(t.rect.x + 6, t.rect.centery - altura // 2,
                           t.rect.w - 22, altura)

    def tronco_embaixo(self, hitbox):
        """Diferente dos troncos da fase 2: além do pé inteiro estar em cima do
        iate na horizontal, o pé precisa estar em cima do casco na vertical
        (e não na água que sobra em cima e embaixo do barco).
        Só é chamado quando a Perna está na água."""
        if self.quadro - self.quadro_na_agua > 1:   # acabou de sair do cais
            self.entrou_na_agua = self.quadro
        self.quadro_na_agua = self.quadro
        sola = hitbox.bottom - 4
        for n, t in self.troncos:
            c = self.casco(t)
            if (c.left <= hitbox.left and hitbox.right <= c.right
                    and c.top <= sola and hitbox.centery <= c.bottom):
                self.ultimo_iate, self.quadro_no_iate = n, self.quadro
                return self.passo.get(n, 0)
        # um instantinho fora do casco: está pulando de um iate para o outro
        if self.ultimo_iate is not None and self.quadro - self.quadro_no_iate <= TOLERANCIA_PULO:
            return self.passo.get(self.ultimo_iate, 0)
        # acabou de pular do cais: dá o mesmo instantinho para chegar no iate
        if self.quadro - self.entrou_na_agua <= TOLERANCIA_PULO:
            return 0
        return None

    # iate desenhado pelo Lucas (assets/iate.png ou lancha.png, virado para a direita)
    ARQUIVOS_BARCO = ("iate.png", "lancha.png")
    ALTURA_BARCO = 64      # altura do desenho na tela (a faixa tem 72)
    _desenho = None

    @classmethod
    def desenho_barco(cls):
        """O desenho do Lucas sem a margem transparente (None se não existir)."""
        if cls._desenho is None:
            pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
            for nome in cls.ARQUIVOS_BARCO:
                caminho = os.path.join(pasta, nome)
                if os.path.exists(caminho):
                    img = pygame.image.load(caminho).convert_alpha()
                    cls._desenho = img.subsurface(img.get_bounding_rect()).copy()
                    break
            else:
                cls._desenho = False
        return cls._desenho or None

    @classmethod
    def largura_barco(cls):
        d = cls.desenho_barco()
        return round(cls.ALTURA_BARCO * d.get_width() / d.get_height())

    @staticmethod
    def _imagem_tronco(comp):
        desenho = Porto.desenho_barco()
        if desenho is not None:
            img = pygame.transform.scale(desenho, (comp, Porto.ALTURA_BARCO))
            faixa = pygame.Surface((comp, ALTURA_FAIXA), pygame.SRCALPHA)
            faixa.blit(img, (0, (ALTURA_FAIXA - Porto.ALTURA_BARCO) // 2))
            return faixa
        desenho = pygame.Surface((comp // PIXEL, FAIXA_P), pygame.SRCALPHA)
        cor = Porto.CORES_FAIXA[comp % len(Porto.CORES_FAIXA)]
        _iate(desenho, 0, FAIXA_P // 2, comp // PIXEL, cor)
        return pygame.transform.scale(desenho, (comp, ALTURA_FAIXA))


# ---------------------------------------------------------------------------
# TREM
# ---------------------------------------------------------------------------
class Trilho:
    """O trem de cada faixa de trilho. O sinal pisca vermelho antes de ele passar.

    Interface de "perigo" usada pelo AgenteCIncreto.py:
    - atualizar(): anda um quadro
    - atingiu(hitbox): True se o trem pegou a Perna (perde vida)
    - desenhar(tela, camera_y)
    """
    COMPRIMENTO = 900

    def __init__(self, faixas, sinais):
        rng = random.Random(SEMENTE + 6)
        self.rng = rng
        self.imagem = imagem_trem(self.COMPRIMENTO)
        self.trens = []
        for k, faixa in enumerate(faixas):
            direcao = 1 if k % 2 == 0 else -1
            imagem = self.imagem if direcao > 0 else pygame.transform.flip(self.imagem, True, False)
            self.trens.append({"faixa": faixa, "direcao": direcao, "imagem": imagem,
                               "estado": "esperando", "quadros": rng.randint(*TREM_ESPERA),
                               "rect": imagem.get_rect(centery=faixa.centery),
                               "sinal": sinais[k] if k < len(sinais) else None})

    def atualizar(self):
        for t in self.trens:
            if t["estado"] == "passando":
                t["rect"].x += t["direcao"] * TREM_VELOCIDADE
                if t["rect"].right < 0 or t["rect"].left > LARGURA:
                    t["estado"], t["quadros"] = "esperando", self.rng.randint(*TREM_ESPERA)
                continue
            t["quadros"] -= 1
            if t["quadros"] > 0:
                continue
            if t["estado"] == "esperando":
                t["estado"], t["quadros"] = "aviso", TREM_AVISO
            else:  # o aviso acabou: lá vem o trem
                t["estado"] = "passando"
                t["rect"].x = -self.COMPRIMENTO if t["direcao"] > 0 else LARGURA

    def atingiu(self, hitbox):
        return any(t["estado"] == "passando" and t["rect"].inflate(-20, -14).colliderect(hitbox)
                   for t in self.trens)

    def desenhar(self, tela, camera_y):
        for t in self.trens:
            if t["estado"] == "passando":
                tela.blit(t["imagem"], t["rect"].move(0, -camera_y))
            if t["sinal"] and t["estado"] == "aviso" and (t["quadros"] // 8) % 2 == 0:
                x, y = t["sinal"]
                pygame.draw.circle(tela, (255, 60, 50), (x, y - camera_y), 7)
                pygame.draw.circle(tela, (255, 200, 180), (x, y - camera_y), 3)

# ---------------------------------------------------------------------------
# PASSISTAS DE FREVO (enfeite animado na frente do Palais)
# ---------------------------------------------------------------------------
def _contorno_px(s, cor=(28, 24, 32)):
    w, h = s.get_size()
    cheio = [[s.get_at((x, y)).a > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not cheio[y][x] and any(0 <= x + dx < w and 0 <= y + dy < h and cheio[y + dy][x + dx]
                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s.set_at((x, y), cor)


AZUL_LISTRA, BRANCO_ROUPA, PELE_FREVO = (28, 36, 70), (244, 244, 240), (176, 120, 80)


def _listrado(s, rect):
    """Pano listrado azul-marinho e branco (camisa ou vestido)."""
    for k, y in enumerate(range(rect.y, rect.bottom)):
        s.fill(AZUL_LISTRA if k % 2 == 0 else BRANCO_ROUPA, (rect.x, y, rect.w, 1))


def _quadro_frevo(tipo, quadro):
    """Um quadro da animação (pixels de desenho, 24 x 34).
    passista: 0 = agachado com as pernas abertas, 1 = pulando com a sombrinha no alto.
    trompete/caixa: 0 e 1 alternam o instrumento."""
    s = pygame.Surface((24, 34), pygame.SRCALPHA)
    if tipo in ("passista", "passista_vestido"):
        pulo = 3 if quadro == 1 else 0
        y0 = 12 - pulo
        perna = BRANCO_ROUPA if tipo == "passista" else PELE_FREVO
        if quadro == 0:  # tesoura: pernas abertas e dobradas
            pygame.draw.line(s, perna, (11, y0 + 11), (5, y0 + 16), 3)
            pygame.draw.line(s, perna, (5, y0 + 16), (6, y0 + 20), 3)
            pygame.draw.line(s, perna, (13, y0 + 11), (19, y0 + 16), 3)
            pygame.draw.line(s, perna, (19, y0 + 16), (18, y0 + 20), 3)
            pes = ((4, y0 + 20, 4, 2), (17, y0 + 20, 4, 2))
        else:            # pulando: uma perna esticada para o lado
            pygame.draw.line(s, perna, (11, y0 + 11), (9, y0 + 20), 3)
            pygame.draw.line(s, perna, (13, y0 + 11), (21, y0 + 14), 3)
            pes = ((8, y0 + 20, 4, 2), (20, y0 + 13, 3, 3))
        for pe in pes:
            s.fill((60, 40, 30) if tipo == "passista" else (240, 240, 240), pe)
        if tipo == "passista":   # camisa listrada, calça branca e chapéu
            _listrado(s, pygame.Rect(9, y0 + 2, 7, 9))
            s.fill(BRANCO_ROUPA, (9, y0 + 10, 7, 2))
        else:                    # vestido listrado com saia rodada e lenço branco
            _listrado(s, pygame.Rect(9, y0 + 2, 7, 7))
            pygame.draw.polygon(s, AZUL_LISTRA, [(9, y0 + 8), (16, y0 + 8), (19, y0 + 15), (6, y0 + 15)])
            for x in range(7, 19, 2):
                s.fill(BRANCO_ROUPA, (x, y0 + 9, 1, 6))
        pygame.draw.circle(s, PELE_FREVO, (12, y0 - 1), 3)
        if tipo == "passista":
            s.fill((70, 70, 80), (8, y0 - 4, 9, 1))              # aba do chapéu
            s.fill((70, 70, 80), (10, y0 - 6, 5, 2))
        else:
            s.fill(BRANCO_ROUPA, (9, y0 - 4, 7, 2))             # lenço
        mao = (19, y0 - 4) if quadro == 1 else (20, y0 + 3)
        pygame.draw.line(s, PELE_FREVO, (15, y0 + 3), mao, 2)
        pygame.draw.line(s, PELE_FREVO, (9, y0 + 3), (4, y0 + 6 - pulo * 2), 2)
        _sombrinha(s, mao[0], mao[1] - 3, 7)
    else:  # músicos da orquestra: calça branca e camisa listrada, parados no lugar
        y0 = 12
        s.fill(BRANCO_ROUPA, (10, y0 + 10, 2, 10))
        s.fill(BRANCO_ROUPA, (13, y0 + 10, 2, 10))
        s.fill((60, 40, 30), (9, y0 + 20, 3, 2))
        s.fill((60, 40, 30), (13, y0 + 20, 3, 2))
        _listrado(s, pygame.Rect(9, y0 + 1, 7, 10))
        pygame.draw.circle(s, PELE_FREVO, (12, y0 - 2), 3)
        s.fill(BRANCO_ROUPA, (9, y0 - 5, 7, 2))                  # boné branco
        if tipo == "trompete":  # trompete dourado, sobe e desce no ritmo
            y = y0 - (2 if quadro else 0)
            pygame.draw.line(s, PELE_FREVO, (14, y0 + 3), (17, y + 1), 2)
            s.fill(CCN["dourado"], (14, y - 1, 7, 2))
            pygame.draw.polygon(s, CCN["dourado"], [(20, y - 3), (23, y - 5), (23, y + 3), (20, y + 1)])
            s.fill((255, 240, 160), (16, y - 1, 1, 1))
        else:                   # caixa pendurada, baquetas alternando
            caixa = pygame.Rect(12, y0 + 8, 10, 6)
            s.fill((230, 230, 236), caixa)
            s.fill((200, 30, 40), (caixa.x, caixa.y + 2, caixa.w, 2))
            for k, (dx, cima) in enumerate(((15, quadro == 0), (19, quadro == 1))):
                ponta = (dx, caixa.y - (5 if cima else 1))
                pygame.draw.line(s, PELE_FREVO, (14, y0 + 4), (dx - 1, caixa.y - 2), 2)
                pygame.draw.line(s, (120, 80, 40), (dx - 1, caixa.y - 2), ponta, 1)
    _contorno_px(s)
    return pygame.transform.scale(s, (48, 68))


class Frevo:
    """Passistas e orquestra de frevo na frente do Palais (première de
    O Agente Secreto). É só enfeite: usa a mesma interface dos perigos,
    mas nunca machuca."""
    QUADROS_POR_PASSO = 14

    def __init__(self, posicoes):
        self.posicoes = posicoes  # (tipo, x, y do pé) na tela
        self.quadro = 0
        tipos = {tipo for tipo, _, _ in posicoes}
        self.animacao = {tipo: [_quadro_frevo(tipo, q) for q in (0, 1)] for tipo in tipos}

    def atualizar(self):
        self.quadro += 1

    def atingiu(self, hitbox):
        return False

    def desenhar(self, tela, camera_y):
        for n, (tipo, x, yb) in enumerate(self.posicoes):
            ritmo = self.QUADROS_POR_PASSO if tipo.startswith("passista") else 8
            q = (self.quadro // ritmo + n) % 2   # cada um num tempo
            img = self.animacao[tipo][q]
            if x > LARGURA // 2 and tipo.startswith("passista"):
                img = pygame.transform.flip(img, True, False)  # dançando de frente um pro outro
            tela.blit(img, img.get_rect(midbottom=(x, yb - camera_y + 4)))


def desenhar_smoking(tela, rect_perna, olhando):
    """Paletó preto, camisa branca e gravata-borboleta em cima da Perna
    (rect_perna é o rect de 60x60 da Perna, já com a câmera)."""
    def x(px):  # o sprite espelha quando a Perna olha para a esquerda
        return rect_perna.x + (px if olhando == "direita" else rect_perna.w - px)
    y = rect_perna.y
    esquerda, direita = sorted((x(20), x(42)))
    pygame.draw.rect(tela, (22, 22, 26), (esquerda, y + 8, direita - esquerda, 12))
    meio = x(31)
    pygame.draw.polygon(tela, (245, 245, 245), [(meio - 5, y + 8), (meio + 5, y + 8), (meio, y + 19)])
    pygame.draw.polygon(tela, (22, 22, 26), [(meio, y + 11), (meio - 6, y + 8), (meio - 6, y + 14)])
    pygame.draw.polygon(tela, (22, 22, 26), [(meio, y + 11), (meio + 6, y + 8), (meio + 6, y + 14)])
    pygame.draw.circle(tela, (90, 90, 96), (meio, y + 11), 1)


# ---------------------------------------------------------------------------
# Fase 3 - de CIMA (Palais, chegada) para BAIXO (aeroporto)
LAYOUT_CANNES = [
    "S", "S",                 # 0-1   Palais des Festivals: première de O Agente Secreto
    "S",                      # 2     tapete vermelho: fãs, paparazzi e passistas de frevo
    "C",                      # 3
    "L", "L",                 # 4-5   Bd. de la Croisette (limusines)
    "Y",                      # 6     canteiro com palmeiras e bandeiras
    "L", "L",                 # 7-8   Croisette (o outro lado)
    "C",                      # 9     calçada com toldos das lojas
    "N", "N",                 # 10-11 Rue d'Antibes (lambretas)
    "W",                      # 12    cais
    "V", "V",                 # 13-14 marina (iates): o segundo trecho de água
    "W",                      # 15    cais
    "T",                      # 16    trilho do trem
    "C",                      # 17
    "T",                      # 18    segundo trilho (o trem vem do outro lado)
    "D",                      # 19    cafés (o SMOKING está aqui)
    "W",                      # 20    cais
    "V", "V", "V",            # 21-23 Vieux Port (iates)
    "W",                      # 24    cais
    "C",                      # 25    calçada com toldos das lojas
    "N", "N",                 # 26-27 outra rua de compras (lambretas)
    "C",                      # 28
    "R", "R", "R",            # 29-31 avenida (limusines)
    "C",                      # 32
    "J", "J",                 # 33-34 aeroporto de Cannes: a Perna desce do jatinho
]
# 35 faixas, o mesmo tamanho da fase 2
# A fase mais difícil: mais rápido e mais frequente que a fase 2
# (fase 2: rua 4 e 950 ms, ciclovia 3 e 1150 ms, ônibus 3 e 2400 ms)
VELOCIDADES_CANNES = {
    "rua": (4, 1300),          # (velocidade, intervalo entre limusines em ms)
                               # avenida do aeroporto: começo mais tranquilo
    "croisette": (5, 1200),    # limusines na Croisette: mais espaçadas que antes
    "rue_antibes": (4, 850),
    "faixa_onibus": (3, 2000),
}
ITENS_CANNES = {"moeda": 12, "bolo": 3, "smoking": 1}


def fase_cannes():
    """Fase 3: Cannes, do aeroporto ao tapete vermelho do Palais des Festivals."""
    return MapaCannes("Cannes", LAYOUT_CANNES, VELOCIDADES_CANNES,
                      itens=ITENS_CANNES)
