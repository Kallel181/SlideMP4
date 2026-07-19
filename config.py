import pygame

# Esta função configura globalmente os valores com base no tema escolhido
def aplicar_tema(modo="dark"):
    global COR_FUNDO, COR_ELEMENTOS, COR_PAUSE_FORCADO, FONTE_SLIDE, TAMANHO_FONTE, COR_FONTE
    
    # Configuração comum de Texto
    FONTE_SLIDE = "firacode"       
    TAMANHO_FONTE = 24

    if modo == "light":
        # TEMA CLARO
        COR_FUNDO = (240, 240, 240)          # Fundo quase branco
        COR_ELEMENTOS = (0, 0, 0, 60)        # Ícones/Barras em preto com opacidade
        COR_PAUSE_FORCADO = (220, 20, 60, 80) # Vermelho escuro para pause
        COR_FONTE = (17, 17, 17)             # Fonte escura
    else:
        # TEMA ESCURO (Padrão original)
        COR_FUNDO = (17, 17, 17)             # #111111
        COR_ELEMENTOS = (255, 255, 255, 60)  # Branco com opacidade
        COR_PAUSE_FORCADO = (255, 0, 0, 60)  # Vermelho para pause
        COR_FONTE = (255, 255, 255)          # Fonte clara

# CONFIGURAÇÃO DE TECLADO (Permanecem estáticas fora da função)
TECLA_AVANCAR = pygame.K_RIGHT
TECLA_VOLTAR = pygame.K_LEFT
TECLA_PAUSAR = pygame.K_SPACE

# Inicializa o script no modo escuro por garantia caso seja importado sem parâmetros
aplicar_tema("dark")