"""Experimento Edge x Cloud.

No seu computador:  python main.py --modo edge
Na instância AWS:   python main.py --modo ec2      (mesmo processamento, sem rede)
Cloud:  python main.py --modo cloud --url http://IP_DA_EC2:8000 --token um-segredo
Ver a detecção (não use para medir):  python main.py --modo edge --cenarios 1 --repeticoes 1 --mostrar
"""
import argparse
import csv
import json
import os
import platform
import time
import uuid
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import psutil

from pipeline import CENARIOS, Detector

PASTA = Path(__file__).resolve().parent
SAIDA = PASTA / "Resultados" / "experimentos"

COLUNAS = ["timestamp_iso", "strategy", "scenario", "repetition", "run_id", "video_id", "frame_idx", "width",
           "height", "payload_bytes", "proc_ms", "rtt_or_e2e_ms", "motion_detected",
           "cpu_percent", "ram_mb"]
COLUNAS_RESUMO = ["run_id", "strategy", "scenario", "repetition", "video_id", "frames", "total_s", "fps",
                  "payload_mb", "limiar"]


def anexar_csv(caminho, colunas, linhas):
    novo = not caminho.exists() or caminho.stat().st_size == 0
    if not novo:
        with open(caminho, newline="", encoding="utf-8-sig") as arq:
            cabecalho_existente = next(csv.reader(arq, delimiter=";"), [])
        if cabecalho_existente != colunas:
            raise RuntimeError(
                f"O esquema de {caminho.name} mudou. Use uma pasta de saída limpa "
                "ou arquive os CSVs antigos antes da nova coleta."
            )
    with open(caminho, "a", newline="", encoding="utf-8-sig" if novo else "utf-8") as arq:
        escritor = csv.DictWriter(arq, fieldnames=colunas, delimiter=";")
        if novo:
            escritor.writeheader()
        escritor.writerows(linhas)


def tamanho_alvo(cenario, largura, altura):
    w, h = CENARIOS[cenario]["tamanho"]
    if altura > largura:  # vídeo em retrato: não distorce a cena
        w, h = h, w
    return w, h


