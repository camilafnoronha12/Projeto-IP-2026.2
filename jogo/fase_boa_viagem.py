"""
fase_boa_viagem.py - Fase 2 do Agente CIncreto: Boa Viagem à noite,
da parada de ônibus da orla até o Aeroporto do Recife

A Perna desce do ônibus numa parada da orla (embaixo), atravessa a
faixa de ônibus, passa pelo calçadão, pela ciclovia (bicicletas) e pela
Av. Boa Viagem (carros), entra no bairro entre os prédios altos, atravessa o Canal de
Setúbal pulando nos TRONCOS (cair na água tira uma vida), passa pela
Av. Domingos Ferreira e pela Av. Mascarenhas de Morais e entra no
aeroporto (em cima).

Usa a MESMA estrutura do mapa.py (classe Mapa, faixas de 72 px, desenho
em "pixels grandes" 2x2), então vidas, mochila, coletáveis, sons e a
Perna funcionam do mesmo jeito da fase 1.

A NOITE: o mapa é desenhado de dia e, a cada quadro, o desenhar_noite()
escurece a tela toda (inclusive carros e ônibus) e soma por cima as luzes
dos postes, das janelas, da parada e do aeroporto.

Os TRONCOS do canal ficam na classe Canal, no fim deste arquivo.
"""

import os
import random
import pygame

import mapa
from mapa import (Mapa, LARG_P, FAIXA_P, PIXEL, SEMENTE, TAMANHO_ITEM,
                  ALTURA_FAIXA, LARGURA, COR, _ruido, _texto,
                  _base_grama, _base_calcada, _base_rua, _base_ciclovia,
                  _coqueiro, _arvore, _banco, _poste, _floreira, _abrigo,
                  _onibus, VERDES_ARVORE)

# Becos entre os prédios (em pixels de desenho; na tela é o dobro).
# A Perna (pé) tem 37 px de largura na tela: com 40-46 aqui, o beco tem
# 80-92 px na tela, mais que o dobro da largura do pé.
BECO_MIN, BECO_MAX = 40, 46

CAMINHO = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Letras novas (as da fase 1 continuam valendo: G, C, R, B ...)
# ---------------------------------------------------------------------------
NOVAS_LETRAS = {
    "M": "mar",           # mar (só enfeite, não dá para entrar)
    "A": "areia",         # areia com coqueiros e guarda-sóis
    "Z": "ponto_orla",    # parada de ônibus da orla: a Perna começa aqui
    "O": "calcadao",      # calçadão da orla com quiosques de coco
    "U": "faixa_onibus",  # faixa azul exclusiva: passam ÔNIBUS
    "H": "predios",       # prédios (use "H", "H": torres altas e estreitas)
    "K": "canal",         # canal de esgoto com troncos (use "K", "K")
    "Q": "cerca",         # grama com a cerca do aeroporto (portão no meio)
    "X": "aeroporto",     # terminal do aeroporto (use "X", "X") - chegada
}
mapa.LETRAS.update(NOVAS_LETRAS)
mapa.INIMIGO_DA_FAIXA["faixa_onibus"] = "onibus"
mapa.INIMIGO_DA_FAIXA["mar_raso"] = "tubarao"  # para quando os tubarões voltarem
mapa.CORES.update({"mar": (18, 70, 130), "areia": (236, 212, 152),
                   "ponto_orla": (222, 214, 196),
                   "calcadao": (222, 214, 196), "faixa_onibus": (52, 74, 120),
                   "predios": (178, 176, 170), "canal": (84, 96, 60),
                   "cerca": (88, 160, 72), "aeroporto": (88, 160, 72),
                   "mar_raso": (46, 150, 196)})

# Faixas onde os coletáveis podem aparecer nesta fase
FAIXAS_DE_ITEM = ("calcadao", "calcada", "rua", "faixa_onibus", "ciclovia", "grama")

# Nome das ruas (índice da faixa no LAYOUT, de cima para baixo)
NOMES_RUAS = {
    3: "AV. MASCARENHAS DE MORAIS",
    18: "AV. DOMINGOS FERREIRA",
    23: "RUA DOS NAVEGANTES",
    26: "AV. BOA VIAGEM",
}

# Os canais da fase, na ordem em que aparecem no LAYOUT (de cima para baixo).
# O de cima é o último que a Perna atravessa, então é o mais difícil:
# troncos mais rápidos, mais curtos e mais separados.
CANAIS = [
    {"nome": "CANAL DO JORDÃO",              # perto do aeroporto
     "velocidades": (2.0, 2.6),              # px por quadro de cada faixa
     "tronco": (120, 180),                   # tamanho dos troncos (px)
     "espaco": (150, 230)},                  # espaço entre troncos (px)
    {"nome": "CANAL DE SETÚBAL",             # no meio da Av. Domingos Ferreira
     "velocidades": (1.4, 1.9),
     "tronco": (140, 210),
     "espaco": (120, 200)},
]

# ---------- NOITE ----------
COR_NOITE = (70, 82, 140)        # quanto menor, mais escuro
LUZ_QUENTE = (255, 200, 120)     # postes, janelas
LUZ_FRIA = (190, 215, 255)       # aeroporto, lua

CBV = {
    "areia": (236, 212, 152), "areia_clara": (246, 228, 176),
    "areia_escura": (222, 194, 134), "molhada": (206, 180, 122),
    "sombra_areia": (204, 176, 116),
    "calcadao": (222, 214, 196), "calcadao_escuro": (208, 198, 178),
    "onda": (150, 110, 90),
    "esgoto": (84, 96, 60), "esgoto_claro": (104, 116, 70), "esgoto_escuro": (66, 76, 48),
    "muro": (150, 150, 146), "muro_claro": (176, 176, 170),
    "azul_onibus": (52, 74, 120), "azul_claro": (62, 86, 134), "azul_escuro": (44, 64, 108),
}
CORES_GUARDA_SOL = [((220, 40, 50), (250, 250, 250)), ((250, 196, 30), (40, 110, 200)),
                    ((40, 110, 200), (250, 250, 250)), ((240, 120, 40), (250, 220, 80))]
CORES_PREDIO = [(226, 224, 218), (214, 190, 160), (190, 200, 214),
                (230, 206, 170), (200, 214, 196), (220, 196, 200)]

# Os enfeites anotam aqui onde tem luz (em pixels de desenho): (retângulo, cor)
_LUZES = []


def _pista(tipo):
    """Como o _pista do mapa.py, mas contando a faixa de ônibus."""
    return tipo in ("rua", "ciclovia", "faixa_onibus")


