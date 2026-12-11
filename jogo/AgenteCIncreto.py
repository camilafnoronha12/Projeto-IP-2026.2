# antes de iniciar essa versão lembre de instalar o opencv-python com o comando <<pip install pygame opencv-python>>
import pygame
import math
import os
import random
import mapa
import fase_boa_viagem
import fase_cannes
from vidas import Vidas
from coletaveis import Coletavel, Mochila, Banca, desenhar_balao
import narracao as textos_narracao  # outro nome: "narracao" já é a narração do começo
from narracao import Narracao, TEXTO_FASE2, FRASE_INTRO_FASE2
from sons import Sons
from video import Video

pygame.mixer.pre_init(44100, -16, 2, 512)  # menos atraso nos efeitos
pygame.init()
LARGURA, ALTURA = 1366, 720
# SCALED mantém o jogo em 1366x720 e o pygame amplia para a tela (tela cheia)
tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED)
pygame.display.set_caption("Agente CIncreto")
relogio = pygame.time.Clock()
sons = Sons()
CAMINHO = os.path.dirname(os.path.abspath(__file__))
PASTA_ASSETS = os.path.join(CAMINHO, "assets")
DEBUG_HITBOX = False
# inimigos grandes batem no CORPO da Perna, não só no pé (mais difícil de escapar)
INIMIGOS_GRANDES = ("onibus",)

# FASE
# O desenho das faixas (LAYOUT_UFPE) fica no mapa.py; a velocidade dos inimigos fica aqui
VELOCIDADES = {
    "rua": (3, 1300),       # (velocidade, intervalo entre carros em ms)
    "ciclovia": (2, 1600),  # (velocidade, intervalo entre bicicletas em ms)
    "faixa_onibus": (2, 3200),  # (velocidade, intervalo entre ônibus em ms)
}
# as próximas fases entram aqui, na ordem
FASES = [mapa.fase_ufpe, fase_boa_viagem.fase_boa_viagem, fase_cannes.fase_cannes]
# fases mais difíceis trocam algumas velocidades (o número é a posição em FASES)
VELOCIDADES_FASE = {
    # fase 2: carros, bikes e ônibus mais rápidos
    1: fase_boa_viagem.VELOCIDADES_BOA_VIAGEM,
    # fase 3: Croisette e Rue d'Antibes ainda mais rápidas
    2: fase_cannes.VELOCIDADES_CANNES,
}
# vídeo que toca ao terminar cada fase (o número é a posição em FASES)
VIDEOS_TRANSICAO = {
    0: "transicao_fase1.mp4",  # ônibus: fase 1 (UFPE) -> fase 2 (Boa Viagem)
    1: "transicao_fase2.mp4",  # avião: fase 2 (Boa Viagem) -> fase 3
    2: "video_final.mp4",      # final: fase 3 (Cannes) -> tela de vitória
}

# multiplica o intervalo de surgimento: maior = mais espaço entre inimigos
FATOR_INTERVALO = 1.4
# espaço livre mínimo (px) entre dois inimigos da mesma faixa
FOLGA_MINIMA = 80

VELOCIDADE_CAMERA = 0.3   # quanto a câmera sobe sozinha por frame depois do 1º passo
# de 0 a 1: quanto menor, mais devagar a câmera acompanha o jogador
SUAVIZACAO_CAMERA = 0.08
DURACAO_AVISO = 2500      # ms que um aviso ("+1 vida!") fica na tela

# MENU
capa = pygame.image.load(os.path.join(
    PASTA_ASSETS, "capa", "capa_agente_cincretov1.png")).convert()
