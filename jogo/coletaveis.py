"""
coletaveis.py - Itens que a Perna pega pelo mapa, a mochila e a banca do VEM

- Coletavel: um item caído no chão. Pertence à FASE (cada fase cria os seus).
- Mochila: o que o jogador já pegou. Pertence à PARTIDA: passa de uma fase
  para a outra e só zera no game over.
- Banca: a banca de recarga do VEM no ponto de ônibus.

Regras:
- moeda: cumulativa. Na banca, com o VEM, gasta a passagem e o resto fica.
- vem: só existe 1. Sem ele não dá para recarregar.
- bolo: guarda no máximo 3. Com 3 guardados, assim que faltar um coração
  os 3 são comidos e a vida volta. Com a reserva cheia, o bolo fica no chão.
- camisa: ao juntar 3, ganha o 4º coração (para sempre) e +1 vida.
- smoking: só existe 1 (fase 3). Sem ele o segurança não deixa entrar no
  Palais des Festivals, e com ele a Perna aparece de gravata-borboleta.

Os desenhos são feitos por código em "pixels grandes" (2x2), como o mapa.
Para trocar por uma arte pronta, coloque assets/coletaveis/<tipo>.png
(ex.: bolo.png, camisa.png, banca.png) e ela é usada no lugar do desenho.
"""

import math
import os
import pygame

PIXEL = 2
CAMINHO = os.path.dirname(os.path.abspath(__file__))
PASTA_ASSETS = os.path.join(CAMINHO, "assets", "coletaveis")

BOLOS_POR_VIDA = 3           # bolos de rolo para recuperar 1 vida
CAMISAS_PARA_VIDA_EXTRA = 3  # camisas para ganhar o 4º coração
VIDAS_COM_CAMISA = 4         # máximo de corações depois da camisa

# Nome que aparece na tela e quanto cabe na mochila (None = sem limite)
ITENS = {
    "moeda": {"nome": "Moeda", "limite": None},
    "vem": {"nome": "Cartão VEM", "limite": 1},
    "bolo": {"nome": "Bolo de rolo", "limite": BOLOS_POR_VIDA},
    "camisa": {"nome": "Camisa da Pitombeira", "limite": CAMISAS_PARA_VIDA_EXTRA},
    "passaporte": {"nome": "Passaporte", "limite": 1},
    "passagem": {"nome": "Passagem de Avião", "limite": 1},
    "smoking": {"nome": "Smoking", "limite": 1},
}

LARANJA_VEM, BRANCO = (242, 112, 30), (255, 255, 255)


def _px(s, cor, x, y, w=1, h=1):
    s.fill(cor, (x, y, w, h))


def _padrao(s, cor, x0, y0, linhas):
    """Pinta os 'X' de uma lista de strings (um desenho em texto)."""
    for dy, linha in enumerate(linhas):
        for dx, c in enumerate(linha):
            if c == "X":
                _px(s, cor, x0 + dx, y0 + dy)


def _logo_vem(s, x, y, cor=BRANCO):
    """O 'vem' do cartão, com o traço antes e depois (12 x 4)."""
    _padrao(s, cor, x, y, ["X.X", "X.X", "X.X", ".X."])
    _padrao(s, cor, x + 4, y, [".XX", "XXX", "X..", ".XX"])
    _padrao(s, cor, x + 8, y, ["XXXX.", "X.X.X", "X.X.X", "X.X.X"])


# ---------------------------------------------------------------------------
# Desenhos (em "pixels de desenho"; depois são ampliados 2x)
# ---------------------------------------------------------------------------
def _desenho_moeda():
    s = pygame.Surface((12, 12), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (150, 98, 10), (0, 0, 12, 12))
    pygame.draw.ellipse(s, (250, 200, 40), (1, 1, 10, 10))
    pygame.draw.ellipse(s, (214, 156, 18), (3, 3, 6, 6), 1)
    _px(s, (255, 244, 170), 3, 2, 2, 1)
    _px(s, (255, 244, 170), 2, 3, 1, 2)
    _px(s, (214, 156, 18), 5, 4, 2, 4)  # o "1" no meio
    return s


