export default function VideoStage({
  videoRef,
  captureCanvasRef,
  resultCanvasRef,
  hasFrame,
  status,
  active,
  pipelineStage,
  resolution,
}) {
  return (
    <section className="panel">
      <div className="panel-header">
        <h2 className="panel-title">Monitoramento de Vídeo</h2>
        <span className="mono" style={{ fontSize: "12px", color: "var(--text-secondary)" }}>
          SAÍDA: {resolution}
        </span>
      </div>

      <div className="video-screen">
        <video ref={videoRef} playsInline muted className="source-video" />
        <canvas ref={captureCanvasRef} className="capture-canvas" />
        <canvas
          ref={resultCanvasRef}
          className={hasFrame ? "result-canvas visible" : "result-canvas"}
        />

        <div className="video-hud-overlay">
          <div className="hud-badge">
            <span className={active ? "status-dot live" : "status-dot"} />
            <span>{status}</span>
          </div>
          {active && (
            <div className="hud-badge mono" style={{ color: "var(--accent-edge)" }}>
              REC · 10 Hz
            </div>
          )}
        </div>

        {!hasFrame && (
          <div className="video-placeholder">
            <strong>Nenhum fluxo ativo</strong>
            <span>Selecione a webcam ou um vídeo local no painel ao lado para iniciar.</span>
          </div>
        )}
      </div>

      <div className="pipeline-bar" aria-label="Estágios do pipeline híbrido">
        <div className={`pipe-step ${pipelineStage === "EDGE" ? "active-edge" : ""}`}>
          <span className="pipe-step-title mono">01 · EDGE</span>
          <span className="pipe-step-desc">Subtração &amp; filtro local</span>
        </div>
        <span className="pipe-arrow">→</span>
        <div className={`pipe-step ${pipelineStage === "NET" ? "active-net" : ""}`}>
          <span className="pipe-step-title mono">02 · REDE</span>
          <span className="pipe-step-desc">Upload sob gatilho</span>
        </div>
        <span className="pipe-arrow">→</span>
        <div className={`pipe-step ${pipelineStage === "CLOUD" ? "active-cloud" : ""}`}>
          <span className="pipe-step-title mono">03 · CLOUD EC2</span>
          <span className="pipe-step-desc">Validação temporal</span>
        </div>
      </div>
    </section>
  );
}