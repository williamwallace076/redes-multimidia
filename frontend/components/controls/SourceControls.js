export default function SourceControls({
  source,
  setSource,
  cameraDevices,
  selectedCameraId,
  setSelectedCameraId,
  cameraScanMessage,
  onRefreshCameras,
  scenario,
  setScenario,
  threshold,
  setThreshold,
  videoFile,
  setVideoFile,
  onStart,
  onStop,
  busy,
  running,
}) {
  return (
    <section className="panel">
      <div className="panel-header">
        <h2 className="panel-title">Parâmetros do Experimento</h2>
      </div>

      <div className="controls-stack">
        <div className="control-group">
          <span className="control-label">Fonte de Captura</span>
          <div className="segmented-control">
            <button
              type="button"
              className={`segment-btn ${source === "camera" ? "active" : ""}`}
              onClick={() => setSource("camera")}
              disabled={running}
            >
              Webcam
            </button>
            <button
              type="button"
              className={`segment-btn ${source === "video" ? "active" : ""}`}
              onClick={() => setSource("video")}
              disabled={running}
            >
              Arquivo Local
            </button>
          </div>
        </div>

        {source === "camera" && (
          <div className="control-group camera-picker">
            <span className="control-label">Câmera</span>
            <select
              className="select-input"
              value={selectedCameraId}
              onChange={(event) => setSelectedCameraId(event.target.value)}
              disabled={running || busy || cameraDevices.length === 0}
              aria-label="Selecionar câmera"
            >
              {cameraDevices.length === 0 ? (
                <option value="">Nenhuma câmera encontrada</option>
              ) : cameraDevices.map((camera, index) => (
                <option key={camera.deviceId || index} value={camera.deviceId}>
                  {camera.label || "Dispositivo de câmera sem nome informado"}
                </option>
              ))}
            </select>
            <button
              type="button"
              className="btn btn-secondary camera-refresh"
              onClick={onRefreshCameras}
              disabled={busy}
            >
              Buscar câmeras novamente
            </button>
            <p className="camera-scan-message" role="status">{cameraScanMessage}</p>
          </div>
        )}

        {source === "video" && (
          <div className="control-group">
            <span className="control-label">Arquivo de Vídeo</span>
            <label className="file-drop">
              <span>{videoFile ? videoFile.name : "Selecionar arquivo (.mp4, .webm)…"}</span>
              <input
                type="file"
                accept="video/*"
                onChange={(event) => setVideoFile(event.target.files?.[0] || null)}
                disabled={running}
              />
            </label>
          </div>
        )}

        <div className="control-group">
          <label className="control-label" htmlFor="scenario-select">
            <span>Perfil de Resolução (Cloud)</span>
          </label>
          <select
            id="scenario-select"
            className="select-input mono"
            value={scenario}
            onChange={(event) => setScenario(event.target.value)}
            disabled={running}
          >
            <option value="1">C1 · Leve (640×360)</option>
            <option value="2">C2 · Intermediário (1280×720)</option>
            <option value="3">C3 · Pesado (1920×1080)</option>
          </select>
        </div>

        <div className="control-group">
          <label className="control-label" htmlFor="threshold-num">
            <span>Limiar da Sentinela (Delta)</span>
            <span className="mono">{threshold} / 255</span>
          </label>
          <div className="threshold-row">
            <input
              type="range"
              min="1"
              max="255"
              value={threshold}
              onChange={(event) => setThreshold(event.target.value)}
              disabled={running}
              className="range-input"
            />
            <input
              id="threshold-num"
              type="number"
              min="1"
              max="255"
              value={threshold}
              onChange={(event) => setThreshold(event.target.value)}
              disabled={running}
              className="number-input mono"
            />
          </div>
        </div>

        <div className="actions-row">
          <button
            type="button"
            className="btn btn-primary"
            onClick={onStart}
            disabled={busy || running}
          >
            {busy ? "Conectando…" : "Iniciar"}
          </button>
          <button
            type="button"
            className="btn btn-danger"
            onClick={onStop}
            disabled={!running && !busy}
          >
            Encerrar
          </button>
        </div>
      </div>

      <p className="footnote">
        As credenciais da instância EC2 permanecem isoladas no backend Python; o navegador envia apenas quadros JPEG via WebSocket.
      </p>
    </section>
  );
}