# ---------------------------------------------------------------------------
# Fundo das faixas novas
# ---------------------------------------------------------------------------
def _base_mar(s, r, rng):
    s.fill((18, 70, 130), r)
    _ruido(s, r, ((28, 86, 150), (12, 56, 110)), 0.12, rng)
    for _ in range(r.w // 12):
        x, y = rng.randrange(0, r.right - 8), rng.randrange(r.y + 4, r.bottom - 3)
        s.fill((40, 104, 168), (x, y, rng.randrange(4, 9), 1))
    for x in range(-4, r.right, 10):  # espuma na beira
        pygame.draw.circle(s, (236, 248, 252), (x + rng.randrange(0, 4), r.y + 1), 3)


def _base_areia(s, r, rng, molhada_baixo):
    s.fill(CBV["areia"], r)
    _ruido(s, r, (CBV["areia_clara"], CBV["areia_escura"]), 0.14, rng)
    if molhada_baixo:
        s.fill(CBV["molhada"], (r.x, r.bottom - 5, r.w, 5))
    for _ in range(r.w // 60):  # conchinhas
        x, y = rng.randrange(r.x + 2, r.right - 2), rng.randrange(r.y + 7, r.bottom - 7)
        s.fill((250, 240, 226), (x, y, 2, 1))
        s.set_at((x, y + 1), (226, 170, 150))


def _base_calcadao(s, r, rng, borda_cima, mureta=True):
    s.fill(CBV["calcadao"], r)
    _ruido(s, r, (CBV["calcadao_escuro"], (232, 226, 210)), 0.05, rng)
    for x in range(r.x - 10, r.right, 20):  # ondas do calçadão da orla
        pygame.draw.arc(s, CBV["onda"], (x, r.y + 10, 20, 12), 0, 3.14, 2)
        pygame.draw.arc(s, CBV["onda"], (x + 10, r.y + 18, 20, 12), 3.14, 6.28, 2)
    if borda_cima:
        s.fill(COR["meio_fio"], (r.x, r.y, r.w, 3))
        s.fill(COR["meio_fio_claro"], (r.x, r.y, r.w, 1))
    if mureta:  # muretinha separando da areia (só na beirada de baixo do calçadão)
        s.fill((196, 188, 170), (r.x, r.bottom - 3, r.w, 3))


def _base_faixa_onibus(s, r, rng, linha_cima, linha_baixo):
    """Faixa azul exclusiva de ônibus (como as do Recife)."""
    s.fill(CBV["azul_onibus"], r)
    _ruido(s, r, (CBV["azul_claro"], CBV["azul_escuro"]), 0.15, rng)
    if linha_cima:
        s.fill(COR["branca"], (r.x, r.y + 2, r.w, 1))
    else:
        s.fill(COR["branca"], (r.x, r.y - 1, r.w, 2))
    if linha_baixo:
        s.fill(COR["branca"], (r.x, r.bottom - 3, r.w, 1))
    for x in range(rng.randrange(40, 120), r.right - 40, 220):
        _texto(s, "ÔNIBUS", (240, 240, 230), (x, r.centery), 50, 16)


def _base_canal(s, r, rng, muro_cima, muro_baixo):
    s.fill(CBV["esgoto"], r)
    _ruido(s, r, (CBV["esgoto_claro"], CBV["esgoto_escuro"]), 0.18, rng)
    for _ in range(r.w // 26):  # manchas e espuma suja
        x, y = rng.randrange(0, r.right - 10), rng.randrange(r.y + 6, r.bottom - 6)
        s.fill((140, 140, 100), (x, y, rng.randrange(3, 8), 1))
    for y0, tem in ((r.y, muro_cima), (r.bottom - 6, muro_baixo)):
        if tem:  # muro de concreto com gradil
            s.fill(CBV["muro"], (0, y0, r.w, 6))
            s.fill(CBV["muro_claro"], (0, y0, r.w, 1))
            gy = y0 - 4 if y0 == r.y else y0 + 6
            for x in range(0, r.w, 8):
                s.fill((96, 98, 104), (x, gy, 1, 4))


# ---------------------------------------------------------------------------
# Enfeites novos
# ---------------------------------------------------------------------------
def _coqueiro_areia(s, x, yb, inclina):
    """O coqueiro do mapa.py, mas com sombra cor de areia."""
    antiga = COR["sombra_grama"]
    COR["sombra_grama"] = CBV["sombra_areia"]
    _coqueiro(s, x, yb, inclina)
    COR["sombra_grama"] = antiga


def _guarda_sol(s, x, yb, cores):
    cor1, cor2 = cores
    pygame.draw.ellipse(s, CBV["sombra_areia"], (x - 14, yb - 4, 28, 6))
    copa = pygame.Surface((29, 9), pygame.SRCALPHA)  # só a metade de cima
    pygame.draw.ellipse(copa, cor1, (0, 0, 29, 16))
    for k in (-10, -2, 6, 14):
        pygame.draw.line(copa, cor2, (14, 0), (14 + k, 9), 3)
    s.blit(copa, (x - 14, yb - 30))
    s.fill((90, 90, 96), (x, yb - 22, 1, 22))
    s.fill(cor1, (x - 1, yb - 31, 3, 2))
    s.fill((240, 240, 240), (x + 6, yb - 7, 9, 2))   # cadeira de praia
    s.fill((240, 240, 240), (x + 13, yb - 12, 2, 6))


def _placa_tubarao(s, x, yb):
    """A famosa placa de perigo de tubarão da praia de Boa Viagem."""
    pygame.draw.ellipse(s, CBV["sombra_areia"], (x - 7, yb - 3, 14, 5))
    s.fill((90, 90, 96), (x - 1, yb - 24, 3, 24))  # poste da placa
    placa = pygame.Rect(x - 16, yb - 48, 32, 26)
    s.fill((250, 204, 30), placa)
    pygame.draw.rect(s, (200, 30, 30), placa, 2)
    pygame.draw.rect(s, COR["contorno"], placa.inflate(2, 2), 1)
    # tubarão desenhado: barbatana saindo da água
    pygame.draw.polygon(s, (40, 40, 48), [(x - 7, yb - 30), (x + 1, yb - 44), (x + 6, yb - 30)])
    s.fill((40, 110, 200), (x - 12, yb - 30, 24, 2))
    s.fill((40, 110, 200), (x - 9, yb - 27, 18, 1))


def _quiosque(s, x, yb):
    pygame.draw.ellipse(s, CBV["calcadao_escuro"], (x - 18, yb - 3, 36, 5))
    balcao = pygame.Rect(x - 14, yb - 14, 28, 12)
    s.fill((40, 120, 66), balcao)
    s.fill((60, 150, 86), (balcao.x, balcao.y, balcao.w, 2))
    pygame.draw.rect(s, COR["contorno"], balcao, 1)
    for cx in (x - 8, x - 2, x + 4):  # cocos verdes no balcão
        pygame.draw.circle(s, (110, 180, 60), (cx, yb - 16), 3)
        s.set_at((cx - 1, yb - 17), (170, 220, 110))
    s.fill((120, 124, 132), (x - 13, yb - 32, 2, 18))
    s.fill((120, 124, 132), (x + 11, yb - 32, 2, 18))
    telhado = pygame.Rect(x - 18, yb - 36, 36, 6)
    s.fill((236, 236, 230), telhado)
    for k in range(telhado.x, telhado.right, 6):
        s.fill((40, 120, 66), (k, telhado.y, 3, telhado.h))
    pygame.draw.rect(s, COR["contorno"], telhado, 1)
    _LUZES.append((pygame.Rect(x - 12, yb - 29, 24, 2), LUZ_QUENTE))  # lâmpada


def _janelas(s, x0, x1, y0, y1, passo_x, passo_y, w, h, rng):
    for jy in range(y0, y1, passo_y):
        for jx in range(x0, x1, passo_x):
            s.fill(COR["moldura"], (jx - 1, jy - 1, w + 2, h + 2))
            s.fill(COR["vidro_escuro"], (jx, jy, w, h))
            if rng.random() < 0.5:  # metade das janelas fica acesa
                _LUZES.append((pygame.Rect(jx, jy, w, h), LUZ_QUENTE))


def _portaria(s, px, yb):
    s.fill(COR["moldura"], (px - 6, yb - 9, 12, 8))
    s.fill(COR["vidro_escuro"], (px - 5, yb - 8, 10, 7))
    s.fill((90, 92, 100), (px - 9, yb - 11, 18, 2))
    _LUZES.append((pygame.Rect(px - 5, yb - 8, 10, 7), LUZ_QUENTE))


def _predio_baixo(s, x0, x1, yb, cor, semente):
    """Prédio baixo e largo (ocupa só a faixa de baixo do bloco)."""
    rng = random.Random(semente)
    topo = yb - FAIXA_P + 2
    corpo = pygame.Rect(x0, topo + 3, x1 - x0, yb - topo - 3)
    s.fill(cor, corpo)
    s.fill(tuple(max(0, c - 26) for c in cor), (corpo.x, corpo.bottom - 3, corpo.w, 3))
    s.fill(COR["platibanda"], (x0 - 1, topo, x1 - x0 + 2, 4))
    pygame.draw.rect(s, COR["contorno"], corpo, 1)
    _janelas(s, x0 + 5, x1 - 9, topo + 8, topo + 20, 12, 10, 7, 5, rng)
    _portaria(s, (x0 + x1) // 2, yb)


def _torre(s, x0, x1, ytopo, yb, cor, semente):
    """Prédio alto e estreito, como as torres da orla do Recife."""
    rng = random.Random(semente)
    corpo = pygame.Rect(x0, ytopo + 3, x1 - x0, yb - ytopo - 3)
    s.fill(cor, corpo)
    s.fill(tuple(max(0, c - 30) for c in cor), (x1 - 4, corpo.y, 4, corpo.h))  # lateral
    s.fill(COR["platibanda"], (x0 - 1, ytopo, x1 - x0 + 2, 4))
    s.fill((220, 40, 40), ((x0 + x1) // 2, ytopo - 3, 1, 3))  # luz da antena
    _LUZES.append((pygame.Rect((x0 + x1) // 2, ytopo - 3, 1, 2), (255, 60, 60)))
    pygame.draw.rect(s, COR["contorno"], corpo, 1)
    _janelas(s, x0 + 4, x1 - 9, ytopo + 8, yb - 12, 9, 8, 5, 4, rng)
    _portaria(s, (x0 + x1) // 2, yb)


def _abrigo_aceso(s, cx, yb):
    _abrigo(s, cx, yb)
    _LUZES.append((pygame.Rect(cx - 50, yb - 29, 100, 2), (255, 236, 180)))


def _tronco(s, x, cy, comp):
    """Tronco (em pixels de desenho). Usado pela classe Canal."""
    corpo = pygame.Rect(x, cy - 9, comp, 18)
    pygame.draw.rect(s, (168, 116, 64), corpo, border_radius=8)
    pygame.draw.rect(s, (110, 72, 38), corpo, 1, border_radius=8)
    s.fill((204, 150, 90), (x + 6, cy - 7, comp - 12, 3))   # brilho em cima
    s.fill((130, 86, 46), (x + 6, cy + 5, comp - 12, 2))    # sombra embaixo
    for k in range(x + 10, x + comp - 12, 14):  # casca
        s.fill((120, 80, 42), (k, cy - 2, 7, 1))
        s.fill((120, 80, 42), (k + 6, cy + 2, 7, 1))
    for ex in (x + 1, x + comp - 8):  # pontas com anéis
        pygame.draw.ellipse(s, (226, 184, 120), (ex, cy - 8, 7, 16))
        pygame.draw.ellipse(s, (160, 112, 62), (ex + 2, cy - 4, 3, 8), 1)


def _placa_canal(s, x, y, nome):
    placa = pygame.Rect(x, y - 1, 80, 8)
    s.fill((30, 90, 60), placa)
    _texto(s, nome, (255, 255, 255), placa.center, placa.w - 4, 10)


def _cerca(s, x0, x1, yb):
    for x in range(x0, x1, 6):
        s.fill((96, 98, 104), (x, yb - 16, 1, 15))
    s.fill((120, 124, 132), (x0, yb - 14, x1 - x0, 1))
    s.fill((120, 124, 132), (x0, yb - 6, x1 - x0, 1))
    for x in range(x0, x1, 3):  # arame em cima
        s.set_at((x, yb - 17 - (x // 3) % 2), (150, 150, 156))


def _portao(s, x0, x1, yb):
    s.fill((60, 64, 72), (x0 - 2, yb - 22, 3, 22))
    s.fill((60, 64, 72), (x1 - 1, yb - 22, 3, 22))


def _terminal(s, cx, topo, base):
    """Terminal do Aeroporto do Recife (ocupa 2 faixas)."""
    x0, x1 = cx - 140, cx + 140
    corpo = pygame.Rect(x0, topo + 14, x1 - x0, base - topo - 14)
    s.fill((232, 232, 236), corpo)
    s.fill((206, 206, 212), (corpo.x, corpo.bottom - 4, corpo.w, 4))
    pygame.draw.rect(s, COR["contorno"], corpo, 1)
    pygame.draw.ellipse(s, (180, 184, 194), (x0 - 8, topo + 4, x1 - x0 + 16, 22))  # cobertura
    pygame.draw.ellipse(s, COR["contorno"], (x0 - 8, topo + 4, x1 - x0 + 16, 22), 1)
    s.fill((232, 232, 236), (x0 + 1, topo + 16, x1 - x0 - 2, 6))
    torre = pygame.Rect(x1 - 30, topo - 6, 14, 22)  # torre de controle
    s.fill((214, 214, 220), torre)
    pygame.draw.rect(s, COR["contorno"], torre, 1)
    s.fill((150, 210, 240), (torre.x - 3, torre.y - 6, 20, 7))
    _LUZES.append((pygame.Rect(torre.x - 3, torre.y - 6, 20, 7), LUZ_FRIA))
    letreiro = pygame.Rect(cx - 90, topo + 18, 180, 12)
    s.fill((30, 70, 140), letreiro)
    pygame.draw.rect(s, COR["contorno"], letreiro, 1)
    _texto(s, "AEROPORTO INTERNACIONAL DO RECIFE", (255, 255, 255),
           letreiro.center, letreiro.w - 6, 12)
    for fila in (topo + 36, topo + 50):  # vidraça em duas fileiras
        for jx in range(x0 + 8, x1 - 12, 12):
            if fila == topo + 50 and abs(jx + 5 - cx) < 22:
                continue
            s.fill(COR["moldura"], (jx - 1, fila - 1, 11, 10))
            s.fill(COR["vidro_escuro"], (jx, fila, 9, 8))
            _LUZES.append((pygame.Rect(jx, fila, 9, 8), LUZ_FRIA))
    porta = pygame.Rect(cx - 16, base - 20, 32, 20)  # a Perna entra por aqui
    s.fill(COR["moldura"], porta)
    s.fill(COR["vidro_escuro"], porta.inflate(-4, -2).move(0, 1))
    _LUZES.append((porta.inflate(-4, -2).move(0, 1), (255, 236, 190)))
    s.fill((90, 92, 100), (cx - 24, porta.y - 4, 48, 3))
    for vx in (cx - 40, cx + 40):  # floreiras na entrada
        _floreira(s, vx, base, vx)


def _aviao(s, cx, cy):
    branco, azul = (244, 244, 248), (30, 70, 160)
    pygame.draw.polygon(s, (200, 200, 206), [(cx - 4, cy), (cx + 10, cy), (cx - 10, cy + 16)])
    pygame.draw.ellipse(s, branco, (cx - 34, cy - 6, 68, 12))
    pygame.draw.ellipse(s, COR["contorno"], (cx - 34, cy - 6, 68, 12), 1)
    pygame.draw.polygon(s, branco, [(cx - 4, cy), (cx + 10, cy), (cx - 6, cy - 14)])
    pygame.draw.polygon(s, azul, [(cx - 34, cy), (cx - 26, cy), (cx - 34, cy - 14)])
    for jx in range(cx - 20, cx + 24, 5):
        s.fill(azul, (jx, cy - 2, 2, 2))
        _LUZES.append((pygame.Rect(jx, cy - 2, 2, 2), LUZ_FRIA))
    s.fill(azul, (cx + 24, cy - 3, 6, 3))


def _lua_no_mar(s, cx, y0, y1, semente):
    rng = random.Random(semente)
    for y in range(y0 + 6, y1 - 2, 2):  # reflexo da lua na água
        w = rng.randrange(4, 14)
        s.fill((250, 240, 190), (cx - w // 2 + rng.randrange(-3, 4), y, w, 1))


# ---------------------------------------------------------------------------
# Inimigos desenhados por código
# ---------------------------------------------------------------------------
def imagem_onibus():
    """O mesmo ônibus que levou a Perna na fase 1, virado para a direita."""
    s = pygame.Surface((148, 36), pygame.SRCALPHA)
    _onibus(s, 3, 35)
    s = pygame.transform.flip(s, True, False)
    # o jogo espelha a imagem quando o ônibus anda para a esquerda, e um texto
    # ficaria de trás para frente: o letreiro mostra só os pontinhos de LED
    letreiro = pygame.Rect(148 - 31 - 70, 4, 70, 8)
    s.fill((20, 20, 20), letreiro)
    for x in range(letreiro.x + 3, letreiro.right - 3, 3):
        s.fill((255, 160, 30), (x, letreiro.y + 3, 2, 2))
    return pygame.transform.scale(s, (252, 62))


def imagem_tubarao():
    """Ainda não é usado nesta fase (guardado para quando os tubarões voltarem).
    Se existir assets/tubarao.png, usa ela; senão desenha uma barbatana."""
    caminho = os.path.join(CAMINHO, "assets", "tubarao.png")
    if os.path.exists(caminho):
        img = pygame.image.load(caminho).convert_alpha()
        return pygame.transform.scale(img, (120, 60))
    s = pygame.Surface((60, 28), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (14, 70, 120, 200), (2, 10, 54, 14))
    pygame.draw.polygon(s, (14, 70, 120, 200), [(4, 17), (0, 10), (0, 24)])
    pygame.draw.polygon(s, (70, 76, 90), [(22, 17), (36, 17), (30, 1)])
    pygame.draw.polygon(s, (40, 44, 56), [(30, 1), (36, 17), (31, 17)])
    for x in range(16, 44, 4):
        s.fill((236, 248, 252), (x, 17, 3, 1))
    s = pygame.transform.flip(s, True, False)
    return pygame.transform.scale(s, (120, 56))


def _brilho(raio, cor, forca):
    """Círculo de luz que vai sumindo nas bordas (para somar na tela)."""
    g = pygame.Surface((raio * 2, raio * 2))
    for r in range(raio, 0, -2):
        k = forca * (1 - r / raio) ** 1.6
        pygame.draw.circle(g, tuple(int(c * k) for c in cor), (raio, raio), r)
    return g


# ---------------------------------------------------------------------------
class MapaBoaViagem(Mapa):
    """A fase 2: mesma classe Mapa da fase 1, com as faixas novas e a noite."""

    def __init__(self, *args, **kwargs):
        self.luzes = None  # camada de luzes (montada junto com o desenho)
        super().__init__(*args, **kwargs)
        # a água do mar não deixa passar
        for i, tipo in enumerate(self.tipos):
            if tipo == "mar":
                self.obstaculos.append(pygame.Rect(0, i * ALTURA_FAIXA + 10,
                                                   LARGURA, ALTURA_FAIXA - 10))

    # ---------- interface usada pelo AgenteCIncreto.py ----------
    def posicao_inicial(self, tamanho_jogador=60):
        """A Perna começa na parada de ônibus da orla (não na última faixa)."""
        i = self.tipos.index("ponto_orla")
        return (LARGURA // 2 - tamanho_jogador // 2,
                self.faixas[i].rect.centery - tamanho_jogador // 2)

    def criar_canal(self):
        """Os troncos do canal (o AgenteCIncreto.py chama na hora de carregar a fase)."""
        return Canal([f.rect for f in self.faixas if f.tipo == "canal"], CANAIS)

    def desenhar_noite(self, tela, camera_y):
        """Escurece a tela e acende as luzes. Chamar depois de desenhar
        o mapa, os troncos e os inimigos (e antes do placar)."""
        tela.fill(COR_NOITE, special_flags=pygame.BLEND_MULT)
        if self.luzes:
            tela.blit(self.luzes, (0, -camera_y), special_flags=pygame.BLEND_ADD)

    # ---------- montagem do cenário ----------
    def _planejar_cenario(self, rng):
        super()._planejar_cenario(rng)  # grama, calçada... iguais à fase 1
        numero_canal = 0
        for i, tipo in enumerate(self.tipos):
            yb = (i + 1) * FAIXA_P
            if tipo == "areia":
                self._planejar_areia(i, rng)
            elif tipo == "calcadao":
                self._planejar_calcadao(i, rng)
            elif tipo == "predios":
                self._planejar_predios(i, rng)
            elif tipo == "canal" and self._vizinho(i - 1) != "canal":
                nome = CANAIS[min(numero_canal, len(CANAIS) - 1)]["nome"]
                self._add(yb - FAIXA_P, _placa_canal, LARG_P - 120, yb - FAIXA_P + 2, nome)
                numero_canal += 1
            elif tipo == "cerca":
                self._planejar_cerca(i)
            elif tipo == "aeroporto":
                self._planejar_aeroporto(i)
            elif tipo == "ponto_orla":
                self._add(yb - 3, _abrigo_aceso, LARG_P // 2 + 120, yb - 3)
                for x in (60, 200, LARG_P - 60):
                    self._add(yb - 5, _poste, x, yb - 5)
            elif tipo == "mar":
                self._add(i * FAIXA_P, _lua_no_mar, 520, i * FAIXA_P, yb, 3)

    def _planejar_areia(self, i, rng):
        yb = (i + 1) * FAIXA_P - 6
        placa = 150  # placa de perigo de tubarão
        self._add(yb, _placa_tubarao, placa, yb, hitbox=(placa - 3, yb - 4, 7, 4))
        x = rng.randrange(8, 50)
        while x < LARG_P - 10:
            if abs(x - placa) < 40:  # não coloca nada em cima da placa
                x += 40
                continue
            sorteio = rng.random()
            if sorteio < 0.3:
                inclina = rng.choice((-1, 1)) * rng.randint(3, 7)
                self._add(yb, _coqueiro_areia, x, yb, inclina, hitbox=(x - 3, yb - 5, 6, 5))
            elif sorteio < 0.75:
                self._add(yb, _guarda_sol, x, yb, rng.choice(CORES_GUARDA_SOL),
                          hitbox=(x - 2, yb - 4, 5, 4))
            x += rng.randrange(62, 130)

    def _planejar_calcadao(self, i, rng):
        if self._vizinho(i + 1) == "calcadao":  # faixa de cima de um calçadão largo
            self._planejar_coqueiros_orla(i, rng)
            return
        yb = (i + 1) * FAIXA_P - 5
        x = rng.randrange(40, 120)
        while x < LARG_P - 30:
            if rng.random() < 0.6:
                self._add(yb, _quiosque, x, yb, hitbox=(x - 14, yb - 6, 28, 6))
            else:
                self._add(yb, _banco, x, yb, hitbox=(x - 12, yb - 4, 24, 4))
            x += rng.randrange(150, 240)
        for x in range(110, LARG_P, 180):  # postes da orla
            self._add(yb, _poste, x, yb, hitbox=(x - 2, yb - 3, 5, 3))

    def _planejar_calcada(self, i, rng):
        """Calçada encostada nos prédios: os enfeites dela são colocados pelo
        _planejar_predios, só na frente dos prédios, nunca na saída de um beco."""
        if "predios" in (self._vizinho(i - 1), self._vizinho(i + 1)):
            return
        super()._planejar_calcada(i, rng)

    def _enfeitar_frente(self, faixa, predios, rng):
        """Árvores, canteiros de flores e postes na calçada da FRENTE dos prédios.
        Ficam no canto de cada prédio (alternando esquerda/direita), nunca na
        frente da portaria e nunca na saída de um beco."""
        yb = (faixa + 1) * FAIXA_P - 5
        tipos = ("arvore", "floreira", "poste")
        for n, (x0, x1, _) in enumerate(predios):
            if x1 - x0 < 34 or rng.random() < 0.2:  # alguns prédios ficam sem nada
                continue
            margem = 10  # distância da quina do prédio
            x = x0 + margem if n % 2 == 0 else x1 - margem
            if faixa in NOMES_RUAS and x < 140:  # não fica atrás da placa com o nome da rua
                continue
            tipo = tipos[(n + rng.randrange(2)) % 3]
            if tipo == "arvore":
                self._add(yb, _arvore, x, yb, VERDES_ARVORE[n % len(VERDES_ARVORE)],
                          hitbox=(x - 3, yb - 4, 7, 4))
            elif tipo == "floreira":
                self._add(yb, _floreira, x, yb, rng.randrange(10 ** 6),
                          hitbox=(x - 8, yb - 5, 16, 5))
            else:
                self._add(yb, _poste, x, yb, hitbox=(x - 2, yb - 3, 5, 3))

    def _enfeitar_tras(self, faixa, predios, rng):
        """Atrás dos prédios, sem encostar na rua:
        - atrás de um prédio BAIXO sobra espaço: entra uma árvore, plantada
          no próprio quarteirão (a copa fica na calçada, longe da rua);
        - atrás de uma TORRE só cabe coisa baixa: um canteiro de flores no meio
          da calçada.
        Tudo só em cima de prédios, nunca na saída de um beco."""
        for n, (x0, x1, baixo) in enumerate(predios):
            if x1 - x0 < 34 or rng.random() < 0.35:  # alguns prédios ficam sem nada
                continue
            if baixo:
                yb = (faixa + 1) * FAIXA_P + 22  # dentro do quarteirão, atrás do prédio baixo
                for x in (x0 + 14, x1 - 14):
                    self._add(yb, _arvore, x, yb, VERDES_ARVORE[(n + x) % len(VERDES_ARVORE)],
                              hitbox=(x - 3, yb - 4, 7, 4))
                continue
            x = x1 - 12 if n % 2 == 0 else x0 + 12  # o canto oposto ao da frente
            if faixa in NOMES_RUAS and x < 150:  # não fica atrás da placa com o nome da rua
                continue
            yb = faixa * FAIXA_P + 26  # meio da calçada: longe da rua e do topo das torres
            self._add(yb, _floreira, x, yb, rng.randrange(10 ** 6),
                      hitbox=(x - 8, yb - 5, 16, 5))

    def _planejar_coqueiros_orla(self, i, rng):
        """Coqueiros e bancos na parte de cima do calçadão (bem a cara da orla)."""
        yb = (i + 1) * FAIXA_P - 6
        x = rng.randrange(20, 60)
        while x < LARG_P - 20:
            if rng.random() < 0.7:
                inclina = rng.choice((-1, 1)) * rng.randint(2, 5)
                self._add(yb, _coqueiro_areia, x, yb, inclina, hitbox=(x - 3, yb - 5, 6, 5))
            else:
                self._add(yb, _banco, x, yb, hitbox=(x - 12, yb - 4, 24, 4))
            x += rng.randrange(90, 160)

    def _planejar_predios(self, i, rng):
        """Só na faixa de baixo do bloco: torres altas e estreitas que ocupam
        o bloco inteiro, misturadas com alguns prédios baixos e largos."""
        if self._vizinho(i + 1) == "predios":
            return
        ini = i
        while self._vizinho(ini - 1) == "predios":
            ini -= 1
        topo, yb = ini * FAIXA_P, (i + 1) * FAIXA_P
        x = 0  # o primeiro prédio encosta na borda (sem beco estreito demais na esquerda)
        construidos = []
        while x < LARG_P - 30:
            cor = rng.choice(CORES_PREDIO)
            baixo = rng.random() < 0.2
            if baixo:  # baixo e largo
                x1 = min(x + rng.randrange(80, 120), LARG_P)
                if LARG_P - x1 < BECO_MIN:  # não deixa um beco estreito na borda direita
                    x1 = LARG_P
                self._add(yb, _predio_baixo, x, x1, yb, cor, rng.randrange(10 ** 6),
                          hitbox=(x, yb - FAIXA_P, x1 - x, FAIXA_P))
            else:  # torre
                x1 = min(x + rng.randrange(40, 62), LARG_P)
                if LARG_P - x1 < BECO_MIN:  # não deixa um beco estreito na borda direita
                    x1 = LARG_P
                alto = topo - rng.randrange(0, 14)  # algumas passam do bloco
                self._add(yb, _torre, x, x1, alto, yb, cor, rng.randrange(10 ** 6),
                          hitbox=(x, topo, x1 - x, yb - topo))
            construidos.append((x, x1, baixo))
            x = x1 + rng.randrange(BECO_MIN, BECO_MAX + 1)  # beco largo para a Perna passar
        # árvores, canteiros e postes na calçada da frente (embaixo) do bloco,
        # e árvores e canteiros na de trás (em cima)
        if self._vizinho(i + 1) == "calcada":
            self._enfeitar_frente(i + 1, construidos, rng)
        if self._vizinho(ini - 1) == "calcada":
            self._enfeitar_tras(ini - 1, construidos, rng)

    def _planejar_cerca(self, i):
        yb = (i + 1) * FAIXA_P - 4
        cx, meio = LARG_P // 2, 24
        self._add(yb, _cerca, 0, cx - meio, yb, hitbox=(0, yb - 6, cx - meio, 6))
        self._add(yb, _cerca, cx + meio, LARG_P, yb,
                  hitbox=(cx + meio, yb - 6, LARG_P - cx - meio, 6))
        self._add(yb, _portao, cx - meio, cx + meio, yb)

    def _planejar_aeroporto(self, i):
        if self._vizinho(i + 1) == "aeroporto":
            return
        ini = i
        while self._vizinho(ini - 1) == "aeroporto":
            ini -= 1
        topo, base = ini * FAIXA_P, (i + 1) * FAIXA_P - 2
        cx = LARG_P // 2
        self._add(base, _terminal, cx, topo + 4, base)
        self._add(base, _aviao, cx + 220, topo + 24)
        for x in (30, 90, 150, LARG_P - 30):
            self._add(base, _arvore, x, base, VERDES_ARVORE[x % 2])
        # a faixa de baixo do aeroporto bloqueia tudo, menos a porta
        y = i * ALTURA_FAIXA
        self.obstaculos.append(pygame.Rect(0, y, (cx - 14) * PIXEL, ALTURA_FAIXA))
        self.obstaculos.append(pygame.Rect((cx + 14) * PIXEL, y,
                                           (LARG_P - cx - 14) * PIXEL, ALTURA_FAIXA))

    # ---------- coletáveis ----------
    def posicoes_coletaveis(self):
        """Igual ao mapa.py, mas com as faixas desta fase.
        O passaporte e a passagem ficam no meio da fase, na Rua dos Navegantes
        (entre os prédios): o passaporte na calçada de baixo e a passagem do
        outro lado da rua, na calçada de cima."""
        rng = random.Random(SEMENTE + 2)
        livres = [i for i, t in enumerate(self.tipos) if t in FAIXAS_DE_ITEM]
        pistas = [i for i in livres if _pista(self.tipos[i])]
        posicoes = []
        meio = LARGURA // 2
        if self.itens.get("passaporte"):
            posicoes.append(self._posicao_na_faixa("passaporte", FAIXA_PASSAPORTE, meio - 75, posicoes))
        if self.itens.get("passagem"):
            posicoes.append(self._posicao_na_faixa("passagem", FAIXA_PASSAGEM, meio + 75, posicoes))
        for tipo, quantidade in self.itens.items():
            if tipo in ("passaporte", "passagem"):
                continue  # já foram colocados acima
            for n in range(quantidade):
                faixas = pistas if tipo == "camisa" and n == 0 else livres
                for _ in range(300):
                    i = rng.choice(faixas)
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

    def _posicao_na_faixa(self, tipo, faixa, x_preferido, posicoes):
        """Lugar livre na faixa indicada, o mais perto possível de x_preferido."""
        y = self.faixas[faixa].rect.centery
        for dx in sorted(range(-500, 501, 10), key=abs):
            x = x_preferido + dx
            if not 90 <= x <= LARGURA - 90:
                continue
            area = pygame.Rect(0, 0, TAMANHO_ITEM + 60, TAMANHO_ITEM + 20)
            area.center = (x, y)
            perto_de_outro = any(abs(x - ox) < 100 and abs(y - oy) < ALTURA_FAIXA
                                 for _, ox, oy in posicoes)
            if not self.bloqueia(area) and not perto_de_outro:
                return (tipo, x, y)
        return (tipo, x_preferido, y)  # não deve acontecer

    # ---------- embarque no aeroporto ----------
    def pode_entrar(self, mochila):
        """Só embarca com o passaporte, a passagem e as moedas."""
        return (mochila.tem("passaporte") and mochila.tem("passagem")
                and mochila.tem("moeda", MOEDAS_PARA_EMBARCAR))

    def dica_entrada(self, mochila):
        """O que falta para embarcar (aparece num balão no aeroporto)."""
        faltam = []
        if not mochila.tem("passaporte"):
            faltam.append("o passaporte")
        if not mochila.tem("passagem"):
            faltam.append("a passagem")
        moedas = MOEDAS_PARA_EMBARCAR - mochila.quantidade("moeda")
        if moedas > 0:
            faltam.append(f"{moedas} moeda{'s' if moedas > 1 else ''}")
        if len(faltam) > 1:
            lista = ", ".join(faltam[:-1]) + " e " + faltam[-1]
        else:
            lista = faltam[0]
        verbo = "faltam" if len(faltam) > 1 or moedas > 1 else "falta"
        return f"Para embarcar, {verbo} {lista}!"

    # ---------- desenho ----------
    def _renderizar(self):
        _LUZES.clear()
        rng = random.Random(SEMENTE + 1)
        s = pygame.Surface((LARG_P, len(self.tipos) * FAIXA_P))
        for i, tipo in enumerate(self.tipos):
            r = pygame.Rect(0, i * FAIXA_P, LARG_P, FAIXA_P)
            acima, abaixo = self._vizinho(i - 1), self._vizinho(i + 1)
            if tipo in ("grama", "cerca", "aeroporto"):
                _base_grama(s, r, rng)
            elif tipo == "calcada":
                _base_calcada(s, r, rng, _pista(acima), _pista(abaixo))
            elif tipo == "predios":
                _base_calcada(s, r, rng, False, False)
            elif tipo == "rua":
                _base_rua(s, r, rng, acima != "rua", abaixo != "rua", acima == "rua")
            elif tipo == "faixa_onibus":
                _base_faixa_onibus(s, r, rng, not _pista(acima), not _pista(abaixo))
            elif tipo == "ciclovia":
                _base_ciclovia(s, r, rng, self.direcoes[i], acima != "ciclovia",
                               acima == "ciclovia", abaixo != "ciclovia")
            elif tipo in ("calcadao", "ponto_orla"):
                _base_calcadao(s, r, rng, _pista(acima), abaixo != "calcadao")
            elif tipo == "areia":
                _base_areia(s, r, rng, abaixo == "mar")
            elif tipo == "mar":
                _base_mar(s, r, rng)
            elif tipo == "canal":
                _base_canal(s, r, rng, acima != "canal", abaixo != "canal")
        for _, funcao, args in sorted(self._enfeites, key=lambda e: e[0]):
            funcao(s, *args)
        for i, nome in NOMES_RUAS.items():  # placas com o nome das ruas
            if i < len(self.tipos):
                placa = pygame.Rect(0, 0, 8 + len(nome) * 5, 11)
                placa.midleft = (20, i * FAIXA_P + FAIXA_P // 2)
                s.fill((30, 90, 60), placa)
                pygame.draw.rect(s, (240, 240, 240), placa, 1)
                _texto(s, nome, (255, 255, 255), placa.center, placa.w - 6, 11)
        imagem = pygame.transform.scale(s, (LARGURA, len(self.tipos) * ALTURA_FAIXA))
        for faixa in self.faixas:  # imagens prontas substituem o desenho
            if faixa.imagem:
                imagem.blit(faixa.imagem, faixa.rect)
        self.luzes = self._montar_luzes(imagem.get_height())
        return imagem

    def _montar_luzes(self, altura):
        """Camada com todas as luzes, somada por cima da tela escurecida."""
        luzes = pygame.Surface((LARGURA, altura))
        poste = _brilho(110, LUZ_QUENTE, 0.55)
        janela = _brilho(18, LUZ_QUENTE, 0.35)
        for _, funcao, args in self._enfeites:  # luz dos postes
            if funcao is _poste:
                x, yb = args
                luzes.blit(poste, ((x + 8) * PIXEL - 110, (yb - 32) * PIXEL - 60),
                           special_flags=pygame.BLEND_ADD)
        for r, cor in _LUZES:  # janelas, abrigo, ônibus, aeroporto...
            tela_r = pygame.Rect(r.x * PIXEL, r.y * PIXEL, r.w * PIXEL, r.h * PIXEL)
            luzes.fill(tuple(int(c * 0.7) for c in cor), tela_r, special_flags=pygame.BLEND_ADD)
            luzes.blit(janela, (tela_r.centerx - 18, tela_r.centery - 18),
                       special_flags=pygame.BLEND_ADD)
        for i, tipo in enumerate(self.tipos):  # luzes grandes
            y = i * ALTURA_FAIXA
            if tipo == "ponto_orla":
                luzes.blit(_brilho(140, (255, 230, 170), 0.5),
                           ((LARG_P // 2 + 120) * PIXEL - 140, y - 100),
                           special_flags=pygame.BLEND_ADD)
            elif tipo == "mar":
                luzes.blit(_brilho(160, LUZ_FRIA, 0.25), (520 * PIXEL - 160, y - 120),
                           special_flags=pygame.BLEND_ADD)
            elif tipo == "aeroporto" and self._vizinho(i - 1) != "aeroporto":
                luzes.blit(_brilho(260, LUZ_FRIA, 0.35), (LARGURA // 2 - 260, y + 10),
                           special_flags=pygame.BLEND_ADD)
        return luzes


# ---------------------------------------------------------------------------
# TRONCOS DO CANAL
# ---------------------------------------------------------------------------
class Tronco:
    def __init__(self, posicao, comprimento, y_centro, imagem):
        self.posicao = posicao  # onde ele está na "esteira" que dá a volta
        self.imagem = imagem
        self.rect = imagem.get_rect(centery=y_centro)
        self.comprimento = comprimento


class Canal:
    """Troncos andando pelas faixas de canal, como uma esteira que dá a volta.
    Funciona com VÁRIOS canais separados (cada bloco de faixas "K" seguidas
    é um canal, com a configuração da lista CANAIS).

    Regras (usadas pelo AgenteCIncreto.py):
    - na_agua(hitbox): a Perna está em cima da água de algum canal?
    - tronco_embaixo(hitbox): o pé inteiro está num tronco? (None = caiu!)
    - Em cima de um tronco, a Perna anda junto com ele.
    """
    MURO = 12  # muro de concreto nas beiradas (dá para pisar)

    def __init__(self, faixas, configuracoes):
        self.faixas = faixas                # pygame.Rect de cada faixa de canal
        self.troncos = []                   # lista de (faixa, Tronco)
        self.deslocamento = {}              # quanto cada faixa já andou
        self.velocidade = {}
        self.volta = {}                     # comprimento da "esteira" de cada faixa
        self.passo = {}
        self.agua = []                      # a parte com água de cada canal
        if not faixas:
            return
        # junta as faixas seguidas em canais
        blocos = []
        for faixa in faixas:
            if blocos and blocos[-1][-1].bottom == faixa.top:
                blocos[-1].append(faixa)
            else:
                blocos.append([faixa])
        rng = random.Random(SEMENTE + 5)
        n = 0
        for b, bloco in enumerate(blocos):
            config = configuracoes[min(b, len(configuracoes) - 1)]
            self.agua.append(pygame.Rect(0, bloco[0].top + self.MURO, LARGURA,
                                         bloco[-1].bottom - bloco[0].top - 2 * self.MURO))
            for k, faixa in enumerate(bloco):
                direcao = 1 if k % 2 == 0 else -1
                vel = config["velocidades"][k % len(config["velocidades"])]
                self.velocidade[n] = direcao * vel
                self.deslocamento[n] = 0.0
                pos = 0
                while pos < LARGURA + 400:
                    comp = rng.randrange(*config["tronco"])  # em pixels da tela
                    self.troncos.append((n, Tronco(pos, comp, faixa.centery,
                                                   self._imagem_tronco(comp))))
                    pos += comp + rng.randrange(*config["espaco"])
                self.volta[n] = pos
                n += 1
        self._posicionar()

    @staticmethod
    def _imagem_tronco(comp):
        desenho = pygame.Surface((comp // PIXEL, FAIXA_P), pygame.SRCALPHA)
        _tronco(desenho, 0, FAIXA_P // 2, comp // PIXEL)
        img = pygame.transform.scale(desenho, (comp, ALTURA_FAIXA))
        # um pouco escuro (é noite), mas desenhado por cima da noite
        # para a Perna conseguir ver bem onde pisar
        img.fill((175, 170, 200, 255), special_flags=pygame.BLEND_RGBA_MULT)
        return img

    def _posicionar(self):
        for n, t in self.troncos:
            x = (t.posicao + self.deslocamento[n]) % self.volta[n]
            t.rect.x = int(x) - 250  # começa um pouco antes da tela, para entrar suave

    def atualizar(self):
        self.passo = {}  # quantos pixels inteiros cada faixa andou neste quadro
        for n in self.deslocamento:
            antes = int(self.deslocamento[n])
            self.deslocamento[n] += self.velocidade[n]
            self.passo[n] = int(self.deslocamento[n]) - antes
        self._posicionar()

    def faixa_da_hitbox(self, hitbox):
        """Índice da faixa de canal em que está o centro da hitbox (ou None)."""
        for n, faixa in enumerate(self.faixas):
            if faixa.collidepoint(hitbox.center):
                return n
        return None

    def na_agua(self, hitbox):
        """True se o centro da hitbox está na água de algum canal (fora dos muros)."""
        return any(a.top <= hitbox.centery <= a.bottom for a in self.agua)

    def tronco_embaixo(self, hitbox):
        """Devolve quantos px o tronco andou neste quadro (para levar a Perna
        junto), ou None se ela não está em cima de um tronco.
        O pé INTEIRO precisa estar em cima do tronco: se qualquer parte
        dele sair da madeira, ela cai na água."""
        n = self.faixa_da_hitbox(hitbox)
        for m, t in self.troncos:
            if m == n and t.rect.left <= hitbox.left and hitbox.right <= t.rect.right:
                return self.passo.get(n, 0)
        return None

    def desenhar(self, tela, camera_y):
        for _, t in self.troncos:
            tela.blit(t.imagem, t.rect.move(0, -camera_y))


# ---------------------------------------------------------------------------
# Fase 2 - de CIMA (aeroporto, chegada) para BAIXO (mar)
LAYOUT_BOA_VIAGEM = [
    "X", "X",                 # 0-1   Aeroporto do Recife (chegada)
    "Q",                      # 2     cerca com portão
    "C", "R", "R", "U", "C",  # 3-7   Av. Mascarenhas de Morais (2 pistas + ônibus)
    "K", "K",                 # 8-9   Canal do Jordão (o mais difícil)
    "C",                      # 10
    "H", "H",                 # 11-12 prédios altos
    "C", "R",                 # 13-14 Av. Domingos Ferreira (pista de cima)
    "K", "K",                 # 15-16 Canal de Setúbal no meio da avenida
    "R", "C",                 # 17-18 Av. Domingos Ferreira (pista de baixo)
    "H", "H",                 # 19-20 prédios altos
    "C", "R", "C",            # 21-23 Rua dos Navegantes
    "H", "H",                 # 24-25 prédios altos
    "C",                      # 26
    "R",                      # 27    Av. Boa Viagem (carros)
    "B",                      # 28    ciclovia da orla
    "O", "O",                 # 29-30 calçadão da orla (largo): coqueiros em cima, quiosques embaixo
    "U",                      # 31    faixa de ônibus em frente à parada
    "Z",                      # 32    parada de ônibus da orla: a Perna começa aqui
    "A",                      # 33    areia
    "M",                      # 34    mar
]
# Mais rápidos e mais frequentes que na fase 1 (rua: 3 e 1300 ms).
# O AgenteCIncreto.py usa estes valores na fase 2 (VELOCIDADES_FASE).
VELOCIDADES_BOA_VIAGEM = {
    "rua": (4, 950),           # (velocidade, intervalo entre carros em ms)
    "ciclovia": (3, 1150),
    "faixa_onibus": (3, 2400),
}
# 15 moedas no mapa (mais as que sobraram da fase 1) para juntar as 10 do embarque
ITENS_BOA_VIAGEM = {"moeda": 15, "bolo": 4, "camisa": 3, "passaporte": 1,
                    "passagem": 1}  # o VEM já veio da fase 1
# para embarcar no aeroporto: passaporte, passagem e estas moedas na mochila
MOEDAS_PARA_EMBARCAR = 10
# faixas (índices do LAYOUT_BOA_VIAGEM) da Rua dos Navegantes, no meio da fase
FAIXA_PASSAPORTE = 23   # calçada de baixo
FAIXA_PASSAGEM = 21     # calçada de cima, do outro lado da rua


def fase_boa_viagem():
    """Fase 2: Boa Viagem à noite, da parada da orla até o aeroporto."""
    return MapaBoaViagem("BoaViagem", LAYOUT_BOA_VIAGEM, VELOCIDADES_BOA_VIAGEM,
                         itens=ITENS_BOA_VIAGEM)
