import os
import sys
import json
import time
import re
import cv2
import pygame
import argparse
import config

def mapear_videos(pasta):
    """Lê a pasta, encontra vídeos numerados e os organiza por cena e subcena."""
    arquivos = [f for f in os.listdir(pasta) if f.endswith(('.mp4', '.avi', '.mov'))]
    padrao = re.compile(r'(\d+)(?:_(\d+))?')
    
    videos_mapeados = []
    for f in arquivos:
        match = padrao.match(f)
        if match:
            cena = int(match.group(1))
            subcena = int(match.group(2)) if match.group(2) else 1
            videos_mapeados.append({"arquivo": f, "cena": cena, "subcena": subcena})
            
    videos_mapeados.sort(key=lambda x: (x["cena"], x["subcena"]))
    return videos_mapeados

def modo_configuracao(pasta):
    videos = mapear_videos(pasta)
    if not videos:
        print("Nenhum vídeo encontrado no padrão numérico (ex: 1.mp4, 1_1.mp4).")
        return

    playlist = []
    print("\n--- CONFIGURAÇÃO DE SLIDES ---")
    print("Modos disponíveis:")
    print("1 - Slide Comum (Pausa no início, avança no fim)")
    print("2 - Início Truncado (Play automático ao entrar, avança no fim)")
    print("3 - Loop Fechado (Pausa no início, entra em Loop infinito)")
    print("4 - Loop com Início Truncado (Play automático ao entrar, entra em Loop infinito)")

    for v in videos:
        print(f"Vídeo: {v['arquivo']} (Cena {v['cena']}, Subcena {v['subcena']})")
        while True:
            try:
                modo = int(input("Escolha o modo (1-4): "))
                if 1 <= modo <= 4:
                    v["modo"] = modo
                    break
                print("Opção inválida.")
            except ValueError:
                print("Digite um número de 1 a 4.")
        playlist.append(v)

    caminho_json = os.path.join(pasta, "projeto.json")
    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump(playlist, f, indent=4)
    print(f"\nConfiguração salva em: {caminho_json}")


