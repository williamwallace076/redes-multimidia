"""Servidor da estratégia Cloud (EC2).
Rodar:  API_TOKEN=um-segredo uvicorn servidor:app --host 0.0.0.0 --port 8000
"""
import os
import platform
import time

import cv2
import numpy as np
import psutil
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from pipeline import CENARIOS, Detector

app = FastAPI()
sessoes = {}  # uma execução = um Detector (o algoritmo depende dos quadros anteriores)
TOKEN = os.getenv("API_TOKEN", "")
TAMANHO_MAX = 8 * 1024 * 1024


def autorizar(token):
    if TOKEN and token != TOKEN:
        raise HTTPException(401, "token inválido")


@app.get("/ambiente")
def ambiente(x_token: str = Header("")):
    autorizar(x_token)
    return {"so": platform.platform(), "processador": platform.processor(),
            "vcpus": psutil.cpu_count(), "ram_gb": round(psutil.virtual_memory().total / 2**30, 2),
            "python": platform.python_version(), "opencv": cv2.__version__,
            "numpy": np.__version__}


def _processar(dados, sessao, cenario, limiar):
    quadro = cv2.imdecode(np.frombuffer(dados, np.uint8), cv2.IMREAD_COLOR)
    if quadro is None:
        raise HTTPException(400, "JPEG inválido")
    detector = sessoes.get(sessao)
    if detector is None:
        sessoes.clear()  # as execuções são feitas uma por vez
        detector = sessoes[sessao] = Detector(cenario, limiar)
    inicio = time.perf_counter()  # mede só o algoritmo, igual ao Edge
    movimento, caixas = detector.processar(quadro)
    proc_ms = (time.perf_counter() - inicio) * 1000
    return {"motion_detected": movimento, "boxes": caixas, "proc_ms": proc_ms}


@app.post("/detectar")
async def detectar(request: Request, sessao: str, cenario: int, limiar: int = 25,
                   x_token: str = Header("")):
    autorizar(x_token)
    if cenario not in CENARIOS:
        raise HTTPException(400, "cenário inválido")
    dados = await request.body()
    if not dados or len(dados) > TAMANHO_MAX:
        raise HTTPException(413, "tamanho inválido")
    return await run_in_threadpool(_processar, dados, sessao, cenario, limiar)
