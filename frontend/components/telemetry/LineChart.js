"use client";

import { useEffect, useRef } from "react";

export default function LineChart({ title, unit = "", series }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;

    const draw = () => {
      const ratio = window.devicePixelRatio || 1;
      const width = Math.max(240, canvas.clientWidth);
      const height = 132;
      canvas.width = width * ratio;
      canvas.height = height * ratio;
      const ctx = canvas.getContext("2d");
      ctx.scale(ratio, ratio);
      ctx.clearRect(0, 0, width, height);

      const padLeft = 36;
      const padRight = 10;
      const padTop = 10;
      const padBottom = 18;
      const plotW = width - padLeft - padRight;
      const plotH = height - padTop - padBottom;

      const values = series.flatMap((item) => item.values).filter(Number.isFinite);
      const maxValue = Math.max(1, ...values) * 1.15;

      // Linhas de grade horizontais pontilhadas
      ctx.strokeStyle = "#1e293b";
      ctx.lineWidth = 1;
      ctx.setLineDash([3, 3]);
      for (let i = 0; i <= 3; i += 1) {
        const y = padTop + (i * plotH) / 3;
        ctx.beginPath();
        ctx.moveTo(padLeft, y);
        ctx.lineTo(width - padRight, y);
        ctx.stroke();
      }
      ctx.setLineDash([]);

      // Rótulos do eixo Y
      ctx.fillStyle = "#64748b";
      ctx.font = "10px monospace";
      ctx.textAlign = "right";
      ctx.fillText(maxValue.toFixed(maxValue < 10 ? 1 : 0), padLeft - 6, padTop + 4);
      ctx.fillText((maxValue / 2).toFixed(maxValue < 10 ? 1 : 0), padLeft - 6, padTop + plotH / 2 + 3);
      ctx.fillText("0", padLeft - 6, padTop + plotH + 3);

      // Séries
      series.forEach((item) => {
        const points = item.values.slice(-60);
        if (points.length < 1) return;

        const coords = points.map((value, idx) => {
          const x =
            padLeft +
            (points.length === 1 ? plotW : (idx * plotW) / Math.max(1, points.length - 1));
          const y = padTop + plotH * (1 - value / maxValue);
          return [x, y];
        });

        // Preenchimento suave sob a linha
        if (coords.length > 1) {
          ctx.beginPath();
          ctx.moveTo(coords[0][0], padTop + plotH);
          coords.forEach(([x, y]) => ctx.lineTo(x, y));
          ctx.lineTo(coords[coords.length - 1][0], padTop + plotH);
          ctx.closePath();
          ctx.fillStyle = `${item.color}18`;
          ctx.fill();
        }

        // Linha principal
        ctx.strokeStyle = item.color;
        ctx.lineWidth = 1.75;
        ctx.beginPath();
        coords.forEach(([x, y], idx) => {
          if (idx === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.stroke();

        // Ponto indicador no último dado
        const [lastX, lastY] = coords[coords.length - 1];
        ctx.fillStyle = item.color;
        ctx.beginPath();
        ctx.arc(lastX, lastY, 3, 0, Math.PI * 2);
        ctx.fill();
      });
    };

    draw();
    const observer = new ResizeObserver(draw);
    observer.observe(canvas);
    return () => observer.disconnect();
  }, [series]);

  return (
    <div className="chart-card">
      <div className="chart-header">
        <span className="chart-title">{title}</span>
        <div className="chart-legend mono">
          {series.map((s) => {
            const latest = s.values.length ? s.values[s.values.length - 1] : null;
            return (
              <span key={s.label} className="legend-item">
                <i className="legend-swatch" style={{ background: s.color }} />
                <span>
                  {s.label}: {latest != null ? `${latest.toFixed(1)}${unit}` : "—"}
                </span>
              </span>
            );
          })}
        </div>
      </div>
      <canvas ref={canvasRef} />
    </div>
  );
}