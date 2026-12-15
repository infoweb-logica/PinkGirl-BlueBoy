
import pygame
import sys

pygame.init()

# CONFIGURAÇÕES
LARGURA = 1000
ALTURA = 600
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("OBBY DUO")

RELOGIO = pygame.time.Clock()
FONTE = pygame.font.SysFont("Arial", 25, bold=True)
GRANDE = pygame.font.SysFont("Arial", 48, bold=True)

# CORES
FUNDO = (25, 28, 48)
BRANCO = (255, 255, 255)
AZUL = (50, 150, 255)
ROSA = (255, 80, 150)
VERMELHO = (230, 55, 55)
VERDE = (70, 220, 130)
AMARELO = (255, 210, 60)
CINZA = (100, 110, 140)

# FASES: plataformas, obstáculos e posição da chegada
fases = [
    {
        "nome": "Fase 1 - Começando",
        "plataformas": [
            (0, 520, 1000, 80),
            (180, 440, 120, 20),
            (370, 370, 120, 20),
            (570, 440, 120, 20),
            (760, 360, 120, 20)
        ],
        "perigos": []
    },
    {
        "nome": "Fase 2 - Cuidado!",
        "plataformas": [
            (0, 520, 160, 80),
            (250, 520, 150, 80),
            (490, 520, 160, 80),
            (750, 520, 250, 80),
            (170, 430, 90, 20),
            (410, 410, 90, 20),
            (660, 430, 90, 20)
        ],
        "perigos": [
            (175, 495, 65, 25),
            (415, 495, 65, 25),
            (665, 495, 65, 25)
        ]
    },
    {
        "nome": "Fase 3 - Saltos Difíceis",
        "plataformas": [
            (0, 520, 130, 80),
            (220, 450, 100, 20),
            (390, 370, 100, 20),
            (570, 450, 100, 20),
            (750, 350, 100, 20),
            (900, 520, 100, 80)
        ],
        "perigos": [
            (135, 500, 75, 20),
            (330, 500, 55, 20),
            (500, 500, 65, 20),
            (680, 500, 60, 20),
            (860, 500, 40, 20)
        ]
    },
    {
        "nome": "Fase 4 - Não Caia!",
        "plataformas": [
            (0, 520, 100, 80),
            (180, 450, 90, 20),
            (340, 380, 90, 20),
            (510, 450, 90, 20),
            (680, 350, 90, 20),
            (850, 430, 150, 20)
        ],
        "perigos": [
            (105, 500, 70, 20),
            (275, 500, 60, 20),
            (440, 500, 60, 20),
            (610, 500, 60, 20),
            (780, 500, 60, 20)
        ]
    },
    {
        "nome": "Fase 5 - Desafio Final",
        "plataformas": [
            (0, 520, 90, 80),
            (160, 440, 80, 20),
            (310, 360, 80, 20),
            (460, 430, 80, 20),
            (610, 330, 80, 20),
            (760, 410, 80, 20),
            (900, 520, 100, 80)
        ],
        "perigos": [
            (95, 500, 60, 20),
            (245, 500, 60, 20),
            (395, 500, 60, 20),
            (545, 500, 60, 20),
            (695, 500, 60, 20),
            (845, 500, 50, 20)
        ]
    }
]

# JOGADORES
class Jogador:
    def __init__(self, x, cor, controles):
        self.x = x
        self.y = 460
        self.cor = cor
        self.controles = controles
        self.vel_y = 0
        self.velocidade = 5
        self.pulando = False
        self.chegou = False
        self.pontos = 0

        self.rect = pygame.Rect(x, self.y, 35, 45)

    def reiniciar(self, x):
        self.x = x
        self.y = 460
        self.vel_y = 0
        self.rect.topleft = (self.x, self.y)
        self.pulando = False
        self.chegou = False

    def atualizar(self, teclas, plataformas, perigos):
        if self.chegou:
            return

        dx = 0

        if teclas[self.controles[0]]:
            dx = -self.velocidade

        if teclas[self.controles[1]]:
            dx = self.velocidade

        # MOVIMENTO HORIZONTAL
        self.x += dx
        self.rect.x = self.x

        # GRAVIDADE
        self.vel_y += 0.7
        self.rect.y += self.vel_y

        # COLISÃO COM PLATAFORMAS
        for p in plataformas:
            plataforma = pygame.Rect(p)

            if self.rect.colliderect(plataforma):
                if self.vel_y > 0 and self.rect.bottom - self.vel_y <= plataforma.top + 3:
                    self.rect.bottom = plataforma.top
                    self.vel_y = 0
                    self.pulando = False

        self.y = self.rect.y
        self.x = self.rect.x

        # PULO
        if teclas[self.controles[2]] and not self.pulando:
            self.vel_y = -13
            self.pulando = True

        # CAIU OU TOCOU EM UM PERIGO
        for perigo in perigos:
            if self.rect.colliderect(pygame.Rect(perigo)):
                self.reiniciar(40 if self.cor == AZUL else 90)
                return

        if self.rect.top > ALTURA:
            self.reiniciar(40 if self.cor == AZUL else 90)

        # LIMITES DA TELA
        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(LARGURA, self.rect.right)
        self.x = self.rect.x

        # CHEGADA
        if self.rect.right >= 965:
            self.chegou = True

    def desenhar(self):
        pygame.draw.rect(TELA, self.cor, self.rect, border_radius=8)


