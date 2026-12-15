"""Gera estatísticas e gráficos para uma pasta de coleta de um ambiente."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PASTA_PADRAO = Path(__file__).resolve().parent / "Resultados" / "experimentos"


def ler(pasta, nome):
    """Lê CSVs de uma única pasta de ambiente, sem mesclar A e B."""
    arquivos = sorted(pasta.glob(f"{nome}_*.csv"))
    if not arquivos:
        raise SystemExit(f"Nenhum {nome}_*.csv em {pasta}")
    tabelas = [pd.read_csv(a, sep=";", encoding="utf-8-sig") for a in arquivos]
    return pd.concat(tabelas, ignore_index=True)


def p95(serie):
    return serie.quantile(0.95)


def grafico(tabela, titulo, unidade, destino, linha=None):
    if tabela.empty:
        return
    ax = tabela.plot(kind="bar", rot=0, title=titulo)
    ax.set_xlabel("Cenário")
    ax.set_ylabel(unidade)
    if linha:
        ax.axhline(linha[0], color="red", linestyle="--", label=linha[1])
    ax.legend()
    plt.tight_layout()
    plt.savefig(destino, dpi=200)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Analisa um único ambiente de coleta")
    parser.add_argument("--entrada", type=Path, default=PASTA_PADRAO,
                        help="pasta com quadros_*.csv e execucoes_*.csv")
    parser.add_argument("--saida", type=Path,
                        help="pasta dos relatórios; padrão: mesma pasta da entrada")
    args = parser.parse_args()
    entrada = args.entrada.resolve()
    saida = (args.saida or entrada).resolve()
    saida.mkdir(parents=True, exist_ok=True)

    quadros = ler(entrada, "quadros")
    execucoes = ler(entrada, "execucoes")
    grupo = ["scenario", "strategy"]
    medidas = [c for c in ["proc_ms", "rtt_or_e2e_ms", "payload_bytes",
                           "cpu_percent", "ram_mb"] if c in quadros.columns]
    estat = quadros.groupby(grupo)[medidas].agg(["mean", "median", "std", p95])
    estat.round(3).to_csv(saida / "estatisticas_quadros.csv", sep=";", encoding="utf-8-sig")

    medidas_execucao = [c for c in ["fps", "payload_mb"] if c in execucoes.columns]
    resumo = execucoes.groupby(grupo)[medidas_execucao].agg(
        ["mean", "median", "std", "count"])
    resumo.round(3).to_csv(saida / "estatisticas_execucoes.csv", sep=";",
                           encoding="utf-8-sig")
    print(f"Ambiente: {entrada}")
    print(resumo.round(2))

    if "motion_detected" in quadros.columns and {"edge", "cloud"} <= set(quadros.strategy):
        # As versões atuais registram repetition para alinhar a mesma repetição.
        chaves = ["scenario", "video_id", "frame_idx"]
        if "repetition" in quadros.columns:
            chaves.insert(1, "repetition")
        decisao = quadros.pivot_table(index=chaves, columns="strategy",
                                      values="motion_detected", aggfunc="mean")
        decisao = decisao.dropna(subset=["edge", "cloud"])
        if not decisao.empty:
            concordancia = (decisao["edge"] == decisao["cloud"]).groupby(
                level="scenario").mean().mul(100).round(1)
            concordancia.rename("concordancia_percentual").to_csv(
                saida / "concordancia_edge_cloud.csv", sep=";", encoding="utf-8-sig")
            print("\nConcordância Edge x Cloud por cenário (%):")
            print(concordancia)

    por = quadros.groupby(grupo)
    grafico(por["proc_ms"].median().unstack(), "Tempo de processamento (mediana)",
            "ms", saida / "proc_ms.png")
    grafico(por["rtt_or_e2e_ms"].median().unstack(),
            "Latência ponta a ponta (mediana)", "ms", saida / "latencia.png",
            (33.33, "33,33 ms (30 FPS)"))
    grafico(por["rtt_or_e2e_ms"].quantile(0.95).unstack(),
            "Latência ponta a ponta (P95)", "ms", saida / "latencia_p95.png",
            (33.33, "33,33 ms (30 FPS)"))
    grafico(execucoes.groupby(grupo)["fps"].mean().unstack(),
            "FPS efetivo (média)", "quadros/s", saida / "fps.png",
            (30, "30 FPS"))
    print(f"\nRelatórios salvos em {saida}")


if __name__ == "__main__":
    main()
