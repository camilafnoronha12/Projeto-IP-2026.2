import pygame

class Vidas:
    def __init__(self):
        self.quantidade = 3
        self.maximo = 3          # vira 4 com a camisa da Pitombeira
        self.tempo_dano =-2000
        self.tempo_protecao = 2000

    def perder_vida(self):
        tempo_atual = pygame.time.get_ticks()
        if tempo_atual - self.tempo_dano >= self.tempo_protecao:
            if self.quantidade > 0:
               self.quantidade -= 1
               self.tempo_dano = tempo_atual
               return True
        return False

    def ganhar_vida(self):
        """+1 coração, sem passar do máximo. Devolve False se já estava cheio."""
        if self.quantidade < self.maximo:
            self.quantidade += 1
            return True
        return False

    def acabou(self):
        return self.quantidade == 0

    def desenhar(self, tela):
        # corações cheios para as vidas que tem, apagados para as que perdeu
        for i in range(self.maximo):
            cor = (255, 0, 0) if i < self.quantidade else (90, 40, 40)
            x = 30 + i * 40
            y = 30
            pygame.draw.circle(tela, cor,(x-5, y), 8)
            pygame.draw.circle(tela, cor, (x+5, y), 8)
            pygame.draw.polygon(tela, cor, [(x-13, y+3), (x+13, y+3),(x, y+17)])