def _desenho_vem():
    s = pygame.Surface((24, 16), pygame.SRCALPHA)
    escuro, claro = (214, 78, 20), (252, 152, 62)
    azul, roxo, contorno = (30, 112, 204), (92, 80, 170), (96, 40, 10)
    s.fill(LARANJA_VEM, (1, 0, 22, 16))
    s.fill(LARANJA_VEM, (0, 1, 24, 14))
    _px(s, claro, 2, 2, 7, 3)
    _px(s, escuro, 12, 1, 5, 4)
    _px(s, escuro, 4, 12, 8, 3)
    _px(s, claro, 14, 11, 4, 3)
    pygame.draw.circle(s, roxo, (20, 9), 5)
    pygame.draw.circle(s, azul, (20, 9), 3)
    _px(s, (250, 200, 160), 19, 8, 2, 2)
    for x, y in ((1, 6), (2, 5), (3, 5), (4, 6), (5, 7), (6, 7), (7, 6),
                 (8, 5), (9, 4), (10, 4), (11, 3), (12, 3), (13, 2)):
        _px(s, azul, x, y)
    _px(s, BRANCO, 11, 2)
    _px(s, (255, 230, 210), 13, 2, 7, 1)  # "vale eletrônico metropolitano"
    _px(s, BRANCO, 1, 12, 3, 1)
    _logo_vem(s, 3, 8)
    _px(s, BRANCO, 15, 11, 5, 1)
    for r in ((1, 0, 22, 1), (1, 15, 22, 1), (0, 1, 1, 14), (23, 1, 1, 14)):
        _px(s, contorno, *r)
    return s


def _desenho_bolo():
    """Fatia de bolo de rolo: espiral de massa e goiabada, num pratinho."""
    s = pygame.Surface((18, 18), pygame.SRCALPHA)
    massa, goiaba, casca = (250, 226, 172), (172, 46, 44), (196, 140, 78)
    contorno = (92, 48, 28)
    pygame.draw.ellipse(s, (150, 150, 160), (0, 13, 18, 5))   # prato
    pygame.draw.ellipse(s, (236, 236, 242), (1, 13, 16, 4))
    pygame.draw.circle(s, contorno, (9, 8), 8)
    pygame.draw.circle(s, casca, (9, 8), 7)
    for raio, cor in ((6, massa), (5, goiaba), (4, massa), (3, goiaba),
                      (2, massa), (1, goiaba)):
        pygame.draw.circle(s, cor, (9, 8), raio)
    # a "ponta" da espiral: corta os anéis para parecer enrolado
    for x, y, cor in ((10, 7, massa), (11, 6, goiaba), (12, 5, massa),
                      (13, 4, goiaba), (14, 3, casca)):
        _px(s, cor, x, y)
    _px(s, (255, 250, 236), 5, 3, 2, 1)  # açúcar brilhando
    _px(s, (255, 250, 236), 4, 4)
    return s


def _desenho_camisa():
    s = pygame.Surface((24, 24), pygame.SRCALPHA)
    amarelo, sombra, brilho = (244, 184, 22), (212, 146, 10), (255, 214, 86)
    contorno, preto = (60, 40, 0), (24, 20, 16)
    corpo = [(9, 3), (5, 4), (1, 8), (3, 12), (6, 10), (6, 22), (17, 22),
             (17, 10), (20, 12), (22, 8), (18, 4), (14, 3), (13, 5), (10, 5)]
    pygame.draw.polygon(s, amarelo, corpo)
    _px(s, sombra, 16, 10, 1, 12)
    _px(s, sombra, 7, 21, 10, 1)
    _px(s, sombra, 3, 11, 3, 1)
    _px(s, sombra, 18, 11, 3, 1)
    _px(s, brilho, 7, 6, 1, 10)
    _px(s, brilho, 3, 8, 2, 1)
    pygame.draw.polygon(s, contorno, corpo, 1)
    _px(s, sombra, 10, 5, 4, 1)              # gola
    _px(s, preto, 9, 7, 6, 1)                # "PITOMBEIRA" em arco
    _px(s, preto, 8, 8)
    _px(s, preto, 15, 8)
    _padrao(s, preto, 7, 10, ["XXXXXXXXX",   # escudo: P e listras
                              "X.XX.X.XX",
                              "X.X.XX.XX",
                              "X.XX.X.XX",
                              "X.X..X.XX",
                              ".XX..X.X.",
                              "..X..XX..",
                              "...XXX..."])
    _px(s, preto, 9, 19, 6, 1)               # "OLINDA"
    return s

