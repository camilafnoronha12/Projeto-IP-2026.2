import pygame
FRASE_INTRO = "Há algum tempo, num campus não tão distante..."
TEXTO = [  # cada item é um parágrafo (quebra automática); "" = linha em branco
    "EPISÓDIO I",
    "PASSAGEM PARA BOA VIAGEM",
    "",
    "A perna cabeluda se levantou e agora está andando pelas ruas do Recife! "
    "Ela irá embarcar em uma longa jornada para receber seu devido reconhecimento. "
    "O objetivo? Ir até Cannes e pegar o que é seu por direito: o prêmio de melhor ator!",
    "",
    "Ela quer a sua ajuda para chegar até lá. Guie-a para que não seja machucada "
    "pelos obstáculos e consiga andar pelo Recife de forma segura!",
    "",
    "O primeiro passo é chegar até o bairro de Boa Viagem. Ela sairá do Centro de "
    "Informática da UFPE e você, caro jogador, terá que ajudá-la a coletar 5 moedas "
    "e a adquirir um cartão VEM!",
    "Após isso, recarregue o VEM na banca e embarque no ônibus!",
]

# narração que aparece depois do vídeo do ônibus, antes da fase 2
FRASE_INTRO_FASE2 = "Pouco tempo depois, numa praia não tão distante..."
TEXTO_FASE2 = [
    "EPISÓDIO II",
    "RUMO A CANNES",
    "",
    "Você conseguiu guiar a perna cabeluda até Boa Viagem! "
    "Mas a jornada ainda não acabou, e daqui em diante os desafios serão mais difíceis.",
    "",
    "Agora você terá que ajudá-la a coletar um passaporte e uma passagem de avião. "
    "Só com os dois ela poderá embarcar no avião rumo a Cannes!",
    "",
    "Cuidado com os ônibus e com o canal: na água, só dá para atravessar em cima dos troncos!",
]

# narração que aparece depois do vídeo do avião, antes da fase 3
FRASE_INTRO_FASE3 = "Algumas horas depois, numa riviera não tão distante..."
TEXTO_FASE3 = [
    "EPISÓDIO III",
    "O TAPETE VERMELHO",
    "",
    "A perna cabeluda desembarcou em Cannes! O Palais des Festivals está logo ali, "
    "mas esta é a parte mais difícil da jornada.",
    "",
    "Atravesse o porto e a marina pulando nos iates, e cuidado com os trens, as "
    "lambretas e as limusines da Croisette!",
    "",
    "O segurança só deixa entrar quem estiver bem vestido: encontre o smoking "
    "antes de chegar ao tapete vermelho. O prêmio de melhor ator está esperando!",
]
# AJUSTES
COR_TEXTO = (255, 216, 0)
COR_INTRO = (75, 190, 255)
VELOCIDADE = 0.9     # pixels por quadro na base da tela: maior = mais rápido
INTRO_QUADROS = 300   # duração da frase azul (60 quadros = 1 segundo)
LARGURA_TEXTO = 760   # largura máxima de uma linha na base da tela (px)
INCLINACAO = 0.3
# altura da tela onde o texto começa a esmaecer (0 = topo)...
FADE_INICIO = 0.55
FADE_FIM = 0.3        # ...e onde some de vez


def quebrar_linhas(texto, fonte, largura_max):
    linhas, atual = [], ""
    for palavra in texto.split():
        tentativa = f"{atual} {palavra}".strip()
        if fonte.size(tentativa)[0] <= largura_max:
            atual = tentativa
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    linhas.append(atual)
    return linhas


class Narracao:
    def __init__(self, tela, texto=TEXTO, frase_intro=FRASE_INTRO):
        self.tela = tela
        self.largura, self.altura = tela.get_size()
        self.fonte = pygame.font.SysFont(None, 56)
        self.fonte_dica = pygame.font.SysFont(None, 28)
        self.espaco = int(self.fonte.get_linesize() * 1.25)  # entre linhas
        self.dist = self.altura / INCLINACAO  # distância do horizonte à base
        self.horizonte = self.altura - self.dist  # acima da tela se < 1
        self.intro = [self.fonte.render(linha, True, COR_INTRO)
                      for linha in quebrar_linhas(
                          frase_intro, self.fonte, self.largura - 200)]
        # None = linha em branco
        self.linhas = [
            self.fonte.render(linha, True, COR_TEXTO) if linha else None
            for paragrafo in texto
            for linha in quebrar_linhas(paragrafo, self.fonte, LARGURA_TEXTO)]
        self.quadro = 0

    def reiniciar(self):
        self.quadro = 0

    def desenhar(self):
        self.quadro += 1
        self.tela.fill((0, 0, 0))
        if self.quadro < INTRO_QUADROS:
            self._desenhar_intro()
        else:
            self._desenhar_texto()
        dica = self.fonte_dica.render(
            "ENTER para pular", True, (110, 110, 110))
        self.tela.blit(dica, dica.get_rect(
            bottomright=(self.largura - 20, self.altura - 15)))
        return self._terminou()

    def _desenhar_intro(self):
        # aparece em 1 s, fica parada e some no último segundo
        alfa = min(self.quadro, INTRO_QUADROS - self.quadro, 60) * 255 // 60
        y = (self.altura - len(self.intro) * self.espaco) // 2
        for img in self.intro:
            img.set_alpha(alfa)
            self.tela.blit(img, img.get_rect(midtop=(self.largura // 2, y)))
            y += self.espaco

    def _profundidade(self, n):

        return ((self.quadro - INTRO_QUADROS) * VELOCIDADE
                - self.espaco * (n + 1))

    def _escala(self, profundidade):
        # perspectiva: 1 na base da tela, encolhe conforme se afasta
        return self.dist / (self.dist + profundidade)

    def _y(self, escala):
        # altura da linha na tela: a base fica embaixo e o horizonte lá em cima
        return self.horizonte + self.dist * escala

    def _desenhar_texto(self):
        for n, img in enumerate(self.linhas):
            p = self._profundidade(n)
            if img is None or p < -self.espaco:  # em branco ou abaixo da tela
                continue
            esc = self._escala(p)
            y = self._y(esc)
            topo, base = FADE_FIM * self.altura, FADE_INICIO * self.altura
            if y <= topo:  # já sumiu lá em cima
                continue
            w, h = img.get_size()
            # num plano inclinado a altura encolhe mais que a largura (esc²);
            # assim o espaço entre as linhas e o tamanho delas encolhem juntos
            menor = pygame.transform.smoothscale(
                img, (max(1, int(w * esc)), max(1, int(h * esc * esc))))
            menor.set_alpha(int(255 * min(1, (y - topo) / (base - topo))))
            self.tela.blit(menor, menor.get_rect(
                center=(self.largura // 2, int(y))))

    def _terminou(self):
        if self.quadro < INTRO_QUADROS:
            return False
        ultima = self._profundidade(len(self.linhas) - 1)
        if ultima <= 0:  # a última linha ainda não passou pela base da tela
            return False
        return self._y(self._escala(ultima)) <= FADE_FIM * self.altura