class PlayerApresentacao:
    def __init__(self, pasta, fullscreen=False):
        pygame.init()
        self.pasta = pasta
        
        with open(os.path.join(pasta, "projeto.json"), "r") as f:
            self.playlist = json.load(f)
            
        self.total_slides = len(self.playlist)
        self.indice_atual = 0
        self.calcular_duracoes_cenas()

        if fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
            
        pygame.display.set_caption("Apresentador de Slides")
        
        caminho_icone = os.path.join(os.path.dirname(__file__), "icone.png")
        if os.path.exists(caminho_icone):
            icone_surface = pygame.image.load(caminho_icone)
            pygame.display.set_icon(icone_surface)
        
        self.clock = pygame.time.Clock()
        self.fonte = pygame.font.SysFont(config.FONTE_SLIDE, config.TAMANHO_FONTE)
        
        self.cap = None
        self.estado = "PAUSE"  
        self.pause_forcado = False
        self.velocidade = 1   
        self.frame_atual = 0
        self.total_frames = 1
        self.fps_video = 60.0
        self.ultimo_surface_valido = None
        
        self.tempo_pressionado_avancar = None
        self.ultimo_clique_avancar = 0
        self.ultimo_clique_voltar = 0
        
        self.carregar_slide(0)
    
    def ler_proximo_frame(self, forcar_posicao=None):
        if not self.cap:
            return False
            
        if forcar_posicao is not None:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, forcar_posicao)
            self.frame_atual = forcar_posicao
            
        sucesso, frame = self.cap.read()
        if sucesso:
            largura_janela, altura_janela = self.screen.get_size()
            
            # 1. CÁLCULO DE PROPORÇÃO 16:9 (Letterbox)
            proporcao_alvo = 16 / 9
            proporcao_janela = largura_janela / altura_janela
            
            if proporcao_janela > proporcao_alvo:
                nova_largura = int(altura_janela * proporcao_alvo)
                nova_altura = altura_janela
            else:
                nova_largura = largura_janela
                nova_altura = int(largura_janela / proporcao_alvo)
            
            # 2. CONVERSÃO E REDIMENSIONAMENTO ULTRA RÁPIDO NO OPENCV
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (nova_largura, nova_altura), interpolation=cv2.INTER_LINEAR)
            
            # 3. ALTA PERFORMANCE: Cria a Surface direto do buffer de memória (sem transpose)
            frame_surface = pygame.image.frombuffer(frame.tobytes(), (nova_largura, nova_altura), "RGB")
            
            # 4. RENDERIZAÇÃO CENTRALIZADA COM BORDAS PRETAS
            self.ultimo_surface_valido = pygame.Surface((largura_janela, altura_janela))
            self.ultimo_surface_valido.fill((0, 0, 0)) 
            
            pos_x = (largura_janela - nova_largura) // 2
            pos_y = (altura_janela - nova_altura) // 2
            self.ultimo_surface_valido.blit(frame_surface, (pos_x, pos_y))
            
            return True
            
        return False

    def calcular_duracoes_cenas(self):
        self.duracoes_videos = []
        self.cenas_totais = {}
        for slide in self.playlist:
            path = os.path.join(self.pasta, slide["arquivo"])
            cap = cv2.VideoCapture(path)
            frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            self.duracoes_videos.append(frames)
            cena = slide["cena"]
            self.cenas_totais[cena] = self.cenas_totais.get(cena, 0) + frames

    def carregar_slide(self, indice):
        if indice < 0 or indice >= self.total_slides:
            return
            
        self.indice_atual = indice
        slide = self.playlist[indice]
        
        if self.cap:
            self.cap.release()
            
        self.cap = cv2.VideoCapture(os.path.join(self.pasta, slide["arquivo"]))
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        self.fps_video = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.frame_atual = 0
        self.velocidade = 1
        self.pause_forcado = False
        
        self.ler_proximo_frame(forcar_posicao=0)

        modo = slide["modo"]
        # Centralização da regra de entrada do slide baseado nos novos modos
        if modo == 4:
            self.estado = "LOOP"   # Início truncado em loop -> roda direto
        elif modo == 2:
            self.estado = "PLAY"   # Início truncado simples -> roda direto
        else:
            self.estado = "PAUSE"  # Modos 1 e 3 começam travados esperando gatilho

    def transicionar_proximo(self):
        if self.indice_atual + 1 < self.total_slides:
            self.carregar_slide(self.indice_atual + 1)
        else:
            self.estado = "PAUSE"
            self.frame_atual = self.total_frames - 1

    def renderizar_elementos_sobrepostos(self):
        largura, altura = self.screen.get_size()
        slide_info = self.playlist[self.indice_atual]
        
        texto = f"{slide_info['cena']}.{slide_info['subcena']}"
        txt_surface = self.fonte.render(texto, True, config.COR_FONTE)
        self.screen.blit(txt_surface, (30, altura - 70))
        
        overlay = pygame.Surface((largura, altura), pygame.SRCALPHA)
        cor_com_alpha = config.COR_PAUSE_FORCADO if self.pause_forcado else config.COR_ELEMENTOS
        
        cx, cy = largura - 50, altura - 50
        if self.pause_forcado or self.estado == "PAUSE":
            pygame.draw.rect(overlay, cor_com_alpha, (cx - 8, cy - 12, 6, 24))
            pygame.draw.rect(overlay, cor_com_alpha, (cx + 2, cy - 12, 6, 24))
        elif self.estado == "PLAY":
            pygame.draw.polygon(overlay, cor_com_alpha, [(cx - 8, cy - 12), (cx + 12, cy), (cx - 8, cy + 12)])
        elif self.estado == "LOOP":
            pygame.draw.polygon(overlay, cor_com_alpha, [(cx - 12, cy - 5), (cx - 2, cy - 10), (cx - 2, cy - 0)])
            pygame.draw.polygon(overlay, cor_com_alpha, [(cx + 12, cy + 5), (cx + 2, cy + 10), (cx + 2, cy + 0)])

        cena_atual = slide_info["cena"]
        total_frames_cena = self.cenas_totais[cena_atual]
        
        frames_passados = 0
        for i in range(self.indice_atual):
            if self.playlist[i]["cena"] == cena_atual:
                frames_passados += self.duracoes_videos[i]
        frames_passados += self.frame_atual
        
        largura_barra = largura - 200
        x_barra = 100
        y_barra = altura - 10
        altura_barra = 3
        
        pygame.draw.rect(overlay, (100, 100, 100, 80), (x_barra, y_barra, largura_barra, altura_barra))
        porcentagem = frames_passados / total_frames_cena if total_frames_cena > 0 else 0
        pygame.draw.rect(overlay, cor_com_alpha, (x_barra, y_barra, int(largura_barra * porcentagem), altura_barra))
        
        acumulado = 0
        for i, s in enumerate(self.playlist):
            if s["cena"] == cena_atual:
                acumulado += self.duracoes_videos[i]
                pct_div = acumulado / total_frames_cena
                x_div = x_barra + int(largura_barra * pct_div)
                pygame.draw.line(overlay, (255, 255, 255, 200), (x_div, y_barra - 2), (x_div, y_barra + altura_barra + 2), 2)

        self.screen.blit(overlay, (0, 0))

    def rodar(self):
        executando = True
        ultimo_tempo = time.time()
        acumulador_tempo = 0.0

        while executando:
            self.screen.fill(config.COR_FUNDO)
            tempo_atual = time.time()
            dt = tempo_atual - ultimo_tempo
            ultimo_tempo = tempo_atual
            
            modo_atual = self.playlist[self.indice_atual]["modo"]
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    executando = False
                elif event.type == pygame.VIDEORESIZE:
                    self.ler_proximo_frame(forcar_posicao=self.frame_atual)
                elif event.type == pygame.KEYDOWN:
                    if event.key == config.TECLA_PAUSAR:
                        self.pause_forcado = not self.pause_forcado
                        
                    elif event.key == config.TECLA_AVANCAR:
                        if tempo_atual - self.ultimo_clique_avancar < 0.3:
                            if self.indice_atual + 1 < self.total_slides:
                                self.carregar_slide(self.indice_atual + 1)
                        else:
                            if self.pause_forcado:
                                self.pause_forcado = False
                            elif self.estado == "PAUSE":
                                if self.frame_atual >= self.total_frames - 1:
                                    self.transicionar_proximo()
                                else:
                                    # Se for modo 3 (Loop Fechado) esperando gatilho inicial, ativa como LOOP
                                    if modo_atual == 3:
                                        self.estado = "LOOP"
                                    else:
                                        self.estado = "PLAY"
                            elif self.estado == "PLAY":
                                self.velocidade = 2
                            elif self.estado == "LOOP":
                                # Seta direita durante o loop ativa intenção de saída para a próxima cena
                                self.estado = "PLAY" 
                        self.tempo_pressionado_avancar = tempo_atual
                        self.ultimo_clique_avancar = tempo_atual
                        
                    elif event.key == config.TECLA_VOLTAR:
                        if tempo_atual - self.ultimo_clique_voltar < 0.3:
                            if self.indice_atual > 0:
                                self.carregar_slide(self.indice_atual - 1)
                            else:
                                self.carregar_slide(0)
                        else:
                            if self.frame_atual > 5:
                                self.carregar_slide(self.indice_atual)
                            else:
                                if self.indice_atual > 0:
                                    self.carregar_slide(self.indice_atual - 1)
                                else:
                                    self.carregar_slide(0)
                        self.ultimo_clique_voltar = tempo_atual

                elif event.type == pygame.KEYUP:
                    if event.key == config.TECLA_AVANCAR:
                        self.tempo_pressionado_avancar = None
                        if self.estado == "PLAY" and self.velocidade == 2:
                            # Se soltou o botão rápido e era modo de loop, mantém o "PLAY" para poder sair no fim do vídeo
                            if modo_atual not in [3, 4]:
                                self.velocidade = 1

            if self.tempo_pressionado_avancar and (tempo_atual - self.tempo_pressionado_avancar > 2.0):
                self.velocidade = 2
                self.pause_forcado = False
                self.estado = "PLAY"

            if not self.pause_forcado and self.estado in ["PLAY", "LOOP"]:
                acumulador_tempo += dt
                intervalo_frame = 1.0 / (self.fps_video * self.velocidade)
                
                while acumulador_tempo >= intervalo_frame:
                    acumulador_tempo -= intervalo_frame
                    
                    sucesso = self.ler_proximo_frame()
                    if sucesso:
                        self.frame_atual += 1
                    
                    if not sucesso or self.frame_atual >= self.total_frames:
                        # Se o estado continua como LOOP, volta para o frame zero
                        if self.estado == "LOOP":
                            self.ler_proximo_frame(forcar_posicao=0)
                        else:
                            # Se você mudou para PLAY usando a seta direita, ele quebra o loop e transiciona
                            self.transicionar_proximo()
                        break

            if self.ultimo_surface_valido:
                self.screen.blit(self.ultimo_surface_valido, (0, 0))

            self.renderizar_elementos_sobrepostos()
            pygame.display.flip()
            self.clock.tick(60)

        if self.cap:
            self.cap.release()
        pygame.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Apresentador de Slides de Vídeo Genérico")
    parser.add_argument("pasta", type=str, help="Caminho para a pasta que contém os vídeos.")
    parser.add_argument("--config", action="store_true", help="Cria o projeto.json.")
    parser.add_argument("--fullscreen", action="store_true", help="Inicia em tela cheia.")
    
    # Novas opções de tema adicionadas aqui:
    parser.add_argument("--dark", action="store_true", help="Inicia no modo escuro (Padrão).")
    parser.add_argument("--light", action="store_true", help="Inicia no modo claro.")
    
    args = parser.parse_args()
    pasta_alvo = args.pasta.strip()

    if not os.path.exists(pasta_alvo):
        print(f"Erro: A pasta '{pasta_alvo}' não existe.")
        sys.exit(1)

    if args.config:
        modo_configuracao(pasta_alvo)
    else:
        if os.path.exists(os.path.join(pasta_alvo, "projeto.json")):
            # Aplica o tema escolhido antes de instanciar a classe
            if args.light:
                config.aplicar_tema("light")
            else:
                config.aplicar_tema("dark") # Se passar --dark ou omitir, usa o dark

            player = PlayerApresentacao(pasta_alvo, fullscreen=args.fullscreen)
            player.running = True
            player.rodar()
        else:
            print(f"Erro: 'projeto.json' ausente em '{pasta_alvo}'. Rode primeiro com --config")