# CONTROLES: esquerda, direita, pulo
jogador1 = Jogador(
    40, AZUL,
    (pygame.K_a, pygame.K_d, pygame.K_w)
)

jogador2 = Jogador(
    90, ROSA,
    (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP)
)

fase_atual = 0
esperando = False
tempo_transicao = 0
jogo_finalizado = False


while True:
    RELOGIO.tick(60)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

            if jogo_finalizado and evento.key == pygame.K_r:
                fase_atual = 0
                jogador1.pontos = 0
                jogador2.pontos = 0
                jogador1.reiniciar(40)
                jogador2.reiniciar(90)
                jogo_finalizado = False

    TELA.fill(FUNDO)

    if not jogo_finalizado:
        fase = fases[fase_atual]

        plataformas = fase["plataformas"]
        perigos = fase["perigos"]

        # CENÁRIO
        for p in plataformas:
            pygame.draw.rect(TELA, CINZA, p, border_radius=5)

        for perigo in perigos:
            pygame.draw.rect(TELA, VERMELHO, perigo, border_radius=4)

        # LINHA DE CHEGADA
        pygame.draw.rect(TELA, AMARELO, (950, 280, 12, 240))
        pygame.draw.polygon(
            TELA, VERDE,
            [(940, 280), (980, 280), (960, 305)]
        )

        # ATUALIZAÇÃO
        teclas = pygame.key.get_pressed()

        if not esperando:
            jogador1.atualizar(teclas, plataformas, perigos)
            jogador2.atualizar(teclas, plataformas, perigos)

        # DESENHO DOS JOGADORES
        jogador1.desenhar()
        jogador2.desenhar()

        # INTERFACE
        titulo = FONTE.render(fase["nome"], True, BRANCO)
        TELA.blit(titulo, (350, 25))

        TELA.blit(FONTE.render(
            f"Azul: {jogador1.pontos} pontos", True, AZUL
        ), (30, 25))

        TELA.blit(FONTE.render(
            f"Rosa: {jogador2.pontos} pontos", True, ROSA
        ), (30, 55))

        if jogador1.chegou and jogador2.chegou and not esperando:
            if jogador1.x > jogador2.x:
                pass


            if jogador1.chegou and jogador2.chegou:
                jogador1.pontos += 1
                esperando = True
                tempo_transicao = pygame.time.get_ticks()

        # AVANÇO DE FASE
        if esperando:
            mensagem = FONTE.render(
                "FASE CONCLUÍDA!", True, AMARELO
            )
            TELA.blit(mensagem, (390, 200))

            if pygame.time.get_ticks() - tempo_transicao > 1800:
                fase_atual += 1
                esperando = False
                vencedor_fase = None

                jogador1.reiniciar(40)
                jogador2.reiniciar(90)

                if fase_atual >= len(fases):
                    jogo_finalizado = True

    else:
        TELA.fill(FUNDO)

        TELA.blit(
            GRANDE.render("OBBY DUO CONCLUÍDO!", True, AMARELO),
            (220, 180)
        )

        resultado = FONTE.render(
            f"Azul: {jogador1.pontos} | Rosa: {jogador2.pontos}",
            True, BRANCO
        )
        TELA.blit(resultado, (350, 280))

        if jogador1.pontos > jogador2.pontos:
            vencedor = "JOGADOR AZUL VENCEU!"
        elif jogador2.pontos > jogador1.pontos:
            vencedor = "JOGADOR ROSA VENCEU!"
        else:
            vencedor = "EMPATE!"

        TELA.blit(
            FONTE.render(vencedor, True, VERDE),
            (350, 340)
        )

        TELA.blit(
            FONTE.render("Pressione R para jogar novamente", True, BRANCO),
            (300, 420)
        )

    pygame.display.update()
