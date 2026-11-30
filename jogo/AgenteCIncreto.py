import pygame
import os
import random
import mapa
from vidas import Vidas

pygame.init()
LARGURA, ALTURA = 1366, 720
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Agente CIncreto")
relogio = pygame.time.Clock()
CAMINHO = os.path.dirname(os.path.abspath(__file__))
PASTA_ASSETS = os.path.join(CAMINHO, "assets")
DEBUG_HITBOX = False

# ---------- FASE ----------
# O desenho das faixas (LAYOUT_UFPE) fica no mapa.py; a velocidade dos inimigos fica aqui
VELOCIDADES = {
    "rua": (3, 1300),       # (velocidade, intervalo entre carros em ms)
    "ciclovia": (2, 1600),  # (velocidade, intervalo entre bicicletas em ms)
}
ALTURA_MAPA = len(mapa.LAYOUT_UFPE) * mapa.ALTURA_FAIXA

# multiplica o intervalo de surgimento: maior = mais espaço entre inimigos
FATOR_INTERVALO = 1.3
# espaço livre mínimo (px) entre dois inimigos da mesma faixa
FOLGA_MINIMA = 80
MAPA_RECT = pygame.Rect(0, 0, LARGURA, ALTURA_MAPA)

VELOCIDADE_CAMERA = 0.3   # quanto a câmera sobe sozinha por frame depois do 1º passo
# de 0 a 1: quanto menor, mais devagar a câmera acompanha o jogador
SUAVIZACAO_CAMERA = 0.08
CAMERA_INICIAL = float(ALTURA_MAPA - ALTURA)  # começa mostrando o fundo

# ---------- MENU ----------
capa = pygame.image.load(os.path.join(
    PASTA_ASSETS, "capa", "capa_agente_cincretov1.png")).convert()
