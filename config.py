import pygame

# CONFIGURAÇÕES VISUAIS
COR_FUNDO = (17, 17, 17)       # #111111
COR_ELEMENTOS = (255, 255, 255, 60) # Branco com opacidade (0-255)
COR_PAUSE_FORCADO = (255, 0, 0, 60) # Vermelho para pause forçado

# Configuração do texto do Slide (Canto inferior esquerdo)
FONTE_SLIDE = "firacode"       
TAMANHO_FONTE = 24
COR_FONTE = (255, 255, 255)

# CONFIGURAÇÃO DE TECLADO
TECLA_AVANCAR = pygame.K_RIGHT
TECLA_VOLTAR = pygame.K_LEFT
TECLA_PAUSAR = pygame.K_SPACE