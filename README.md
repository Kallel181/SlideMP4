# Apresentador de Slides de Vídeo

Este projeto é um gerenciador e player de apresentações baseado em arquivos de vídeo (como os gerados pelo Manim, Motion Canvas ou Cavalry). Ele permite controlar a exibição dos vídeos de forma contínua, simulando uma apresentação de slides tradicional, com suporte a reprodução automática e loops inteligentes.

O sistema utiliza renderização direta via buffer de memória gráfica, garantindo reprodução fluida a 60 FPS com fidelidade de cor (RGB) e proporção travada em 16:9 (Letterbox).

## Funcionalidades

* **Multiplataforma:** Funciona nativamente em Windows e Linux.
* **Proporção Fixa:** Força a execução em 16:9 com barras pretas automáticas (letterbox) em qualquer resolução ou tela.
* **Alta Performance:** Renderização ultra rápida através do buffer de memória, sem travamentos ou quedas de FPS em vídeos pesados.
* **Modos de Slide:** Configuração customizada por slide via arquivo JSON.

## Modos de Slide Disponíveis

* **Slide Comum:** O vídeo inicia pausado no primeiro frame. Ao avançar, ele roda até o fim e pausa no último frame, aguardando outro comando para ir ao próximo slide.
* **Início Truncado:** O vídeo começa a tocar automaticamente assim que o slide é carregado. Quando chega ao fim, pausa no último frame.
* **Loop Fechado:** O vídeo inicia pausado no primeiro frame. Ao dar o comando de avançar, ele entra em loop infinito. Ao pressionar a tecla de avançar novamente, o sistema aguarda o ciclo atual terminar para passar ao próximo slide.
* **Loop com Início Truncado:** O vídeo começa a tocar automaticamente em loop infinito assim que entra no slide. Ao pressionar a tecla de avançar, o sistema aguarda o ciclo atual terminar para passar ao próximo slide.

## Pré-requisitos

Certifique-se de ter o Python 3.x instalado em seu sistema.

### Instalação das dependências

**No Windows:**

```bash
pip install -r requirements.txt
```

**No Linux (Ubuntu/Debian e derivados):**

```bash
sudo apt update
sudo apt install python3-pip python3-opencv
pip3 install -r requirements.txt
```

> **Nota:** O arquivo `requirements.txt` deve conter pelo menos as bibliotecas `opencv-python` e `pygame`.

## Como Usar

O programa opera em duas etapas: configuração e execução. Os arquivos de vídeo devem seguir o padrão numérico de nomenclatura (ex: `1.mp4`, `1_1.mp4`, `2.mp4`).

### 1. Configurar o projeto

Para mapear os vídeos de uma pasta e definir o modo de cada slide, execute o comando com a flag `--config`:

```bash
python GerenciadorApresentacao.py "caminho/da/pasta/dos/videos" --config
```

Responda às perguntas no terminal selecionando as opções de 1 a 4. Isso gerará um arquivo `projeto.json` na pasta dos vídeos.

### 2. Rodar a apresentação

Após configurar, basta apontar para a pasta para iniciar o player:

```bash
python GerenciadorApresentacao.py "caminho/da/pasta/dos/videos"
```

Para iniciar diretamente em modo tela cheia, adicione a flag `--fullscreen`:

```bash
python GerenciadorApresentacao.py "caminho/da/pasta/dos/videos" --fullscreen
```

## Controles durante a apresentação

Os mapeamentos de teclas seguem as constantes definidas no seu arquivo `config.py`. Por padrão, o comportamento é:

* **Seta para a Direita (Avançar):**
  * Se estiver pausado: Inicia a reprodução.
  * Se estiver tocando (Modo Comum): Duplica a velocidade de reprodução (Fast Forward).
  * Se estiver no frame final: Avança para o próximo slide.
  * Se estiver em Loop: Sinaliza a saída do loop, avançando automaticamente ao término do ciclo atual.
  * **Clique duplo rápido:** Pula imediatamente para o próximo slide.
  * **Pressionar por mais de 2 segundos:** Força avanço rápido.
* **Seta para a Esquerda (Voltar):**
  * Se o vídeo já tiver iniciado (após o frame 5): Reinicia o slide atual do começo.
  * Se já estiver no início do vídeo: Volta para o início do slide anterior.
  * **Clique duplo rápido:** Volta direto para o início do slide anterior.
* **Barra de Espaço / Tecla de Pausa:** Ativa ou desativa o pause forçado a qualquer momento.

## Customização de Interface

Para alterar o ícone padrão da janela, adicione um arquivo de imagem com o nome `icone.png` no mesmo diretório do script principal. O programa o carregará automaticamente na inicialização. Fontes e cores podem ser ajustadas diretamente no arquivo `config.py`.

## Ferramenta Auxiliar: Cortador de Vídeos

O repositório inclui o script `slice.py`, uma ferramenta utilitária interativa para automatizar a preparação dos slides. Ele recebe um vídeo longo em formato `.mp4` e fatias baseadas em uma lista de frames informada diretamente no terminal. O corte é feito sem qualquer perda de qualidade ou framerate, gerando os subvídeos automaticamente na nomenclatura exigida pelo player (ex: `1_1.mp4`, `1_2.mp4`).

### Como usar o Cortador:
Execute o script pelo terminal:
```bash
python slice.py
```

O programa solicitará as informações interativamente:
Nome do vídeo: Digite o nome do arquivo original (ex: 1.mp4).
Frames de corte: Digite os pontos de divisão separados por vírgula (ex: 0,60,120,250,400).