def _desenho_passaporte():
    s = pygame.Surface((16, 22), pygame.SRCALPHA)

    contorno = (18, 26, 22)
    capa_escura = (31, 46, 39)
    capa = (46, 68, 57)
    brilho = (74, 102, 88)
    ouro = (218, 178, 72)
    ouro_claro = (248, 218, 120)
    ouro_escuro = (156, 118, 34)

    pygame.draw.rect(s, capa, (2, 1, 12, 20), border_radius=2)

    _px(s, capa_escura, 2, 2, 2, 18) #sombras
    _px(s, capa_escura, 3, 19, 10, 1)
    _px(s, brilho, 4, 2, 9, 1)
    _px(s, brilho, 4, 3, 1, 15)
  
    _px(s, ouro, 6, 5, 6, 1) #linhas e simbolos
    _px(s, ouro_escuro, 7, 7, 4, 1)
    _px(s, ouro, 6, 16, 6, 1)
    _px(s, ouro_escuro, 7, 18, 4, 1)
  
    _px(s, ouro, 8, 9, 2, 1) #brasao
    _px(s, ouro_claro, 7, 10, 4, 1)
    _px(s, ouro, 6, 11, 6, 2)
    _px(s, ouro_escuro, 7, 13, 4, 1)
    _px(s, ouro, 8, 14, 2, 1)

    _px(s, contorno, 3, 0, 10, 1) #contorno externo
    _px(s, contorno, 3, 21, 10, 1)
    _px(s, contorno, 1, 2, 1, 18)
    _px(s, contorno, 14, 2, 1, 18)
    _px(s, contorno, 2, 1)
    _px(s, contorno, 13, 1)
    _px(s, contorno, 2, 20)
    _px(s, contorno, 13, 20)

    return s

def _desenho_passagem():
    s = pygame.Surface((22, 14), pygame.SRCALPHA)

    #cores
    contorno = (25, 23, 20)    
    papel = (248, 238, 218)         
    papel_sombra = (226, 212, 185)   
    vermelho = (198, 48, 32)        
    vermelho_claro = (235, 95, 78)   
    azul_escuro = (28, 45, 84)       
    azul_carimbo = (68, 85, 155)     
    branco = (255, 255, 255)         

    pygame.draw.rect(s, papel, (2, 1, 18, 12), border_radius=1)

    #sombra
    _px(s, papel_sombra, 2, 11, 18, 1)
    _px(s, papel_sombra, 19, 2, 1, 9)

    #bordas
    _px(s, vermelho, 2, 1, 18, 1)   
    _px(s, vermelho, 2, 11, 18, 1)
    _px(s, vermelho, 2, 2, 1, 9)     
    _px(s, vermelho, 19, 2, 1, 9)   

    #linhas e textos
    _px(s, vermelho, 4, 3, 5, 1)   
    _px(s, vermelho, 4, 5, 3, 1)   
    _px(s, vermelho, 11, 3, 4, 1)   
    _px(s, vermelho, 4, 8, 7, 1)    
    _px(s, vermelho, 12, 6, 1, 5)  

    # carimbo
    _px(s, azul_carimbo, 14, 7, 2, 1)
    _px(s, azul_carimbo, 15, 8, 1, 2)
    _px(s, azul_carimbo, 17, 7, 1, 1)  
    _px(s, azul_carimbo, 17, 9, 2, 1)

    #bandeirinha da frança
    _px(s, azul_escuro, 16, 2, 1, 2)
    _px(s, branco, 17, 2, 1, 2)
    _px(s, vermelho_claro, 18, 2, 1, 2)

    # Contorno externo da pixel art
    _px(s, contorno, 3, 0, 16, 1)    # Cima
    _px(s, contorno, 3, 13, 16, 1)   # Baixo
    _px(s, contorno, 1, 2, 1, 10)    # Esquerda
    _px(s, contorno, 20, 2, 1, 10)   # Direita
    _px(s, contorno, 2, 1)           # Cantos
    _px(s, contorno, 19, 1)
    _px(s, contorno, 2, 12)
    _px(s, contorno, 19, 12)

    return s