# ajusta à altura da janela mantendo a proporção
largura_capa = int(capa.get_width() * ALTURA / capa.get_height())
capa = pygame.transform.scale(capa, (largura_capa, ALTURA))
capa_rect = capa.get_rect(center=(LARGURA // 2, ALTURA // 2))
fonte_menu = pygame.font.SysFont(None, 48)
fonte_titulo = pygame.font.SysFont(None, 96)
fonte_dica = pygame.font.SysFont(None, 32)
fonte_vitoria = pygame.font.SysFont(None, 150)


def texto_com_sombra(texto, fonte, centro, cor=(255, 255, 255)):
    sombra = fonte.render(texto, True, (0, 0, 0))
    frente = fonte.render(texto, True, cor)
    pos = frente.get_rect(center=centro)
    tela.blit(sombra, pos.move(3, 3))
    tela.blit(frente, pos)
    return pos


def desenhar_menu():
    tela.fill((18, 14, 32))  # cor das faixas laterais
    tela.blit(capa, capa_rect)
    # texto piscando: visível 600 ms, escondido 400 ms
    if pygame.time.get_ticks() % 1000 < 600:
        texto_com_sombra("Pressione qualquer tecla para iniciar",
                         fonte_menu, (LARGURA // 2, ALTURA - 60))


class Inimigo:
    def __init__(self, y, direcao, velocidade, imagem, tipo=""):
        self.tipo = tipo  # "carro", "bicicleta", "onibus"...
        # caixas de batida próprias do desenho (as limusines têm teto e carroceria)
        caixas = CAIXAS_INIMIGO.get(imagem, [])
        # vira a imagem para o lado em que ele anda
        self.imagem = imagem if direcao > 0 else pygame.transform.flip(
            imagem, True, False)
        self.rect = self.imagem.get_rect(centery=y)
        if direcao < 0:  # desenho espelhado: espelha as caixas também
            caixas = [pygame.Rect(self.rect.w - c.right, c.y, c.w, c.h) for c in caixas]
        self.caixas_desenho = caixas
        # nasce num extremo da tela, para ir até o outro lado
        self.rect.x = -self.rect.w if direcao > 0 else LARGURA
        self.direcao = direcao
        self.velocidade = velocidade

    def mover(self):
        self.rect.x += self.direcao * self.velocidade

    def saiu(self):
        return self.rect.right < 0 or self.rect.left > LARGURA

    def caixas(self):
        """Onde o inimigo bate. Sem caixas próprias, usa o desenho inteiro
        (um pouco menor, como antes)."""
        if self.caixas_desenho:
            return [c.move(self.rect.topleft) for c in self.caixas_desenho]
        return [self.rect.inflate(-10, -10)]

    def desenhar(self, superficie, camera_y):
        superficie.blit(self.imagem, self.rect.move(0, -camera_y))


class Faixa:
    def __init__(self, y, direcao, velocidade, intervalo, imagens, tipo=""):
        self.y, self.direcao, self.velocidade = y, direcao, velocidade
        self.tipo = tipo
        self.intervalo = intervalo  # intervalo entre os inimigos surgindo
        self.imagens = imagens      # modelos possíveis: cada inimigo sorteia um
        self.proximo = 0            # quando nasce o próximo

    def gerar(self, agora, inimigos):
        if agora >= self.proximo:
            imagem = random.choice(self.imagens)  # um modelo por inimigo
            inimigos.append(Inimigo(self.y, self.direcao,
                            self.velocidade, imagem, self.tipo))
            # randomiza para os inimigos surgirem de forma irregular
            espera = random.randint(
                int(self.intervalo * 0.7), int(self.intervalo * 1.5))
            # nunca mais colados que a folga mínima, para sempre dar para passar
            espera_minima = (imagem.get_width() + FOLGA_MINIMA) \
                / self.velocidade * 1000 / 60
            self.proximo = agora + max(espera, int(espera_minima))


def carregar_bicicleta():
    img = pygame.image.load(os.path.join(
        PASTA_ASSETS, "bicicleta_1.png")).convert_alpha()
    return pygame.transform.scale(img, (90, 70))


def carregar_carros():
    nomes = sorted(n for n in os.listdir(PASTA_ASSETS)
                   if n.startswith("carro_") and n.endswith(".png"))
    return [pygame.transform.scale(
        pygame.image.load(os.path.join(PASTA_ASSETS, n)).convert_alpha(),
        (130, 58)) for n in nomes]


IMAGENS_INIMIGO = {
    "bicicleta": [carregar_bicicleta()],
    "carro": carregar_carros(),
    "onibus": [fase_boa_viagem.imagem_onibus()],
}
# fase 3: os veículos desenhados pelo Lucas (assets/limu_*.png e lambreta.png)
IMAGENS_INIMIGO["limusine"] = fase_cannes.carregar_limusines(PASTA_ASSETS)
IMAGENS_INIMIGO["lambreta"] = fase_cannes.carregar_lambreta(PASTA_ASSETS)
# limusines: uma caixa de batida no teto e outra na carroceria (em vez do desenho inteiro)
CAIXAS_INIMIGO = {img: fase_cannes.caixas_da_limusine(img)
                  for img in IMAGENS_INIMIGO["limusine"]}


def criar_faixas(fase):
    """Cria as Faixas de inimigos nos lugares que o mapa indica."""
    return [Faixa(y, direcao, velocidade, intervalo * FATOR_INTERVALO,
                  IMAGENS_INIMIGO[tipo], tipo)
            for y, direcao, velocidade, intervalo, tipo in fase.faixas_inimigos()]


class Jogador:
    QUADROS_POR_PASSO = 6  # a cada 6 frames do jogo troca o quadro da animação
    HITBOX_PE_CABELUDO = (16, 36, 37, 25)

    def __init__(self, x, y):
        parado = self.carregar("perna_cabeluda.png")
        andando = self.carregar_folha("perna_andando.png") or [parado]
        self.poses = {"normal": self.montar_poses(parado, andando)}
        # fase 3: com o smoking, a Perna vai de cartola e gravata-borboleta
        if os.path.exists(os.path.join(PASTA_ASSETS, "perna_cabeluda_terno.png")):
            terno = self.carregar("perna_cabeluda_terno.png")
            # sem a folha andando de terno, ela dá um balancinho ao andar
            balanco = pygame.Surface(terno.get_size(), pygame.SRCALPHA)
            balanco.blit(terno, (0, -2))
            andando_terno = (self.carregar_folha("perna_andando_terno.png")
                             or [terno, balanco])
            self.poses["terno"] = self.montar_poses(terno, andando_terno)
        self.roupa = "normal"     # "terno" depois de pegar o smoking
        self.olhando = "direita"  # ao subir ou descer, mantém o último lado
        self.passo = 0            # conta os frames em que ele está andando
        self.imagem = parado
        self.rect = self.imagem.get_rect(topleft=(x, y))
        self.velocidade = 5
        self.eixo = "x"  # último eixo em que ele andou

    @staticmethod
    def montar_poses(parado, andando):
        """O sprite original olha para a direita; a esquerda é o espelho."""
        return {
            "direita": {"parado": parado, "andando": andando},
            "esquerda": {
                "parado": pygame.transform.flip(parado, True, False),
                "andando": [pygame.transform.flip(q, True, False) for q in andando],
            },
        }

    @property
    def imagens(self):
        return self.poses.get(self.roupa, self.poses["normal"])

    @property
    def hitbox(self):
        dx, dy, w, h = self.HITBOX_PE_CABELUDO
        if self.olhando == "esquerda":  # sprite espelhado: espelha o deslocamento
            dx = self.rect.w - dx - w
        return pygame.Rect(self.rect.x + dx, self.rect.y + dy, w, h)

    @property
    def corpo(self):
        """Metade de baixo da perna + o pé, usada contra inimigos grandes (ônibus).
        Não usa a pontinha de cima da perna: encostar só a ponta não tira vida."""
        dx, w = 20, 21  # onde fica a perna dentro do desenho de 60x60
        topo = 30       # de onde a área começa (0 = pontinha de cima da perna)
        if self.olhando == "esquerda":
            dx = self.rect.w - dx - w
        perna = pygame.Rect(self.rect.x + dx, self.rect.y + topo, w, 56 - topo)
        return perna.union(self.hitbox)

    @staticmethod
    def carregar(nome):
        imagem = pygame.image.load(os.path.join(
            PASTA_ASSETS, nome)).convert_alpha()
        return pygame.transform.scale(imagem, (60, 60))

    @staticmethod
    def carregar_folha(nome, quadros=4):
        """Lê uma folha com os quadros lado a lado; None se o arquivo não existir."""
        caminho = os.path.join(PASTA_ASSETS, nome)
        if not os.path.exists(caminho):
            return None
        folha = pygame.image.load(caminho).convert_alpha()
        largura = folha.get_width() // quadros
        return [pygame.transform.scale(
            folha.subsurface((i * largura, 0, largura, folha.get_height())),
            (60, 60)) for i in range(quadros)]

    def mover(self, teclas, fase):
        x0, y0 = self.rect.topleft  # posição antes de mover
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.rect.x -= self.velocidade
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.rect.x += self.velocidade
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            self.rect.y -= self.velocidade
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            self.rect.y += self.velocidade
        self.rect.clamp_ip(MAPA_RECT)
        # sem diagonal
        dx, dy = self.rect.x - x0, self.rect.y - y0
        if dx and dy:
            if self.eixo == "x":
                self.rect.y = y0
            else:
                self.rect.x = x0
        elif dx:
            self.eixo = "x"
        elif dy:
            self.eixo = "y"
        # árvores, postes, prédio etc. bloqueiam: volta para onde estava
        if fase.bloqueia(self.hitbox):
            self.rect.topleft = (x0, y0)

        # animação: anda quando saiu do lugar, volta ao sprite parado quando para
        dx, dy = self.rect.x - x0, self.rect.y - y0
        if dx:
            self.olhando = "direita" if dx > 0 else "esquerda"
        poses = self.imagens[self.olhando]
        if dx or dy:
            self.passo += 1
            quadros = poses["andando"]
            self.imagem = quadros[(
                self.passo // self.QUADROS_POR_PASSO) % len(quadros)]
        else:
            self.passo = 0
            self.imagem = poses["parado"]

    def desenhar(self, superficie, camera_y):
        superficie.blit(self.imagem, self.rect.move(0, -camera_y))


def montar_mundo(fase):
    """O mapa inteiro é desenhado uma vez só; a câmera mostra um pedaço dele."""
    altura = len(fase.faixas) * mapa.ALTURA_FAIXA
    superficie = pygame.Surface((LARGURA, altura))
    caminho = os.path.join(PASTA_ASSETS, "mapa",
                           f"mapa_{fase.nome.lower()}.png")
    if os.path.exists(caminho):
        desenho = pygame.image.load(caminho).convert()
        superficie.blit(pygame.transform.scale(
            desenho, (LARGURA, altura)), (0, 0))
    else:
        fase.desenhar(superficie)
    return superficie


def carregar_fase(numero):

    global numero_fase, fase, jogador, FAIXAS, inimigos, itens, banca, mundo
    global ALTURA_MAPA, MAPA_RECT, CAMERA_INICIAL, camera_y, camera_ativa, recarregado
    global canal, perigos
    numero_fase = numero
    fase = FASES[numero]()
    # vale a velocidade do jogo; a fase pode ter as suas (VELOCIDADES_FASE)
    fase.velocidades = {**VELOCIDADES, **VELOCIDADES_FASE.get(numero, {})}
    ALTURA_MAPA = len(fase.faixas) * mapa.ALTURA_FAIXA
    MAPA_RECT = pygame.Rect(0, 0, LARGURA, ALTURA_MAPA)
    CAMERA_INICIAL = float(ALTURA_MAPA - ALTURA)  # começa mostrando o fundo
    jogador = Jogador(*fase.posicao_inicial())
    FAIXAS, inimigos = criar_faixas(fase), []
    itens = [Coletavel(tipo, x, y)
             for tipo, x, y in fase.posicoes_coletaveis()]
    banca = Banca(fase.banca) if fase.banca else None
    mundo = montar_mundo(fase)
    # troncos do canal (só existe na fase 2)
    canal = fase.criar_canal() if hasattr(fase, "criar_canal") else None
    # trem e frevo (só existem na fase 3)
    perigos = fase.criar_perigos() if hasattr(fase, "criar_perigos") else []
    camera_y, camera_ativa = CAMERA_INICIAL, False
    recarregado = False  # o VEM já foi recarregado nesta fase?


estado = "menu"  # "menu", "narracao", "video", "narracao_fase", "jogo", "pausa", "morte" ou "vitoria"
video = None
proxima_fase_pendente = None
selecionada = 0  # opção destacada nas telas de pausa e de morte
botoes = []      # retângulos das opções desenhadas, para o mouse
inicio_pausa = 0
vidas = Vidas()
mochila = Mochila()
aviso, fim_aviso = "", 0  # mensagem rápida no alto da tela e até quando aparece
dica_embarque = ""        # o que falta para embarcar/entrar (aparece num balão)
carregar_fase(0)
narracao = Narracao(tela)
# narração que abre cada fase (o número é a posição em FASES);
# a fase 1 não entra aqui porque já tem a narração do menu
NARRACOES_FASE = {
    1: Narracao(tela, TEXTO_FASE2, FRASE_INTRO_FASE2),  # fase 2 (Boa Viagem)
}
# fase 3 (Cannes): a narração é opcional. Se o narracao.py tiver TEXTO_FASE3
# (e FRASE_INTRO_FASE3), ela passa antes da fase; se não tiver, a fase começa direto.
if hasattr(textos_narracao, "TEXTO_FASE3"):
    if hasattr(textos_narracao, "FRASE_INTRO_FASE3"):
        NARRACOES_FASE[2] = Narracao(tela, textos_narracao.TEXTO_FASE3,
                                     textos_narracao.FRASE_INTRO_FASE3)
    else:
        NARRACOES_FASE[2] = Narracao(tela, textos_narracao.TEXTO_FASE3)
narracao_atual = None     # narração que está passando na tela
fase_da_narracao = None   # fase que começa quando ela acabar
sons.musica("menu")

OPCOES_PAUSA = ["Continuar", "Voltar ao menu"]
OPCOES_MORTE = ["Jogar novamente", "Voltar ao menu"]
fonte_balao = pygame.font.SysFont(None, 28)

# TELA CHEIA
BOTAO_TELA_CHEIA = pygame.Rect(LARGURA - 56, 12, 44, 44)
tela_cheia = False


def alternar_tela_cheia():
    global tela_cheia
    pygame.display.toggle_fullscreen()
    tela_cheia = not tela_cheia


def desenhar_fundo_botao(botao):
    """Desenha o quadrado do botão e devolve a cor do ícone (amarelo com o mouse em cima)."""
    em_cima = botao.collidepoint(pygame.mouse.get_pos())
    fundo = pygame.Surface(botao.size, pygame.SRCALPHA)
    pygame.draw.rect(fundo, (20, 16, 32, 220 if em_cima else 160),
                     fundo.get_rect(), border_radius=8)
    pygame.draw.rect(fundo, (255, 255, 255, 120), fundo.get_rect(), 2,
                     border_radius=8)
    tela.blit(fundo, botao)
    return (255, 220, 80) if em_cima else (255, 255, 255)


def desenhar_botao_tela_cheia():
    cor = desenhar_fundo_botao(BOTAO_TELA_CHEIA)
    # ícone: quatro cantos que apontam para dentro (entrar) ou para fora (sair)
    cx, cy = BOTAO_TELA_CHEIA.center
    distancia, sentido = (5, 1) if tela_cheia else (12, -1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * distancia, cy + sy * distancia
            pygame.draw.line(tela, cor, (x, y), (x + sx * sentido * 7, y), 3)
            pygame.draw.line(tela, cor, (x, y), (x, y + sy * sentido * 7), 3)


# SOM
# fica à esquerda do botão de tela cheia (o canto esquerdo é das vidas)
BOTAO_MUDO = BOTAO_TELA_CHEIA.move(-(BOTAO_TELA_CHEIA.width + 8), 0)


def desenhar_botao_mudo():
    cor = desenhar_fundo_botao(BOTAO_MUDO)
    # ícone: alto-falante com ondas (som ligado) ou com um X (mudo)
    cx, cy = BOTAO_MUDO.center
    pygame.draw.polygon(tela, cor, [
        (cx - 14, cy - 5), (cx - 8, cy - 5), (cx, cy - 12),
        (cx, cy + 12), (cx - 8, cy + 5), (cx - 14, cy + 5)])
    if sons.mudo:
        pygame.draw.line(tela, cor, (cx + 5, cy - 6), (cx + 15, cy + 6), 3)
        pygame.draw.line(tela, cor, (cx + 5, cy + 6), (cx + 15, cy - 6), 3)
    else:
        # duas ondas em arco (linhas ligando pontos do arco ficam sem falhas)
        for raio in (8, 14):
            pontos = [(cx - 1 + raio * math.cos(a / 10),
                       cy + raio * math.sin(a / 10)) for a in range(-7, 8)]
            pygame.draw.lines(tela, cor, False, pontos, 3)


def avisar(texto):
    global aviso, fim_aviso
    aviso, fim_aviso = texto, pygame.time.get_ticks() + DURACAO_AVISO


def plural(n, palavra):
    return f"{n} {palavra}" if n == 1 else f"{n} {palavra}s"


def texto_da_banca():
    """O que a banca diz depende do que o jogador trouxe."""
    if recarregado:
        return "VEM recarregado! Agora é só pegar o ônibus."
    faltam = fase.passagem - mochila.quantidade("moeda")
    if not mochila.tem("vem") and faltam > 0:
        return f"Cadê seu cartão VEM? E ainda faltam {plural(faltam, 'moeda')}!"
    if not mochila.tem("vem"):
        return "Cadê seu cartão VEM? Sem ele não tem recarga!"
    return f"Faltam {plural(faltam, 'moeda')} para a passagem!"


def desenhar_jogo():
    cam = int(camera_y)
    agora = pygame.time.get_ticks()
    tela.blit(mundo, (0, -cam))
    for i in inimigos:
        i.desenhar(tela, cam)
    for p in perigos:  # trem e paparazzi (fase 3)
        p.desenhar(tela, cam)
    # fase à noite: escurece tudo o que foi desenhado até aqui e acende as luzes
    # (troncos, itens e a Perna vêm depois, para continuarem fáceis de ver)
    if hasattr(fase, "desenhar_noite"):
        fase.desenhar_noite(tela, cam)
    if canal:
        canal.desenhar(tela, cam)
    for item in itens:
        item.desenhar(tela, cam, agora)
    if banca:
        banca.desenhar(tela, cam)
    # na proteção depois de perder uma vida, o jogador pisca
    protegido = agora - vidas.tempo_dano < vidas.tempo_protecao
    if not (protegido and estado == "jogo") or (agora // 100) % 2 == 0:
        jogador.desenhar(tela, cam)
        # de smoking para o tapete vermelho: sem o desenho da Perna de terno,
        # a gravata-borboleta é desenhada por cima
        if mochila.tem("smoking") and "terno" not in jogador.poses:
            fase_cannes.desenhar_smoking(tela, jogador.rect.move(0, -cam),
                                         jogador.olhando)

    # desenha a hitbox do jogador para facilitar os testes
    if DEBUG_HITBOX:
        pygame.draw.rect(tela, (255, 0, 0), jogador.hitbox.move(0, -cam), 2)
        pygame.draw.rect(tela, (0, 200, 255), jogador.corpo.move(0, -cam), 1)
        for i in inimigos:  # caixas de batida dos inimigos
            for c in i.caixas():
                pygame.draw.rect(tela, (255, 220, 0), c.move(0, -cam), 1)

    if banca and banca.perto(jogador.rect):
        desenhar_balao(tela, texto_da_banca(), (banca.rect.centerx,
                                                banca.rect.top - cam), fonte_balao)
    elif dica_embarque:
        desenhar_balao(tela, dica_embarque,
                       (jogador.rect.centerx, jogador.rect.top - cam), fonte_balao)
    vidas.desenhar(tela)
    mochila.desenhar(tela, numero_fase)
    if agora < fim_aviso:
        # embaixo, no espaço ao lado da mochila, para não cobrir o ponto e a banca
        fim_painel = 16 + mochila.largura_painel(numero_fase)
        texto_com_sombra(aviso, fonte_menu, ((fim_painel + LARGURA) // 2, ALTURA - 42),
                         (255, 220, 80))


def escurecer_tela(cor):
    veu = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    veu.fill(cor)
    tela.blit(veu, (0, 0))


def desenhar_opcoes(opcoes, y_inicial):
    botoes.clear()
    for n, texto in enumerate(opcoes):
        escolhida = n == selecionada
        rotulo = f"> {texto} <" if escolhida else texto
        cor = (255, 220, 80) if escolhida else (255, 255, 255)
        pos = texto_com_sombra(rotulo, fonte_menu,
                               (LARGURA // 2, y_inicial + n * 70), cor)
        botoes.append(pos.inflate(60, 20))


def desenhar_tela_pausa():
    desenhar_jogo()
    escurecer_tela((0, 0, 0, 170))
    texto_com_sombra("Pausado", fonte_titulo,
                     (LARGURA // 2, ALTURA // 2 - 130))
    desenhar_opcoes(OPCOES_PAUSA, ALTURA // 2 - 10)
    texto_com_sombra("ESC continua  |  setas ou W/S escolhem  |  ENTER confirma",
                     fonte_dica, (LARGURA // 2, ALTURA - 50))


def desenhar_tela_morte():
    desenhar_jogo()
    escurecer_tela((110, 0, 0, 170))
    texto_com_sombra("Você morreu!", fonte_titulo,
                     (LARGURA // 2, ALTURA // 2 - 130), (255, 90, 90))
    desenhar_opcoes(OPCOES_MORTE, ALTURA // 2 - 10)
    texto_com_sombra("Setas ou W/S escolhem  |  ENTER confirma",
                     fonte_dica, (LARGURA // 2, ALTURA - 50))


def escolher_opcao(evento, quantidade):
    # Navega pelas opções com teclado ou mouse; devolve o índice confirmado.
    global selecionada
    if evento.type == pygame.KEYDOWN:
        if evento.key in (pygame.K_UP, pygame.K_w):
            selecionada = (selecionada - 1) % quantidade
            sons.tocar("selecionar")
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            selecionada = (selecionada + 1) % quantidade
            sons.tocar("selecionar")
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            sons.tocar("confirmar")
            return selecionada
    elif evento.type == pygame.MOUSEMOTION:
        for n, botao in enumerate(botoes):
            if botao.collidepoint(evento.pos) and selecionada != n:
                selecionada = n
                sons.tocar("selecionar")
    elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        for n, botao in enumerate(botoes):
            if botao.collidepoint(evento.pos):
                selecionada = n
                sons.tocar("confirmar")
                return n
    return None


def mudar_estado(novo):
    global estado, selecionada
    estado = novo
    selecionada = 0
    botoes.clear()
    if novo == "menu":
        sons.musica("menu")
    elif novo == "video":
        sons.musica("transicao")  # os vídeos não têm áudio: toca a trilha por cima
    elif novo == "narracao_fase":
        sons.musica("menu")  # mesma música da narração do começo
    elif novo == "jogo":
        sons.musica("jogo")  # ao voltar da pausa, continua de onde parou
    elif novo == "morte":
        sons.musica(None)
        sons.tocar("morte")
    elif novo == "vitoria":
        sons.musica(None)
        sons.tocar("vitoria")


def iniciar_partida():
    global vidas, mochila, fim_aviso
    vidas = Vidas()
    mochila = Mochila()
    fim_aviso = 0
    carregar_fase(0)
    mudar_estado("jogo")


def ir_para_fase(proxima):
    """Vai para a fase seguinte (ou para a vitória, se não houver).
    Se a fase tiver narração de abertura, a narração passa antes."""
    global narracao_atual, fase_da_narracao
    if proxima is None:
        mudar_estado("vitoria")
    elif proxima in NARRACOES_FASE:
        narracao_atual = NARRACOES_FASE[proxima]
        fase_da_narracao = proxima
        narracao_atual.reiniciar()
        mudar_estado("narracao_fase")
    else:
        comecar_fase(proxima)


def comecar_fase(numero):
    """Carrega a fase e já começa a jogar."""
    carregar_fase(numero)
    avisar(f"Fase {numero_fase + 1}!")
    sons.tocar("fase")
    mudar_estado("jogo")


def iniciar_video(nome, proxima):
    """Toca o vídeo de transição; a próxima fase só carrega quando ele acaba."""
    global video, proxima_fase_pendente
    video = Video(os.path.join(PASTA_ASSETS, "videos", nome),
                  (LARGURA, ALTURA))
    # se não conseguir abrir o vídeo, não trava o jogo: segue direto
    if video.terminou:
        print("[VIDEO] Não foi possível abrir",
              nome, "- seguindo sem o vídeo.")
        video = None
        ir_para_fase(proxima)
        return
    proxima_fase_pendente = proxima
    mudar_estado("video")


def finalizar_video():
    """Encerra o vídeo (no fim ou ao pular) e vai para a próxima fase."""
    global video, proxima_fase_pendente
    if video is not None:
        video.parar()
        video = None
    proxima, proxima_fase_pendente = proxima_fase_pendente, None
    ir_para_fase(proxima)


def proxima_fase():
    """Chamada quando o jogador embarca: toca a transição (se houver) e segue.
    Depois da última fase da lista, vai para a vitória."""
    proxima = numero_fase + 1 if numero_fase + 1 < len(FASES) else None
    if numero_fase in VIDEOS_TRANSICAO:
        iniciar_video(VIDEOS_TRANSICAO[numero_fase], proxima)
    else:
        ir_para_fase(proxima)


def pausar():
    global inicio_pausa
    inicio_pausa = pygame.time.get_ticks()
    sons.pausar_musica()
    mudar_estado("pausa")


def continuar():
    global fim_aviso
    # empurra o próximo surgimento de cada faixa pelo tempo parado,
    # para os inimigos não aparecerem todos de uma vez ao voltar
    duracao = pygame.time.get_ticks() - inicio_pausa
    for f in FAIXAS:
        f.proximo += duracao
    vidas.tempo_dano += duracao  # a proteção também fica parada durante a pausa
    fim_aviso += duracao         # e o aviso na tela também
    sons.continuar_musica()
    mudar_estado("jogo")


rodando = True
while rodando:
    for evento in pygame.event.get():
        # tela cheia: tecla F11 ou clique no botão do canto superior direito
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
            alternar_tela_cheia()
            continue
        if (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
                and BOTAO_TELA_CHEIA.collidepoint(evento.pos)):
            alternar_tela_cheia()
            continue
        # tecla M ou clique no botão do alto-falante liga/desliga todo o som
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
            sons.alternar_mudo()
            continue
        if (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
                and BOTAO_MUDO.collidepoint(evento.pos)):
            sons.alternar_mudo()
            continue

        if evento.type == pygame.QUIT:
            rodando = False
        elif estado == "menu":
            if evento.type == pygame.KEYDOWN:
                sons.tocar("confirmar")
                narracao.reiniciar()
                mudar_estado("narracao")
        elif estado == "narracao":
            if evento.type == pygame.KEYDOWN and evento.key in (
                    pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                iniciar_partida()
        elif estado == "video":
            if evento.type == pygame.KEYDOWN and evento.key in (
                    pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                finalizar_video()
        elif estado == "narracao_fase":
            if evento.type == pygame.KEYDOWN and evento.key in (
                    pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                comecar_fase(fase_da_narracao)
        elif estado == "jogo":
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                pausar()
        elif estado == "pausa":
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                continuar()
            else:
                opcao = escolher_opcao(evento, len(OPCOES_PAUSA))
                if opcao == 0:
                    continuar()
                elif opcao == 1:
                    mudar_estado("menu")
        elif estado == "morte":
            opcao = escolher_opcao(evento, len(OPCOES_MORTE))
            if opcao == 0:
                iniciar_partida()
            elif opcao == 1:
                mudar_estado("menu")
        elif estado == "vitoria":
            if evento.type == pygame.KEYDOWN:
                mudar_estado("menu")

    if estado == "menu":
        desenhar_menu()

    elif estado == "narracao":
        if narracao.desenhar():
            iniciar_partida()

    elif estado == "video":
        if video is not None and video.desenhar(tela):
            finalizar_video()

    elif estado == "narracao_fase":
        if narracao_atual.desenhar():
            comecar_fase(fase_da_narracao)

    elif estado == "jogo":
        agora = pygame.time.get_ticks()
        teclas = pygame.key.get_pressed()
        pos_antes = jogador.rect.topleft
        jogador.roupa = "terno" if mochila.tem("smoking") else "normal"
        jogador.mover(teclas, fase)
        if jogador.rect.topleft != pos_antes:
            camera_ativa = True

        for f in FAIXAS:
            f.gerar(agora, inimigos)
        for i in inimigos:
            i.mover()
        inimigos = [i for i in inimigos if not i.saiu()]

        # canal (fase 2): em cima do tronco a Perna anda junto; na água, perde vida
        afogado = False
        if canal:
            canal.atualizar()
            if canal.na_agua(jogador.hitbox):
                passo = canal.tronco_embaixo(jogador.hitbox)
                if passo is None:
                    afogado = True
                else:
                    jogador.rect.x += passo
                    jogador.rect.clamp_ip(MAPA_RECT)

        # trem (perde vida) e frevo (só enfeite)
        atropelado_trem = False
        for p in perigos:
            p.atualizar()
            if p.atingiu(jogador.hitbox):
                atropelado_trem = True

        # a câmera só começa a subir depois do primeiro passo do jogador
        if camera_ativa:
            camera_y -= VELOCIDADE_CAMERA
            alvo_camera = jogador.rect.centery - ALTURA // 2
            if alvo_camera < camera_y:
                camera_y += (alvo_camera - camera_y) * SUAVIZACAO_CAMERA
            camera_y = max(0, camera_y)

        # a câmera engoliu o jogador ou um inimigo o atingiu
        engolido = jogador.rect.top > camera_y + ALTURA
        atingido = any(
            (jogador.corpo if i.tipo in INIMIGOS_GRANDES else jogador.hitbox)
            .collidelist(i.caixas()) != -1
            for i in inimigos) or atropelado_trem
        # perder_vida() devolve False durante a proteção de 2 s depois de um dano
        if (engolido or atingido or afogado) and vidas.perder_vida():
            if vidas.acabou():
                mudar_estado("morte")
            else:  # ainda tem vida: volta ao começo da fase (a mochila fica)
                sons.tocar("dano")
                jogador.rect.topleft = fase.posicao_inicial()
                camera_y = CAMERA_INICIAL
                camera_ativa = False

        # pega os itens em que encostou; se não couber na mochila, fica no chão
        corpo = jogador.rect.inflate(-16, -16)
        for item in [i for i in itens if corpo.colliderect(i.rect)]:
            if mochila.adicionar(item.tipo):
                itens.remove(item)
                sons.tocar("moeda" if item.tipo == "moeda" else "item")
                if item.tipo == "vem":
                    avisar("Você pegou o cartão VEM!")
                elif item.tipo == "passaporte":
                    avisar("Você pegou o passaporte!")
                elif item.tipo == "passagem":
                    avisar("Você pegou a passagem de avião!")
                elif item.tipo == "smoking":
                    avisar("A Perna vestiu o smoking!")
        # bolos de rolo e camisas que completaram viram vida
        for texto in mochila.aplicar_efeitos(vidas):
            avisar(texto)
            sons.tocar("vida")

        # recarga automática: basta chegar perto da banca com VEM e moedas
        if (banca and not recarregado and banca.perto(jogador.rect)
                and mochila.tem("vem") and mochila.tem("moeda", fase.passagem)):
            mochila.gastar("moeda", fase.passagem)
            recarregado = True
            sons.tocar("recarga")

        # o ônibus só leva quem recarregou o VEM
        # fase 3: o segurança do Palais só deixa entrar de smoking
        dica_embarque = ""
        if estado == "jogo" and fase.chegou_no_fim(jogador.rect):
            if hasattr(fase, "pode_entrar"):
                if fase.pode_entrar(mochila):
                    proxima_fase()
                else:
                    dica_embarque = fase.dica_entrada(mochila)
            elif recarregado or not banca:
                proxima_fase()
            else:
                dica_embarque = "Recarregue o VEM na banca antes de embarcar!"

        desenhar_jogo()

    elif estado == "pausa":
        desenhar_tela_pausa()

    elif estado == "morte":
        desenhar_tela_morte()

    else:  # vitoria (só chega aqui depois da última fase)
        desenhar_jogo()
        escurecer_tela((0, 110, 0, 170))  # verde, como o vermelho da morte
        texto_com_sombra("Você venceu!", fonte_vitoria,
                         (LARGURA // 2, ALTURA // 2 - 80), (255, 215, 0))
        texto_com_sombra("Parabéns, você zerou o jogo!", fonte_menu,
                         (LARGURA // 2, ALTURA // 2 + 30))
        texto_com_sombra("Pressione qualquer tecla para voltar ao menu",
                         fonte_dica, (LARGURA // 2, ALTURA - 50))

    desenhar_botao_tela_cheia()
    desenhar_botao_mudo()
    pygame.display.flip()
    relogio.tick(60)
pygame.quit()
