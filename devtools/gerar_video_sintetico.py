"""Gera um vídeo sintético para desenvolvimento local, fora do conjunto científico."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def gerar(destino):
    largura, altura, fps = 640, 480, 30
    destino = destino.resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(destino), cv2.VideoWriter_fourcc(*"mp4v"), fps, (largura, altura)
    )
    if not writer.isOpened():
        raise RuntimeError("O codec mp4v não está disponível nesta instalação do OpenCV")

    fundo = np.full((altura, largura, 3), (225, 225, 225), dtype=np.uint8)
    cv2.rectangle(fundo, (35, 35), (largura - 35, altura - 35), (190, 190, 190), 3)
    cv2.putText(fundo, "CENA SINTETICA - SOMENTE DESENVOLVIMENTO", (50, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (70, 70, 70), 2)

    total = 20 * fps  # 5 s parado, 10 s de movimento, 5 s parado
    for indice in range(total):
        quadro = fundo.copy()
        segundo = indice / fps
        if 5 <= segundo < 15:
            progresso = (segundo - 5) / 10
            x = int(70 + progresso * (largura - 220))
            y = int(170 + 55 * np.sin(progresso * 2 * np.pi))
        elif segundo >= 15:
            x, y = largura - 150, 170
        else:
            x, y = 70, 170
        cv2.rectangle(quadro, (x, y), (x + 80, y + 100), (40, 90, 220), -1)
        cv2.putText(quadro, f"{segundo:04.1f} s", (50, altura - 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (30, 30, 30), 2)
        writer.write(quadro)
    writer.release()
    print(f"Vídeo sintético criado: {destino}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--saida", type=Path,
                        default=Path("dev_assets") / "movimento_sintetico.mp4")
    args = parser.parse_args()
    gerar(args.saida)


if __name__ == "__main__":
    main()