def _desenho_smoking():
    """Smoking preto no cabide, com camisa branca e gravata-borboleta."""
    s = pygame.Surface((22, 24), pygame.SRCALPHA)
    preto, cinza, contorno = (24, 24, 30), (60, 60, 70), (10, 10, 14)
    branco, vermelho = (245, 245, 245), (200, 30, 40)
    pygame.draw.lines(s, (150, 150, 156), False, [(4, 6), (11, 2), (18, 6)], 1)  # cabide
    _px(s, (150, 150, 156), 10, 0, 2, 2)
    corpo = [(4, 6), (8, 5), (11, 9), (14, 5), (18, 6), (21, 10), (19, 12),
             (18, 11), (18, 23), (4, 23), (4, 11), (3, 12), (1, 10)]
    pygame.draw.polygon(s, preto, corpo)
    pygame.draw.polygon(s, branco, [(8, 6), (14, 6), (11, 16)])   # camisa
    pygame.draw.polygon(s, cinza, [(8, 6), (10, 14), (7, 11)])    # lapela
    pygame.draw.polygon(s, cinza, [(14, 6), (12, 14), (15, 11)])
    _padrao(s, vermelho, 8, 7, ["XX.XX", "XXXXX", "XX.XX"])     # gravata-borboleta
    _px(s, (140, 20, 30), 10, 8)
    for y in (16, 19):                                            # botões
        _px(s, (90, 90, 100), 11, y)
    pygame.draw.polygon(s, contorno, corpo, 1)
    return s


def _desenho_mochila():
    s = pygame.Surface((16, 18), pygame.SRCALPHA)
    couro, escuro, claro = (176, 100, 46), (132, 70, 30), (206, 136, 72)
    contorno = (60, 32, 14)
    pygame.draw.rect(s, contorno, (5, 0, 6, 5), 1, border_radius=2)  # alça
    pygame.draw.rect(s, contorno, (1, 3, 14, 15), border_radius=4)
    pygame.draw.rect(s, couro, (2, 4, 12, 13), border_radius=3)
    _px(s, claro, 3, 5, 1, 6)
    _px(s, escuro, 2, 8, 12, 1)                                       # tampa
    pygame.draw.rect(s, escuro, (4, 10, 8, 6), border_radius=2)       # bolso
    pygame.draw.rect(s, contorno, (4, 10, 8, 6), 1, border_radius=2)
    _px(s, (240, 196, 40), 7, 8, 2, 3)                                # fivela
    return s