# ajusta à altura da janela mantendo a proporção
largura_capa = int(capa.get_width() * ALTURA / capa.get_height())
capa = pygame.transform.scale(capa, (largura_capa, ALTURA))
capa_rect = capa.get_rect(center=(LARGURA // 2, ALTURA // 2))
fonte_menu = pygame.font.SysFont(None, 48)
fonte_titulo = pygame.font.SysFont(None, 96)
fonte_dica = pygame.font.SysFont(None, 32)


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
    def __init__(self, y, direcao, velocidade, imagem):
        # vira a imagem para o lado em que ele anda
        self.imagem = imagem if direcao > 0 else pygame.transform.flip(
            imagem, True, False)
        self.rect = self.imagem.get_rect(centery=y)
        # nasce num extremo da tela, para ir até o outro lado
        self.rect.x = -self.rect.w if direcao > 0 else LARGURA
        self.direcao = direcao
        self.velocidade = velocidade

    def mover(self):
        self.rect.x += self.direcao * self.velocidade

    def saiu(self):
        return self.rect.right < 0 or self.rect.left > LARGURA

    def desenhar(self, superficie, camera_y):
        superficie.blit(self.imagem, self.rect.move(0, -camera_y))


class Faixa:
    def __init__(self, y, direcao, velocidade, intervalo, imagem):
        self.y, self.direcao, self.velocidade = y, direcao, velocidade
        self.intervalo = intervalo  # intervalo entre os inimigos surgindo
        self.imagem = imagem
        self.proximo = 0            # quando nasce o próximo

    def gerar(self, agora, inimigos):
        if agora >= self.proximo:
            inimigos.append(Inimigo(self.y, self.direcao,
                            self.velocidade, self.imagem))
            # randomiza para os inimigos surgirem de forma irregular
            espera = random.randint(
                int(self.intervalo * 0.7), int(self.intervalo * 1.5))
            # nunca mais colados que a folga mínima, para sempre dar para passar
            espera_minima = (self.imagem.get_width() + FOLGA_MINIMA) \
                / self.velocidade * 1000 / 60
            self.proximo = agora + max(espera, int(espera_minima))


def carregar_bicicleta():
    img = pygame.image.load(os.path.join(
        PASTA_ASSETS, "bicicleta_1.png")).convert_alpha()
    return pygame.transform.scale(img, (90, 70))


def carregar_carro():
    caminho = os.path.join(PASTA_ASSETS, "carro_1.png")
    if os.path.exists(caminho):
        img = pygame.image.load(caminho).convert_alpha()
        return pygame.transform.scale(img, (130, 58))
    # carro provisório, desenhado por código, até existir o carro_1.png
    img = pygame.Surface((130, 58), pygame.SRCALPHA)
    pygame.draw.rect(img, (200, 50, 50), (0, 16, 130, 34), border_radius=8)
    pygame.draw.rect(img, (170, 40, 40), (28, 2, 66, 26), border_radius=8)
    pygame.draw.rect(img, (160, 210, 240), (36, 7, 24, 16))
    pygame.draw.rect(img, (160, 210, 240), (64, 7, 24, 16))
    pygame.draw.circle(img, (20, 20, 20), (26, 50), 8)
    pygame.draw.circle(img, (20, 20, 20), (104, 50), 8)
    return img


IMAGENS_INIMIGO = {
    "bicicleta": carregar_bicicleta(),
    "carro": carregar_carro(),
}


def criar_faixas(fase):
    """Cria as Faixas de inimigos nos lugares que o mapa indica."""
    return [Faixa(y, direcao, velocidade, intervalo * FATOR_INTERVALO,
                  IMAGENS_INIMIGO[tipo])
            for y, direcao, velocidade, intervalo, tipo in fase.faixas_inimigos()]


class Jogador:
    QUADROS_POR_PASSO = 6  # a cada 6 frames do jogo troca o quadro da animação
    HITBOX_PE_CABELUDO = (16, 36, 37, 25)

    def __init__(self, x, y):
        parado = self.carregar("perna_cabeluda.png")
        andando = self.carregar_folha("perna_andando.png") or [parado]
        # o sprite original olha para a direita; a esquerda é o espelho
        self.imagens = {
            "direita": {"parado": parado, "andando": andando},
            "esquerda": {
                "parado": pygame.transform.flip(parado, True, False),
                "andando": [pygame.transform.flip(q, True, False) for q in andando],
            },
        }
        self.olhando = "direita"  # ao subir ou descer, mantém o último lado
        self.passo = 0            # conta os frames em que ele está andando
        self.imagem = parado
        self.rect = self.imagem.get_rect(topleft=(x, y))
        self.velocidade = 5
        self.eixo = "x"  # último eixo em que ele andou

    @property
    def hitbox(self):
        dx, dy, w, h = self.HITBOX_PE_CABELUDO  # era self.HITBOX_PE
        if self.olhando == "esquerda":  # sprite espelhado: espelha o deslocamento
            dx = self.rect.w - dx - w
        return pygame.Rect(self.rect.x + dx, self.rect.y + dy, w, h)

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


def nova_partida():
    """Monta a fase do zero: mapa, jogador no começo, faixas e inimigos vazios."""
    fase = mapa.fase_ufpe()
    fase.velocidades = VELOCIDADES  # vale a velocidade do jogo, não a do mapa
    return fase, Jogador(*fase.posicao_inicial()), criar_faixas(fase), []


fase, jogador, FAIXAS, inimigos = nova_partida()
# o mapa inteiro é desenhado uma vez só; a câmera mostra um pedaço dele
CAMINHO_MAPA = os.path.join(PASTA_ASSETS, "mapa", "mapa_ufpe.png")
mundo = pygame.Surface((LARGURA, ALTURA_MAPA))
if os.path.exists(CAMINHO_MAPA):
    desenho = pygame.image.load(CAMINHO_MAPA).convert()
    mundo.blit(pygame.transform.scale(desenho, (LARGURA, ALTURA_MAPA)), (0, 0))
else:
    fase.desenhar(mundo)
camera_y = CAMERA_INICIAL
camera_ativa = False
estado = "menu"  # "menu", "jogo", "pausa", "morte" ou "vitoria"
selecionada = 0  # opção destacada nas telas de pausa e de morte
botoes = []      # retângulos das opções desenhadas, para o mouse
inicio_pausa = 0
vidas = Vidas()

OPCOES_PAUSA = ["Continuar", "Voltar ao menu"]
OPCOES_MORTE = ["Jogar novamente", "Voltar ao menu"]


def desenhar_jogo():
    cam = int(camera_y)
    tela.blit(mundo, (0, -cam))
    for i in inimigos:
        i.desenhar(tela, cam)
    # na proteção depois de perder uma vida, o jogador pisca
    agora = pygame.time.get_ticks()
    protegido = agora - vidas.tempo_dano < vidas.tempo_protecao
    if not (protegido and estado == "jogo") or (agora // 100) % 2 == 0:
        jogador.desenhar(tela, cam)
    vidas.desenhar(tela)
    if DEBUG_HITBOX:  # (novo)
        pygame.draw.rect(tela, (255, 0, 0), jogador.hitbox.move(0, -cam), 2)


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
    """Navega pelas opções com teclado ou mouse; devolve o índice confirmado."""
    global selecionada
    if evento.type == pygame.KEYDOWN:
        if evento.key in (pygame.K_UP, pygame.K_w):
            selecionada = (selecionada - 1) % quantidade
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            selecionada = (selecionada + 1) % quantidade
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return selecionada
    elif evento.type == pygame.MOUSEMOTION:
        for n, botao in enumerate(botoes):
            if botao.collidepoint(evento.pos):
                selecionada = n
    elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        for n, botao in enumerate(botoes):
            if botao.collidepoint(evento.pos):
                selecionada = n
                return n
    return None


def mudar_estado(novo):
    global estado, selecionada
    estado = novo
    selecionada = 0
    botoes.clear()


def iniciar_partida():
    global fase, jogador, FAIXAS, inimigos, camera_y, camera_ativa, vidas
    fase, jogador, FAIXAS, inimigos = nova_partida()
    camera_y, camera_ativa = CAMERA_INICIAL, False
    vidas = Vidas()
    mudar_estado("jogo")


def pausar():
    global inicio_pausa
    inicio_pausa = pygame.time.get_ticks()
    mudar_estado("pausa")


def continuar():
    # empurra o próximo surgimento de cada faixa pelo tempo parado,
    # para os inimigos não aparecerem todos de uma vez ao voltar
    duracao = pygame.time.get_ticks() - inicio_pausa
    for f in FAIXAS:
        f.proximo += duracao
    vidas.tempo_dano += duracao  # a proteção também fica parada durante a pausa
    mudar_estado("jogo")


rodando = True
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif estado == "menu":
            if evento.type == pygame.KEYDOWN:
                iniciar_partida()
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

    elif estado == "jogo":
        teclas = pygame.key.get_pressed()
        pos_antes = jogador.rect.topleft
        jogador.mover(teclas, fase)
        if jogador.rect.topleft != pos_antes:
            camera_ativa = True

        agora = pygame.time.get_ticks()
        for f in FAIXAS:
            f.gerar(agora, inimigos)
        for i in inimigos:
            i.mover()
        inimigos = [i for i in inimigos if not i.saiu()]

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
            jogador.hitbox.colliderect(i.rect.inflate(-10, -10))
            for i in inimigos)
        # perder_vida() devolve False durante a proteção de 2 s depois de um dano
        if (engolido or atingido) and vidas.perder_vida():
            if vidas.acabou():
                mudar_estado("morte")
            else:  # ainda tem vida: volta ao começo da fase
                jogador.rect.topleft = fase.posicao_inicial()
                camera_y = CAMERA_INICIAL
                camera_ativa = False
        if estado == "jogo" and fase.chegou_no_fim(jogador.rect):
            mudar_estado("vitoria")

        desenhar_jogo()

    elif estado == "pausa":
        desenhar_tela_pausa()

    elif estado == "morte":
        desenhar_tela_morte()

    else:  # vitoria
        desenhar_jogo()
        escurecer_tela((0, 0, 0, 150))
        texto_com_sombra("Fase concluída!", fonte_titulo,
                         (LARGURA // 2, ALTURA // 2 - 40))
        texto_com_sombra("Pressione qualquer tecla para voltar ao menu",
                         fonte_menu, (LARGURA // 2, ALTURA // 2 + 40))

    pygame.display.flip()
    relogio.tick(60)
pygame.quit()
