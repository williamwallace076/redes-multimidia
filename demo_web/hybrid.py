"""Lógica isolada da demonstração híbrida.

A sentinela local abre uma janela candidata. A decisão final continua sendo
produzida pelo Detector executado no servidor Cloud, usando quadros em ordem.
"""

from collections import deque
from dataclasses import dataclass
import os
import time
import uuid

import cv2
import numpy as np
import requests

from pipeline import CENARIOS


@dataclass
class ResultadoQuadro:
    estado: str
    motion_candidate: bool
    cloud_motion_detected: bool | None
    boxes: list
    fps: float
    frames_total: int
    frames_cloud: int
    frames_suprimidos: int
    payload_bytes: int
    bytes_evitados_estimados: int | None
    rtt_ms: float | None
    proc_ms: float | None
    mensagem: str | None = None

    def como_dict(self, fase="final", cloud_pendente=False):
        return {
            "type": "frame",
            "phase": fase,
            "cloud_pending": cloud_pendente,
            "state": self.estado,
            "motion_candidate": self.motion_candidate,
            "cloud_motion_detected": self.cloud_motion_detected,
            "boxes": self.boxes,
            "fps": round(self.fps, 1),
            "frames_total": self.frames_total,
            "frames_cloud": self.frames_cloud,
            "frames_suppressed": self.frames_suprimidos,
            "payload_bytes": self.payload_bytes,
            "estimated_avoided_bytes": self.bytes_evitados_estimados,
            "rtt_ms": round(self.rtt_ms, 1) if self.rtt_ms is not None else None,
            "proc_ms": round(self.proc_ms, 1) if self.proc_ms is not None else None,
            "message": self.mensagem,
        }


class SentinelaLocal:
    """Detecção leve de movimento em 320x240, usada somente como gatilho."""

    def __init__(self, limiar=25, area_min=300, cooldown=8):
        self.limiar = limiar
        self.area_min = area_min
        self.cooldown = cooldown
        self.anterior = None
        self.restante = 0

    def processar(self, quadro):
        altura_original, largura_original = quadro.shape[:2]
        escala = min(320 / largura_original, 240 / altura_original)
        largura_reduzida = max(1, round(largura_original * escala))
        altura_reduzida = max(1, round(altura_original * escala))
        reduzido = cv2.resize(quadro, (largura_reduzida, altura_reduzida),
                              interpolation=cv2.INTER_AREA)
        deslocamento_x = (320 - largura_reduzida) // 2
        deslocamento_y = (240 - altura_reduzida) // 2
        pequeno = np.zeros((240, 320, 3), dtype=np.uint8)
        pequeno[deslocamento_y:deslocamento_y + altura_reduzida,
                deslocamento_x:deslocamento_x + largura_reduzida] = reduzido
        cinza = cv2.cvtColor(pequeno, cv2.COLOR_BGR2GRAY)
        cinza = cv2.GaussianBlur(cinza, (15, 15), 0)
        if self.anterior is None:
            self.anterior = cinza
            return False, []

        diferenca = cv2.absdiff(self.anterior, cinza)
        self.anterior = cinza
        _, mascara = cv2.threshold(diferenca, self.limiar, 255, cv2.THRESH_BINARY)
        mascara = cv2.dilate(mascara, None, iterations=2)
        contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL,
                                        cv2.CHAIN_APPROX_SIMPLE)
        area_min_ajustada = self.area_min * (largura_reduzida * altura_reduzida) / (320 * 240)
        contornos_validos = [c for c in contornos
                             if cv2.contourArea(c) >= area_min_ajustada]
        candidato = bool(contornos_validos)
        caixas = []
        for contorno in contornos_validos:
            x, y, largura, altura = cv2.boundingRect(contorno)
            x1 = max(0, round((x - deslocamento_x) / escala))
            y1 = max(0, round((y - deslocamento_y) / escala))
            x2 = min(largura_original, round((x + largura - deslocamento_x) / escala))
            y2 = min(altura_original, round((y + altura - deslocamento_y) / escala))
            if x2 <= x1 or y2 <= y1:
                continue
            caixas.append([
                x1, y1, x2 - x1, y2 - y1,
            ])
        candidato = bool(caixas)
        if candidato:
            self.restante = self.cooldown
            return True, caixas
        if self.restante:
            self.restante -= 1
            return True, []
        return False, []