def _desenho_banca():
    """Banca de recarga do VEM: quiosque com toldo listrado."""
    s = pygame.Surface((40, 34), pygame.SRCALPHA)
    verde, verde_escuro, verde_claro = (36, 118, 86), (24, 86, 62), (60, 150, 110)
    contorno, interior = (30, 30, 36), (34, 34, 46)
    # placa "RECARGA" no topo
    placa = pygame.Rect(5, 0, 30, 7)
    s.fill((30, 80, 160), placa)
    pygame.draw.rect(s, contorno, placa, 1)
    fonte = pygame.font.Font(None, 10)
    texto = fonte.render("RECARGA", False, BRANCO)
    s.blit(texto, texto.get_rect(center=(placa.centerx, placa.centery + 1)))
    # corpo do quiosque
    corpo = pygame.Rect(2, 11, 36, 22)
    s.fill(verde, corpo)
    _px(s, verde_claro, 3, 12, 1, 20)
    _px(s, verde_escuro, 36, 12, 1, 20)
    # janela com balcão, revistas e a maquininha
    s.fill(interior, (6, 12, 28, 8))
    for x, cor in ((7, (220, 60, 60)), (9, (240, 200, 60)), (11, (80, 160, 220)),
                   (29, (230, 120, 170)), (31, (120, 200, 120))):
        _px(s, cor, x, 14, 2, 5)
    _px(s, (200, 200, 210), 18, 15, 4, 4)                 # maquininha
    _px(s, (90, 200, 120), 19, 16, 2, 1)
    s.fill((150, 98, 52), (5, 20, 30, 2))                  # balcão
    # painel com o logo do VEM
    painel = pygame.Rect(11, 23, 18, 8)
    s.fill(LARANJA_VEM, painel)
    pygame.draw.rect(s, (150, 60, 14), painel, 1)
    _logo_vem(s, 14, 25)
    pygame.draw.rect(s, contorno, corpo, 1)
    # toldo listrado laranja e branco, com a borda ondulada
    for x in range(0, 40, 4):
        cor = LARANJA_VEM if (x // 4) % 2 == 0 else (246, 240, 230)
        s.fill(cor, (x, 7, 4, 4))
        _px(s, cor, x + 1, 11, 2, 1)
    _px(s, contorno, 0, 6, 40, 1)
    return s


DESENHOS = {
    "moeda": _desenho_moeda,
    "vem": _desenho_vem,
    "bolo": _desenho_bolo,
    "camisa": _desenho_camisa,
    "passaporte": _desenho_passaporte,
    "smoking": _desenho_smoking,
    "mochila": _desenho_mochila,
    "banca": _desenho_banca,
    "passagem": _desenho_passagem,
}
_cache = {}


def imagem(tipo):
    """Imagem pronta para a tela (o PNG em assets/coletaveis, se existir)."""
    if tipo not in _cache:
        desenho = DESENHOS[tipo]()
        tamanho = (desenho.get_width() * PIXEL, desenho.get_height() * PIXEL)
        caminho = os.path.join(PASTA_ASSETS, tipo + ".png")
        if os.path.exists(caminho):
            img = pygame.transform.scale(
                pygame.image.load(caminho).convert_alpha(), tamanho)
        else:
            img = pygame.transform.scale(desenho, tamanho)
        _cache[tipo] = img
    return _cache[tipo]


def icone(tipo, altura):
    """A imagem do item reduzida para caber na mochila."""
    chave = (tipo, altura)
    if chave not in _cache:
        img = imagem(tipo)
        largura = round(img.get_width() * altura / img.get_height())
        _cache[chave] = pygame.transform.scale(img, (largura, altura))
    return _cache[chave]


# ---------------------------------------------------------------------------
class Coletavel:
    """Um item no chão do mapa."""

    def __init__(self, tipo, x, y):
        self.tipo = tipo
        self.imagem = imagem(tipo)
        self.rect = self.imagem.get_rect(center=(x, y))
        self.atraso = (x * 7 + y * 3) % 1000  # cada item flutua num ritmo

    def desenhar(self, superficie, camera_y, agora):
        r = self.rect.move(0, -camera_y)
        sombra = pygame.Rect(0, 0, r.w * 2 // 3, 8)
        sombra.center = (r.centerx, r.bottom - 2)
        pygame.draw.ellipse(superficie, (30, 30, 30), sombra)
        flutua = round(math.sin((agora + self.atraso) / 250) * 3) - 4
        img = self.imagem
        if self.tipo == "moeda":  # a moeda gira
            largura = max(4, round(abs(math.cos((agora + self.atraso) / 300)) * r.w))
            img = pygame.transform.scale(img, (largura, r.h))
        superficie.blit(img, img.get_rect(center=(r.centerx, r.centery + flutua)))


# ---------------------------------------------------------------------------
# itens que aparecem no painel da mochila em cada fase (0 = UFPE,
# 1 = Boa Viagem, 2 = Cannes): moeda, bolo e camisa valem nas três
ITENS_POR_FASE = {
    0: ["moeda", "vem", "bolo", "camisa"],
    1: ["moeda", "bolo", "camisa", "passaporte", "passagem"],
    2: ["moeda", "bolo", "camisa", "smoking"],
}


class Mochila:
    """Itens guardados. Fica com o jogador de uma fase para a outra."""

    def __init__(self):
        self.itens = {tipo: 0 for tipo in ITENS}
        self.camisa_usada = False  # já virou o 4º coração?
        self.fonte = pygame.font.SysFont(None, 30)

    def quantidade(self, tipo):
        return self.itens[tipo]

    def tem(self, tipo, quantidade=1):
        return self.itens[tipo] >= quantidade

    def cabe(self, tipo):
        if tipo == "camisa" and self.camisa_usada:
            return False
        limite = ITENS[tipo]["limite"]
        return limite is None or self.itens[tipo] < limite

    def adicionar(self, tipo):
        """Guarda o item. Devolve False se não couber (ele fica no chão)."""
        if not self.cabe(tipo):
            return False
        self.itens[tipo] += 1
        return True

    def gastar(self, tipo, quantidade):
        self.itens[tipo] -= quantidade

    def aplicar_efeitos(self, vidas):
        """Bolo e camisa viram vida. Devolve os avisos para mostrar na tela."""
        avisos = []
        if not self.camisa_usada and self.tem("camisa", CAMISAS_PARA_VIDA_EXTRA):
            self.camisa_usada = True
            vidas.maximo = VIDAS_COM_CAMISA
            vidas.ganhar_vida()
            avisos.append("Camisa da Pitombeira! Você ganhou uma vida extra!")
        if self.tem("bolo", BOLOS_POR_VIDA) and vidas.quantidade < vidas.maximo:
            self.itens["bolo"] = 0
            vidas.ganhar_vida()
            avisos.append("Bolo de rolo! Você recuperou uma vida!")
        return avisos

    def _slots(self, numero_fase):
        """(tipo, texto) de cada espaço do painel da mochila.
        Só aparece o que serve na fase atual (ver ITENS_POR_FASE)."""
        textos = {
            "moeda": str(self.itens["moeda"]),
            "vem": "OK" if self.tem("vem") else "-",
            "bolo": f"{self.itens['bolo']}/{BOLOS_POR_VIDA}",
            "camisa": "OK" if self.camisa_usada
            else f"{self.itens['camisa']}/{CAMISAS_PARA_VIDA_EXTRA}",
            "passaporte": "OK" if self.tem("passaporte") else "-",
            "passagem": "OK" if self.tem("passagem") else "-",
            "smoking": "OK" if self.tem("smoking") else "-",
        }
        tipos = ITENS_POR_FASE.get(numero_fase, list(textos))
        return [(tipo, textos[tipo]) for tipo in tipos]

    def largura_painel(self, numero_fase):
        """Largura do painel na tela (o aviso do jogo fica do lado dele)."""
        return 70 + 92 * len(self._slots(numero_fase))

    def desenhar(self, tela, numero_fase):
        """Painel no canto inferior esquerdo com o que está guardado."""
        altura_icone = 30
        slots = self._slots(numero_fase)
        x, y = 16, tela.get_height() - 16 - 52
        painel = pygame.Rect(x, y, self.largura_painel(numero_fase), 52)
        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        pygame.draw.rect(fundo, (20, 16, 32, 190), fundo.get_rect(), border_radius=10)
        pygame.draw.rect(fundo, (255, 255, 255, 70), fundo.get_rect(), 2, border_radius=10)
        tela.blit(fundo, painel)
        mochila = icone("mochila", 40)
        tela.blit(mochila, mochila.get_rect(midleft=(x + 12, painel.centery)))
        cx = x + 70
        for tipo, texto in slots:
            img = icone(tipo, altura_icone)
            if not self.itens[tipo]:  # ainda não tem: ícone apagado
                img = img.copy()
                img.set_alpha(70)
            pos = img.get_rect(midleft=(cx, painel.centery))
            tela.blit(img, pos)
            rotulo = self.fonte.render(texto, True, BRANCO)
            tela.blit(rotulo, rotulo.get_rect(midleft=(pos.right + 5, painel.centery)))
            cx += 92


# ---------------------------------------------------------------------------
class Banca:
    """Banca de recarga do VEM no ponto de ônibus (o mapa diz onde fica)."""

    def __init__(self, rect):
        self.imagem = imagem("banca")
        self.rect = self.imagem.get_rect(midbottom=rect.midbottom)
        self.zona = self.rect.inflate(90, 70)  # "chegar perto" é entrar aqui

    def perto(self, rect_jogador):
        return self.zona.colliderect(rect_jogador)

    def desenhar(self, superficie, camera_y):
        superficie.blit(self.imagem, self.rect.move(0, -camera_y))


def desenhar_balao(tela, texto, ponta, fonte):
    """Balãozinho de fala com a ponta encostando em `ponta` (x, y na tela)."""
    img = fonte.render(texto, True, (30, 30, 40))
    caixa = img.get_rect().inflate(28, 18)
    caixa.midbottom = (ponta[0], ponta[1] - 12)
    caixa.clamp_ip(tela.get_rect().inflate(-10, -10))
    px = max(caixa.left + 16, min(ponta[0], caixa.right - 16))
    rabo = [(px - 9, caixa.bottom - 2), (px + 9, caixa.bottom - 2),
            (px, caixa.bottom + 12)]
    pygame.draw.rect(tela, (30, 30, 40), caixa.inflate(4, 4), border_radius=12)
    pygame.draw.polygon(tela, (30, 30, 40), [(x, y + 2) for x, y in rabo])
    pygame.draw.rect(tela, (255, 252, 240), caixa, border_radius=10)
    pygame.draw.polygon(tela, (255, 252, 240), rabo)
    tela.blit(img, img.get_rect(center=caixa.center))
