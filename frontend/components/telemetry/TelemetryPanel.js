"use client";

import LineChart from "@/components/telemetry/LineChart";
import MetricCard from "@/components/telemetry/MetricCard";

export default function TelemetryPanel({ metrics, history }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <h2 className="panel-title">Telemetria &amp; Eficiência de Rede</h2>
      </div>

      <div className="metrics-grid">
        <MetricCard
          label="Decisão da Cloud"
          value={metrics.decision}
          tone={metrics.decisionTone}
        />
        <MetricCard label="RTT até EC2" value={metrics.rtt} tone="cloud" />
        <MetricCard label="Inferência Cloud" value={metrics.proc} />
        <MetricCard label="Taxa Efetiva (FPS)" value={metrics.fps} />
        <MetricCard label="Enviados / Amostrados" value={metrics.frames} />
        <MetricCard label="Payload Transmitido" value={metrics.payload} tone="cloud" />
        <MetricCard label="Quadros Suprimidos" value={metrics.suppressed} tone="edge" />
        <MetricCard label="Banda Economizada (Est.)" value={metrics.saved} tone="edge" />
      </div>

      <div className="charts-grid">
        <LineChart
          title="Latência de Ida e Volta · RTT (ms)"
          unit="ms"
          series={[{ label: "RTT", values: history.rtt, color: "#38bdf8" }]}
        />
        <LineChart
          title="Tráfego Acumulado · Enviado vs Evitado (KB)"
          unit="KB"
          series={[
            { label: "Enviado", values: history.sent, color: "#38bdf8" },
            { label: "Evitado", values: history.avoided, color: "#10b981" },
          ]}
        />
      </div>

      <p className="footnote">
        * A banda economizada é estimada multiplicando os quadros filtrados no Edge pelo tamanho médio dos JPEGs enviados à Cloud.
      </p>
    </section>
  );
}