class SessaoHibrida:
    """Recebe quadros do navegador e chama a EC2 apenas em janelas candidatas."""

    def __init__(self, cenario, limiar, url, token, cooldown=8, pre_roll=12):
        if cenario not in CENARIOS:
            raise ValueError("Cenário inválido")
        if not url:
            raise ValueError("Configure CLOUD_URL com a URL do servidor EC2")

        self.cenario = cenario
        self.limiar = limiar
        self.url = url.rstrip("/")
        self.http = requests.Session()
        if token:
            self.http.headers["X-Token"] = token
        self.http.headers["Content-Type"] = "image/jpeg"
        # Falha cedo se IP, Security Group, servidor ou token estiverem errados.
        try:
            resposta_ambiente = self.http.get(f"{self.url}/ambiente", timeout=5)
            resposta_ambiente.raise_for_status()
        except requests.RequestException:
            self.http.close()
            raise
        self.sentinela = SentinelaLocal(limiar=limiar, cooldown=cooldown)
        self.pre_roll = deque(maxlen=pre_roll)
        self.janela_ativa = False
        self.sessao_cloud = None
        self.evento_confirmado = None
        self.quadros_total = 0
        self.quadros_cloud = 0
        self.quadros_suprimidos = 0
        self.bytes_enviados = 0
        self.bytes_evitados = 0
        self.media_jpeg = None
        self.inicio = time.perf_counter()
        self.ultimo_rtt = None
        self.ultimo_proc = None
        self.ultimas_caixas = []
        self.mensagem = None
        self.quadros_pendentes_cloud = []
        self.candidato_atual = False
        self.caixas_locais_atuais = []

    def _tamanho_cloud(self, quadro):
        largura, altura = CENARIOS[self.cenario]["tamanho"]
        if quadro.shape[0] > quadro.shape[1]:
            largura, altura = altura, largura
        return cv2.resize(quadro, (largura, altura), interpolation=cv2.INTER_AREA)

    def _chamar_cloud(self, quadro):
        preparado = self._tamanho_cloud(quadro)
        ok, jpg = cv2.imencode(
            ".jpg", preparado,
            [cv2.IMWRITE_JPEG_QUALITY, CENARIOS[self.cenario]["jpeg"]],
        )
        if not ok:
            raise RuntimeError("Falha ao codificar o quadro para a Cloud")
        dados = jpg.tobytes()
        inicio = time.perf_counter()
        resposta = self.http.post(
            f"{self.url}/detectar",
            data=dados,
            timeout=15,
            params={"sessao": self.sessao_cloud,
                    "cenario": self.cenario, "limiar": self.limiar},
        )
        resposta.raise_for_status()
        rtt = (time.perf_counter() - inicio) * 1000
        resultado = resposta.json()
        self.ultimo_rtt = rtt
        self.ultimo_proc = float(resultado.get("proc_ms", 0.0))
        self.ultimas_caixas = resultado.get("boxes", [])
        self.evento_confirmado = bool(self.evento_confirmado or
                                      resultado.get("motion_detected", False))
        self.quadros_cloud += 1
        self.bytes_enviados += len(dados)
        self.media_jpeg = (len(dados) if self.media_jpeg is None else
                           self.media_jpeg * 0.8 + len(dados) * 0.2)

    def preparar_quadro(self, dados):
        if not dados or len(dados) > 8 * 1024 * 1024:
            raise ValueError("Quadro vazio ou maior que 8 MB")
        quadro = cv2.imdecode(np.frombuffer(dados, dtype=np.uint8), cv2.IMREAD_COLOR)
        if quadro is None:
            raise ValueError("Imagem JPEG inválida")

        self.quadros_total += 1
        candidato, caixas_locais = self.sentinela.processar(quadro)
        self.candidato_atual = candidato
        self.caixas_locais_atuais = caixas_locais
        novo_evento = candidato and not self.janela_ativa
        enviadas = []
        self.mensagem = None

        if novo_evento:
            # A Cloud recebe a pequena sequência anterior para ter referência
            # de fundo antes do quadro que disparou a sentinela.
            self.sessao_cloud = f"demo-{uuid.uuid4().hex}"
            self.evento_confirmado = False
            self.ultimas_caixas = []
            enviadas.extend(self.pre_roll)
            self.pre_roll.clear()
            enviadas.append(quadro)
            self.janela_ativa = True
        elif self.janela_ativa:
            enviadas.append(quadro)
        else:
            if len(self.pre_roll) == self.pre_roll.maxlen:
                self.quadros_suprimidos += 1
                if self.media_jpeg is not None:
                    self.bytes_evitados += int(self.media_jpeg)
            self.pre_roll.append(quadro)

        self.quadros_pendentes_cloud = enviadas
        if not enviadas and self.janela_ativa and not candidato and self.sentinela.restante == 0:
            self.janela_ativa = False
            self.pre_roll.clear()
        return self._resultado_quadro(
            caixas_locais, fase="edge", cloud_pendente=bool(enviadas)
        )

    def processar_cloud_pendente(self):
        enviadas = self.quadros_pendentes_cloud
        self.quadros_pendentes_cloud = []
        try:
            for quadro_envio in enviadas:
                self._chamar_cloud(quadro_envio)
            if (self.janela_ativa and not self.candidato_atual and
                    self.sentinela.restante == 0):
                self.janela_ativa = False
                self.pre_roll.clear()
        except (requests.RequestException, ValueError, RuntimeError) as exc:
            self.mensagem = f"Falha ao consultar a EC2: {exc}"
            self.janela_ativa = False
            self.pre_roll.clear()
            self.sessao_cloud = None
            self.evento_confirmado = None
            self.ultimas_caixas = []

        return self._resultado_quadro(self.caixas_locais_atuais, fase="cloud")

    def _resultado_quadro(self, caixas_locais, fase, cloud_pendente=False):
        self.bytes_evitados_estimados = (
            self.bytes_evitados if self.media_jpeg is not None else None
        )
        self.rtt_ms = self.ultimo_rtt if fase == "cloud" and not self.mensagem else None
        self.proc_ms = self.ultimo_proc if fase == "cloud" and not self.mensagem else None
        if self.mensagem:
            estado = "ERRO_CLOUD"
        elif self.janela_ativa and self.evento_confirmado:
            estado = "CLOUD_CONFIRMADO"
        elif self.janela_ativa:
            estado = "CLOUD_ANALISANDO"
        elif fase == "cloud" and self.sessao_cloud:
            estado = ("CLOUD_CONFIRMADO" if self.evento_confirmado
                      else "CLOUD_NAO_CONFIRMOU")
        else:
            estado = "EDGE_SEM_ENVIO"

        tempo = max(time.perf_counter() - self.inicio, 1e-6)
        return ResultadoQuadro(
            estado=estado,
            motion_candidate=self.candidato_atual,
            cloud_motion_detected=self.evento_confirmado,
            boxes=(caixas_locais or
                   (self.ultimas_caixas if self.janela_ativa else [])),
            fps=self.quadros_total / tempo,
            frames_total=self.quadros_total,
            frames_cloud=self.quadros_cloud,
            frames_suprimidos=self.quadros_suprimidos,
            payload_bytes=self.bytes_enviados,
            bytes_evitados_estimados=self.bytes_evitados_estimados,
            rtt_ms=self.rtt_ms,
            proc_ms=self.proc_ms,
            mensagem=self.mensagem,
        )

    def fechar(self):
        self.http.close()


def ler_config_padrao():
    return {
        "cloud_url": os.getenv("CLOUD_URL", "").strip(),
        "token_configurado": bool(os.getenv("API_TOKEN", "")),
    }
