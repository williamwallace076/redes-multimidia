"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import SourceControls from "@/components/controls/SourceControls";
import TelemetryPanel from "@/components/telemetry/TelemetryPanel";
import VideoStage from "@/components/video/VideoStage";
import { createDemoSocket, readBackendConfig } from "@/lib/api";

const initialMetrics = {
  decision: "—",
  decisionTone: "neutral",
  rtt: "—",
  proc: "—",
  fps: "—",
  frames: "0 / 0 (0%)",
  payload: "0.0 KB",
  suppressed: "0",
  saved: "—",
};

const scenarioSizes = { 1: [640, 360], 2: [1280, 720], 3: [1920, 1080] };

function outputSize(scenario, sourceWidth, sourceHeight) {
  let [width, height] = scenarioSizes[scenario] || scenarioSizes[1];
  if (sourceHeight > sourceWidth) [width, height] = [height, width];
  return [width, height];
}

export default function DemoDashboard() {
  const videoRef = useRef(null);
  const captureCanvasRef = useRef(null);
  const resultCanvasRef = useRef(null);
  const socketRef = useRef(null);
  const streamRef = useRef(null);
  const objectUrlRef = useRef(null);
  const timerRef = useRef(null);
  const runningRef = useRef(false);
  const pendingFrameRef = useRef(false);

  const [source, setSource] = useState("camera");
  const [cameraDevices, setCameraDevices] = useState([]);
  const [selectedCameraId, setSelectedCameraId] = useState("");
  const [cameraScanMessage, setCameraScanMessage] = useState("Buscando câmeras disponíveis…");
  const [scenario, setScenario] = useState("1");
  const [threshold, setThreshold] = useState("25");
  const [videoFile, setVideoFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [running, setRunning] = useState(false);
  const [hasFrame, setHasFrame] = useState(false);
  const [status, setStatus] = useState("Aguardando início");
  const [pipelineStage, setPipelineStage] = useState("IDLE");
  const [backendConfig, setBackendConfig] = useState({
    apiOnline: false,
    cloudConfigured: false,
    cloudHost: null,
    tokenConfigured: false,
  });
  const [metrics, setMetrics] = useState(initialMetrics);
  const [history, setHistory] = useState({ rtt: [], sent: [], avoided: [] });

  const refreshCameras = useCallback(async ({ requestPermission = false } = {}) => {
    setCameraScanMessage("Buscando câmeras disponíveis…");
    if (!navigator.mediaDevices?.enumerateDevices) {
      setCameraDevices([]);
      setCameraScanMessage("Este navegador não permite listar câmeras.");
      return;
    }
    let temporaryStream = null;
    let permissionDenied = false;
    try {
      if (requestPermission && !streamRef.current && navigator.mediaDevices.getUserMedia) {
        try {
          temporaryStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        } catch {
          permissionDenied = true;
        }
      }
      const cameras = (await navigator.mediaDevices.enumerateDevices())
        .filter((device) => device.kind === "videoinput");
      setCameraDevices(cameras);
      setSelectedCameraId((current) =>
        cameras.some((camera) => camera.deviceId === current)
          ? current
          : cameras[0]?.deviceId || ""
      );
      const comNome = cameras.filter((camera) => camera.label.trim()).length;
      setCameraScanMessage(!cameras.length
        ? "Nenhuma câmera encontrada. Conecte a webcam e faça uma nova busca."
        : permissionDenied || !comNome
          ? "Câmeras encontradas, mas o navegador ocultou os nomes. Permita o acesso à câmera e faça uma nova busca."
          : `${cameras.length} câmera${cameras.length === 1 ? "" : "s"} encontrada${cameras.length === 1 ? "" : "s"}.`
      );
    } catch {
      setCameraScanMessage("Não foi possível listar as câmeras. Verifique as permissões do navegador.");
    } finally {
      temporaryStream?.getTracks().forEach((track) => track.stop());
    }
  }, []);

  const searchCameras = useCallback(
    () => refreshCameras({ requestPermission: true }),
    [refreshCameras]
  );

  useEffect(() => {
    refreshCameras();
    const mediaDevices = navigator.mediaDevices;
    if (!mediaDevices?.addEventListener) return undefined;
    const onDeviceChange = () => refreshCameras();
    mediaDevices.addEventListener("devicechange", onDeviceChange);
    return () => mediaDevices.removeEventListener("devicechange", onDeviceChange);
  }, [refreshCameras]);

  useEffect(() => {
    let active = true;
    readBackendConfig()
      .then((config) => {
        if (!active) return;
        setBackendConfig({
          apiOnline: true,
          cloudConfigured: config.cloud_configured,
          cloudHost: config.cloud_host,
          tokenConfigured: config.token_configured,
        });
      })
      .catch(() => {
        if (active) setBackendConfig((current) => ({ ...current, apiOnline: false }));
      });
    return () => {
      active = false;
    };
  }, []);

  const releaseSource = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    const video = videoRef.current;
    if (video) {
      video.pause();
      video.srcObject = null;
      video.removeAttribute("src");
    }
    if (objectUrlRef.current) {
      URL.revokeObjectURL(objectUrlRef.current);
      objectUrlRef.current = null;
    }
  }, []);

  const stopDemo = useCallback(
    (message = "Demonstração encerrada") => {
      runningRef.current = false;
      pendingFrameRef.current = false;
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
      if (socketRef.current) {
        const socket = socketRef.current;
        socketRef.current = null;
        socket.close();
      }
      releaseSource();
      setRunning(false);
      setBusy(false);
      setPipelineStage("IDLE");
      setStatus(message);
    },
    [releaseSource]
  );

  useEffect(
    () => () => {
      runningRef.current = false;
      if (timerRef.current) clearInterval(timerRef.current);
      socketRef.current?.close();
      releaseSource();
    },
    [releaseSource]
  );

  const paintFrame = useCallback((boxes = []) => {
    const sourceCanvas = captureCanvasRef.current;
    const resultCanvas = resultCanvasRef.current;
    if (!sourceCanvas || !resultCanvas) return;
    resultCanvas.width = sourceCanvas.width;
    resultCanvas.height = sourceCanvas.height;
    const context = resultCanvas.getContext("2d");
    context.drawImage(sourceCanvas, 0, 0);

    const strokeW = Math.max(2, sourceCanvas.width / 460);
    context.lineWidth = strokeW;
    context.strokeStyle = "#10b981";
    context.fillStyle = "rgba(16, 185, 129, 0.12)";

    boxes.forEach(([x, y, width, height]) => {
      context.fillRect(x, y, width, height);
      context.strokeRect(x, y, width, height);
      const fontSize = Math.max(12, Math.round(sourceCanvas.width / 48));
      const label = "Movimento detectado";
      context.font = `600 ${fontSize}px sans-serif`;
      const padding = Math.max(5, Math.round(fontSize * 0.4));
      const labelWidth = context.measureText(label).width + padding * 2;
      const labelHeight = fontSize + padding * 2;
      const labelX = Math.max(0, Math.min(x, sourceCanvas.width - labelWidth));
      const labelY = y >= labelHeight ? y - labelHeight : Math.max(0, y);
      context.fillStyle = "#10b981";
      context.fillRect(labelX, labelY, labelWidth, labelHeight);
      context.fillStyle = "#042f24";
      context.textBaseline = "top";
      context.fillText(label, labelX + padding, labelY + padding);
      context.fillStyle = "rgba(16, 185, 129, 0.12)";
    });
    setHasFrame(true);
  }, []);

  const sendFrame = useCallback(() => {
    const socket = socketRef.current;
    const video = videoRef.current;
    const canvas = captureCanvasRef.current;
    if (
      !runningRef.current ||
      pendingFrameRef.current ||
      !socket ||
      socket.readyState !== WebSocket.OPEN ||
      !video ||
      !canvas ||
      !video.videoWidth
    ) {
      return;
    }

    pendingFrameRef.current = true;
    const context = canvas.getContext("2d");
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob(
      (blob) => {
        if (!blob || !runningRef.current || socket.readyState !== WebSocket.OPEN) {
          pendingFrameRef.current = false;
          return;
        }
        socket.send(blob);
      },
      "image/jpeg",
      0.82
    );
  }, []);

  const handleSocketMessage = useCallback(
    (event) => {
      const result = JSON.parse(event.data);
      if (result.type === "ready") {
        runningRef.current = true;
        setBusy(false);
        setRunning(true);
        setPipelineStage("EDGE");
        setStatus("Pipeline ativo · capturando");
        sendFrame();
        timerRef.current = setInterval(sendFrame, 100);
        return;
      }
      if (result.type === "error") {
        stopDemo(result.message || "Erro na conexão com a API");
        return;
      }
      if (result.type !== "frame") return;

      const cloudPending = result.phase === "edge" && result.cloud_pending;
      if (!cloudPending) pendingFrameRef.current = false;
      const labels = {
        EDGE_SEM_ENVIO: "Edge · quadro filtrado localmente",
        CLOUD_ANALISANDO: "Rede · enviando candidato para EC2",
        CLOUD_CONFIRMADO: "Cloud EC2 · movimento confirmado",
        CLOUD_NAO_CONFIRMOU: "Cloud EC2 · falso positivo descartado",
        ERRO_CLOUD: "Erro ao consultar a instância EC2",
      };

      const stageMap = {
        EDGE_SEM_ENVIO: "EDGE",
        CLOUD_ANALISANDO: "NET",
        CLOUD_CONFIRMADO: "CLOUD",
        CLOUD_NAO_CONFIRMOU: "CLOUD",
        ERRO_CLOUD: "IDLE",
      };

      setPipelineStage(stageMap[result.state] || "EDGE");
      setStatus(labels[result.state] || result.state);

      const percentage = result.frames_total
        ? ((100 * result.frames_cloud) / result.frames_total).toFixed(0)
        : "0";

      const decisionText =
        result.cloud_motion_detected === true
          ? "Confirmado"
          : result.cloud_motion_detected === false
          ? "Descartado"
          : "Em triagem";

      const decisionTone =
        result.cloud_motion_detected === true
          ? "edge"
          : result.cloud_motion_detected === false
          ? "cloud"
          : "neutral";

      setMetrics({
        decision: decisionText,
        decisionTone,
        rtt: result.rtt_ms == null ? "—" : `${result.rtt_ms} ms`,
        proc: result.proc_ms == null ? "—" : `${result.proc_ms} ms`,
        fps: `${result.fps}`,
        frames: `${result.frames_cloud} / ${result.frames_total} (${percentage}%)`,
        payload: `${(result.payload_bytes / 1024).toFixed(1)} KB`,
        suppressed: `${result.frames_suppressed}`,
        saved:
          result.estimated_avoided_bytes == null
            ? "—"
            : `${(result.estimated_avoided_bytes / 1024).toFixed(1)} KB`,
      });

      paintFrame(result.boxes || []);
      if (!cloudPending) {
        setHistory((current) => ({
          rtt: result.rtt_ms == null ? current.rtt : [...current.rtt, result.rtt_ms].slice(-60),
          sent: [...current.sent, result.payload_bytes / 1024].slice(-60),
          avoided: [...current.avoided, (result.estimated_avoided_bytes || 0) / 1024].slice(-60),
        }));
      }
    },
    [paintFrame, sendFrame, stopDemo]
  );

  const startDemo = useCallback(async () => {
    setBusy(true);
    setStatus("Verificando backend e abrindo fonte de vídeo…");
    setMetrics(initialMetrics);
    setHistory({ rtt: [], sent: [], avoided: [] });
    setHasFrame(false);

    try {
      const config = await readBackendConfig();
      setBackendConfig({
        apiOnline: true,
        cloudConfigured: config.cloud_configured,
        cloudHost: config.cloud_host,
        tokenConfigured: config.token_configured,
      });
      if (!config.cloud_configured) {
        throw new Error("Configure CLOUD_URL no backend Python antes de iniciar.");
      }

      const video = videoRef.current;
      if (!video) throw new Error("A área de vídeo não foi carregada.");

      if (source === "camera") {
        if (!navigator.mediaDevices?.getUserMedia) {
          throw new Error("Este navegador não oferece acesso à webcam em localhost.");
        }
        streamRef.current = await navigator.mediaDevices.getUserMedia({
          video: selectedCameraId
            ? { deviceId: { exact: selectedCameraId } }
            : { facingMode: "environment" },
          audio: false,
        });
        video.srcObject = streamRef.current;
        await refreshCameras();
      } else {
        if (!videoFile) throw new Error("Escolha um arquivo de vídeo local primeiro.");
        objectUrlRef.current = URL.createObjectURL(videoFile);
        video.src = objectUrlRef.current;
        video.loop = true;
      }

      if (video.readyState < 1) {
        await new Promise((resolve, reject) => {
          video.addEventListener("loadedmetadata", resolve, { once: true });
          video.addEventListener(
            "error",
            () => reject(new Error("Não foi possível abrir a fonte de vídeo.")),
            { once: true }
          );
        });
      }
      await video.play();

      const [width, height] = outputSize(Number(scenario), video.videoWidth, video.videoHeight);
      captureCanvasRef.current.width = width;
      captureCanvasRef.current.height = height;

      const socket = createDemoSocket();
      socketRef.current = socket;
      socket.binaryType = "blob";
      socket.onmessage = handleSocketMessage;
      socket.onerror = () => stopDemo("Falha na conexão WebSocket com o backend.");
      socket.onclose = () => {
        if (runningRef.current) stopDemo("Conexão com o backend encerrada.");
      };
      socket.onopen = () =>
        socket.send(
          JSON.stringify({
            type: "config",
            cenario: Number(scenario),
            limiar: Number(threshold),
            cooldown: 8,
            pre_roll: 12,
          })
        );
    } catch (error) {
      stopDemo(error.message || "Não foi possível iniciar a demonstração.");
    }
  }, [handleSocketMessage, refreshCameras, scenario, selectedCameraId, source, stopDemo, threshold, videoFile]);

  const activeResolution = scenarioSizes[Number(scenario)]?.join("×") || "640×360";

  return (
    <main className="page-shell">
      <header className="topbar">
        <div>
          <div className="brand-group">
            <span className="brand-badge mono">REDES MULTIMÍDIA</span>
            <h1>Sentinela · Edge + Cloud</h1>
          </div>
          <p className="subtitle">
            Triagem de movimento na borda com validação de sequência em instância AWS EC2
          </p>
        </div>

        <div className="infra-pills mono">
          <div className="infra-pill">
            <span className={`infra-dot ${backendConfig.apiOnline ? "ok" : "err"}`} />
            <span>API: {backendConfig.apiOnline ? "ONLINE" : "OFFLINE"}</span>
          </div>
          <div className="infra-pill">
            <span className={`infra-dot ${backendConfig.cloudConfigured ? "ok" : "err"}`} />
            <span>
              EC2: {backendConfig.cloudConfigured ? backendConfig.cloudHost || "PRONTA" : "N/D"}
            </span>
          </div>
          <div className="infra-pill">
            <span className={`infra-dot ${backendConfig.tokenConfigured ? "ok" : "err"}`} />
            <span>AUTH: {backendConfig.tokenConfigured ? "OK" : "AUSENTE"}</span>
          </div>
        </div>
      </header>

      <div className="dashboard-grid">
        <div className="main-column">
          <VideoStage
            videoRef={videoRef}
            captureCanvasRef={captureCanvasRef}
            resultCanvasRef={resultCanvasRef}
            hasFrame={hasFrame}
            status={status}
            active={running}
            pipelineStage={pipelineStage}
            resolution={activeResolution}
          />
          <TelemetryPanel metrics={metrics} history={history} />
        </div>

        <aside className="side-column">
          <SourceControls
            source={source}
            setSource={setSource}
            cameraDevices={cameraDevices}
            selectedCameraId={selectedCameraId}
            setSelectedCameraId={setSelectedCameraId}
            cameraScanMessage={cameraScanMessage}
            onRefreshCameras={searchCameras}
            scenario={scenario}
            setScenario={setScenario}
            threshold={threshold}
            setThreshold={setThreshold}
            videoFile={videoFile}
            setVideoFile={setVideoFile}
            onStart={startDemo}
            onStop={() => stopDemo()}
            busy={busy}
            running={running}
          />
        </aside>
      </div>
    </main>
  );
}
