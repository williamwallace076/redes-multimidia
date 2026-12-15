"""Servidor local da interface web da demonstração híbrida."""

import asyncio
import os
from urllib.parse import urlsplit

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from demo_web.hybrid import SessaoHibrida, ler_config_padrao


app = FastAPI(title="Demonstração Edge + Cloud")
origens_web = [origem.strip() for origem in os.getenv(
    "WEB_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",") if origem.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origens_web,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)
_sessao_ativa = asyncio.Lock()


@app.get("/api/config")
def configuracao():
    padrao = ler_config_padrao()
    host = urlsplit(padrao["cloud_url"]).hostname if padrao["cloud_url"] else None
    return {"cloud_configured": bool(padrao["cloud_url"]),
            "cloud_host": host,
            "token_configured": padrao["token_configurado"]}


@app.websocket("/ws/demo")
async def demonstracao(websocket: WebSocket):
    await websocket.accept()
    if _sessao_ativa.locked():
        await websocket.send_json({"type": "error", "message":
                                   "Já existe uma demonstração ativa nesta máquina."})
        await websocket.close(code=1013)
        return

    async with _sessao_ativa:
        sessao = None
        try:
            config = await websocket.receive_json()
            if config.get("type") != "config":
                await websocket.send_json({"type": "error", "message":
                                           "Envie a configuração antes dos quadros."})
                return
            cenario = int(config.get("cenario", 1))
            limiar = int(config.get("limiar", 25))
            cooldown = int(config.get("cooldown", 8))
            pre_roll = int(config.get("pre_roll", 12))
            if not 1 <= limiar <= 255 or not 1 <= cooldown <= 30 or not 1 <= pre_roll <= 60:
                raise ValueError("Limiar, cooldown ou pré-evento fora do intervalo permitido")
            padrao = ler_config_padrao()
            sessao = await asyncio.to_thread(
                SessaoHibrida,
                cenario=cenario,
                limiar=limiar,
                url=padrao["cloud_url"],
                token=os.getenv("API_TOKEN", ""),
                cooldown=cooldown,
                pre_roll=pre_roll,
            )
            await websocket.send_json({"type": "ready", "cloud_url": padrao["cloud_url"]})

            while True:
                mensagem = await websocket.receive()
                dados = mensagem.get("bytes")
                if dados is None:
                    continue
                resultado_local = await asyncio.to_thread(sessao.preparar_quadro, dados)
                cloud_pendente = bool(sessao.quadros_pendentes_cloud)
                await websocket.send_json(resultado_local.como_dict(
                    fase="edge", cloud_pendente=cloud_pendente
                ))
                if cloud_pendente:
                    resultado_cloud = await asyncio.to_thread(sessao.processar_cloud_pendente)
                    await websocket.send_json(resultado_cloud.como_dict(fase="cloud"))
        except WebSocketDisconnect:
            pass
        except Exception as exc:
            try:
                await websocket.send_json({"type": "error", "message": str(exc)})
                await websocket.close(code=1011)
            except Exception:
                pass
        finally:
            if sessao is not None:
                sessao.fechar()