def executar(args, video, cenario, repeticao, http, pasta_saida):
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise RuntimeError(f"Não foi possível abrir {video}")
    largura = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    altura = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    w, h = tamanho_alvo(cenario, largura, altura)
    if w * h > largura * altura:
        print(f"  AVISO: {video.name} ({largura}x{altura}) será AMPLIADO para {w}x{h}; "
              "grave em 1920x1080 para os resultados finais.")
    if abs(w / h - largura / altura) > 0.02:
        print(f"  AVISO: proporção de {video.name} difere de {w}x{h}; a imagem será distorcida.")

    run_id = f"{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}"
    detector = Detector(cenario, args.limiar) if args.modo != "cloud" else None
    processo = psutil.Process()
    processo.cpu_percent(None)
    cpu, ram = None, processo.memory_info().rss / 2**20
    ultima_amostra = time.perf_counter()
    linhas = []
    inicio_total = time.perf_counter()

    while True:
        ok, quadro = cap.read()
        if not ok:
            break
        if (quadro.shape[1], quadro.shape[0]) != (w, h):
            quadro = cv2.resize(quadro, (w, h), interpolation=cv2.INTER_AREA)

        inicio = time.perf_counter()  # quadro já em memória, nos dois modos
        if args.modo != "cloud":  # edge e ec2 processam na própria máquina
            movimento, caixas = detector.processar(quadro)
            proc_ms = e2e_ms = (time.perf_counter() - inicio) * 1000
            enviado = 0
        else:
            ok, jpg = cv2.imencode(".jpg", quadro,
                                   [cv2.IMWRITE_JPEG_QUALITY, CENARIOS[cenario]["jpeg"]])
            if not ok:
                raise RuntimeError("Falha ao codificar JPEG")
            dados = jpg.tobytes()
            resposta = http.post(f"{args.url}/detectar", data=dados, timeout=30,
                                 params={"sessao": run_id, "cenario": cenario,
                                         "limiar": args.limiar})
            resposta.raise_for_status()
            r = resposta.json()
            e2e_ms = (time.perf_counter() - inicio) * 1000
            movimento, caixas, proc_ms = r["motion_detected"], r["boxes"], r["proc_ms"]
            enviado = len(dados)

        agora = time.perf_counter()
        if agora - ultima_amostra >= 0.5:  # intervalos menores dão leituras instáveis de CPU
            cpu = processo.cpu_percent(None)
            ram = processo.memory_info().rss / 2**20
            ultima_amostra = agora

        linhas.append({
            "timestamp_iso": datetime.now().astimezone().isoformat(timespec="milliseconds"),
            "strategy": args.modo, "scenario": cenario, "repetition": repeticao,
            "run_id": run_id,
            "video_id": video.stem, "frame_idx": len(linhas), "width": w, "height": h,
            "payload_bytes": enviado, "proc_ms": round(proc_ms, 4),
            "rtt_or_e2e_ms": round(e2e_ms, 4), "motion_detected": int(movimento),
            "cpu_percent": cpu, "ram_mb": round(ram, 2)})

        if args.mostrar:
            for x, y, cw, ch in caixas:
                cv2.rectangle(quadro, (x, y), (x + cw, y + ch), (0, 255, 0), 2)
            cv2.putText(quadro, "MOVIMENTO" if movimento else "SEM MOVIMENTO", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            cv2.namedWindow("Deteccao", cv2.WINDOW_NORMAL)
            cv2.imshow("Deteccao", quadro)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                raise KeyboardInterrupt

    total = time.perf_counter() - inicio_total
    cap.release()
    if not linhas:
        raise RuntimeError(f"Nenhum quadro lido de {video}")

    # Execução com --mostrar não entra nos dados, pois a janela altera o FPS
    if not args.mostrar:
        media_cpu = processo.cpu_percent(None)
        for linha in linhas:  # execuções curtas ou primeiros quadros sem amostra
            if linha["cpu_percent"] is None:
                linha["cpu_percent"] = cpu if cpu is not None else media_cpu
        anexar_csv(pasta_saida / f"quadros_{args.modo}.csv", COLUNAS, linhas)
        anexar_csv(pasta_saida / f"execucoes_{args.modo}.csv", COLUNAS_RESUMO, [{
            "run_id": run_id, "strategy": args.modo, "scenario": cenario,
            "repetition": repeticao,
            "video_id": video.stem, "frames": len(linhas), "total_s": round(total, 4),
            "fps": round(len(linhas) / total, 2),
            "payload_mb": round(sum(l["payload_bytes"] for l in linhas) / 2**20, 4),
            "limiar": args.limiar}])
    movimento = 100 * sum(l["motion_detected"] for l in linhas) / len(linhas)
    print(f"  cenário {cenario}: {len(linhas)} quadros, {len(linhas) / total:.1f} FPS, "
          f"movimento em {movimento:.0f}% dos quadros")


def main():
    p = argparse.ArgumentParser(description="Experimento Edge x Cloud")
    p.add_argument("--modo", choices=["edge", "ec2", "cloud"], required=True)
    p.add_argument("--videos", nargs="+", default=sorted((PASTA / "Vídeos").glob("*.mp4")))
    p.add_argument("--cenarios", nargs="+", type=int, choices=[1, 2, 3], default=[1, 2, 3])
    p.add_argument("--repeticoes", type=int, default=5)
    p.add_argument("--retomar", action="store_true",
                   help="retoma combinações não concluídas sem duplicar as já salvas")
    p.add_argument("--limiar", type=int, default=25, help="usado no cenário 1")
    p.add_argument("--url", help="ex.: http://IP:8000 (modo cloud)")
    p.add_argument("--token", default=os.getenv("API_TOKEN", ""))
    p.add_argument("--mostrar", action="store_true")
    p.add_argument("--saida", type=Path, default=SAIDA,
                   help="pasta para CSV e metadados; use uma pasta por ambiente")
    args = p.parse_args()

    pasta_saida = args.saida.resolve()
    pasta_saida.mkdir(parents=True, exist_ok=True)
    if not args.videos:
        p.error("nenhum vídeo .mp4 encontrado; informe --videos ou adicione arquivos à pasta Vídeos")
    videos = [Path(v).resolve() for v in args.videos]
    inexistentes = [str(v) for v in videos if not v.is_file()]
    if inexistentes:
        p.error("vídeo(s) não encontrado(s): " + ", ".join(inexistentes))
    arquivos_do_modo = [pasta_saida / f"quadros_{args.modo}.csv",
                        pasta_saida / f"execucoes_{args.modo}.csv"]
    existentes = [a.name for a in arquivos_do_modo if a.exists() and a.stat().st_size]
    if existentes and not args.retomar:
        p.error("a pasta já contém dados deste modo (" + ", ".join(existentes) +
                "). Use uma pasta limpa para evitar duplicar repetições.")
    if args.retomar and len(existentes) == 1:
        p.error("não é possível retomar: os CSVs de quadros e execuções estão inconsistentes")
    concluidas = set()
    if args.retomar and len(existentes) == 2:
        with open(pasta_saida / f"execucoes_{args.modo}.csv", newline="", encoding="utf-8-sig") as arq:
            for linha in csv.DictReader(arq, delimiter=";"):
                concluidas.add((linha["video_id"], int(linha["scenario"]), int(linha["repetition"])))
    ambiente = {"local": {"so": platform.platform(), "processador": platform.processor(),
                          "nucleos": psutil.cpu_count(logical=False),
                          "threads": psutil.cpu_count(),
                          "ram_gb": round(psutil.virtual_memory().total / 2**30, 2),
                          "python": platform.python_version(), "opencv": cv2.__version__,
                          "numpy": np.__version__}}
    http = None
    if args.modo == "cloud":
        if not args.url:
            p.error("--url é obrigatório no modo cloud")
        import requests
        args.url = args.url.rstrip("/")
        http = requests.Session()  # reutiliza a conexão entre quadros
        http.headers.update({"X-Token": args.token, "Content-Type": "image/jpeg"})
        r = http.get(f"{args.url}/ambiente", timeout=10)
        r.raise_for_status()
        ambiente["servidor"] = r.json()
    (pasta_saida / f"ambiente_{args.modo}.json").write_text(
        json.dumps(ambiente, indent=2, ensure_ascii=False), encoding="utf-8")

    for repeticao in range(1, args.repeticoes + 1):
        for video in videos:
            for cenario in args.cenarios:
                chave = (video.stem, cenario, repeticao)
                if chave in concluidas:
                    print(f"[{args.modo}] já concluída; pulando {video.name}, cenário {cenario}, "
                          f"repetição {repeticao}")
                    continue
                print(f"[{args.modo}] repetição {repeticao}/{args.repeticoes} - {video.name}")
                executar(args, video, cenario, repeticao, http, pasta_saida)
                concluidas.add(chave)
                if args.modo == "cloud":
                    # Cada vídeo/cenário tem um run_id próprio. Renovar a conexão HTTP
                    # entre execuções evita depender de um keep-alive por horas; o estado
                    # do detector continua isolado pela sessão enviada em cada quadro.
                    http.close()
                    http = requests.Session()
                    http.headers.update({"X-Token": args.token, "Content-Type": "image/jpeg"})
    if http is not None:
        http.close()
    if args.mostrar:  # o OpenCV sem tela (EC2) não tem janelas para fechar
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
