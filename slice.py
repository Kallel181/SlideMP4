import os
import ffmpeg
import cv2

def obter_framerate(caminho_video):
    """Obtém o framerate exato do vídeo usando OpenCV."""
    cap = cv2.VideoCapture(caminho_video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    return fps

def fatiar_video(arquivo_entrada, lista_frames):
    if not os.path.exists(arquivo_entrada):
        print(f"\nErro: O arquivo '{arquivo_entrada}' não foi encontrado.")
        return

    nome_base, extensao = os.path.splitext(arquivo_entrada)
    fps = obter_framerate(arquivo_entrada)
    
    if fps == 0:
        print("\nErro ao ler o framerate do vídeo.")
        return

    print(f"\nVídeo identificado: {arquivo_entrada} | FPS: {fps}")
    print("Iniciando os cortes sem perda de qualidade...")

    # Organiza e remove duplicatas caso o usuário digite fora de ordem
    lista_frames = sorted(list(set(lista_frames)))
    intervalos = list(zip(lista_frames[:-1], lista_frames[1:]))

    for i, (frame_inicio, frame_fim) in enumerate(intervalos, start=1):
        tempo_inicio = frame_inicio / fps
        duracao = (frame_fim - frame_inicio) / fps
        arquivo_saida = f"{nome_base}_{i}{extensao}"
        
        print(f" -> Gerando: {arquivo_saida} (Frames {frame_inicio} até {frame_fim})")
        
        try:
            (
                ffmpeg
                .input(arquivo_entrada, ss=tempo_inicio, t=duracao)
                .output(arquivo_saida, c="copy", loglevel="error")
                .overwrite_output()
                .run()
            )
        except ffmpeg.Error as e:
            print(f"Erro ao gerar o subvídeo {arquivo_saida}: {e}")

if __name__ == "__main__":
    print("--- CORTADOR DE VÍDEOS INTERATIVO ---")
    
    video_alvo = input("Digite o nome ou caminho do vídeo (ex: 1.mp4): ").strip()
    
    entrada_frames = input("Digite os frames de corte separados por vírgula (ex: 0,60,120,250): ")
    
    try:
        # Converte a string digitada em uma lista de inteiros
        frames_corte = [int(f.strip()) for f in entrada_frames.split(",") if f.strip()]
        
        if len(frames_corte) < 2:
            print("\nErro: Você precisa digitar pelo menos dois frames para criar um intervalo.")
        else:
            fatiar_video(video_alvo, frames_corte)
            print("\nProcesso concluído com sucesso!")
            
    except ValueError:
        print("\nErro: Certifique-se de digitar apenas números inteiros separados por vírgulas.")