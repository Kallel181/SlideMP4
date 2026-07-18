# Apresentador de Slides de Vídeo

Este projeto é um gerenciador e player de apresentações baseado em arquivos de vídeo (como os gerados pelo Manim, Motion Canvas ou Cavalry). Ele permite controlar a exibição dos vídeos de forma contínua, simulando uma apresentação de slides tradicional, com suporte a reprodução automática e loops inteligentes.

O sistema utiliza renderização direta via buffer de memória gráfica, garantindo reprodução fluida a 60 FPS com fidelidade de cor (RGB) e proporção travada em 16:9 (Letterbox).

## Funcionalidades

* **Multiplataforma**: Funciona nativamente em Windows e Linux.
* **Proporção Fixa**: Força a execução em 16:9 com barras pretas automáticas (letterbox) em qualquer resolução ou tela.
* **Alta Performance**: Renderização ultra rápida através do buffer de memória, sem travamentos ou quedas de FPS em vídeos pesados.
* **Modos de Slide**: Configuração customizada por slide via arquivo JSON.

## Modos de Slide Disponíveis

1. **Slide Comum**: O vídeo inicia pausado no primeiro frame. Ao avançar, ele roda até o fim e pausa no último frame, aguardando outro comando para ir ao próximo slide.
2. **Início Truncado**: O vídeo começa a tocar automaticamente assim que o slide é carregado. Quando chega ao fim, pausa no último frame.
3. **Loop Fechado**: O vídeo inicia pausado no primeiro frame. Ao dar o comando de avançar, ele entra em loop infinito. Ao pressionar a tecla de avançar novamente, o sistema aguarda o ciclo atual terminar para passar ao próximo slide.
4. **Loop com Início Truncado**: O vídeo começa a tocar automaticamente em loop infinito assim que entra no slide. Ao pressionar a tecla de avançar, o sistema aguarda o ciclo atual terminar para passar ao próximo slide.

## Pré-requisitos

Certifique-se de ter o Python 3.x instalado em seu sistema.

### Instalação das dependências

**No Windows:**
```bash
pip install -r requirements.txt