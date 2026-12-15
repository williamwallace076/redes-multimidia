"""Compara resultados agregados de dois ambientes sem misturar os CSVs brutos."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def ler_csvs(pasta, padrao):
    arquivos = sorted(pasta.glob(padrao))
    if not arquivos:
        raise SystemExit(f"Nenhum arquivo {padrao} encontrado em {pasta}")
    return pd.concat([pd.read_csv(a, sep=";", encoding="utf-8-sig") for a in arquivos],
                     ignore_index=True)


def carregar(pasta, ambiente):
    pasta = pasta.resolve()
    execucoes = ler_csvs(pasta, "execucoes_*.csv")
    quadros = ler_csvs(pasta, "quadros_*.csv")
    chaves = ["scenario", "strategy"]
    resumo_exec = execucoes.groupby(chaves).agg(
        fps_media=("fps", "mean"), fps_mediana=("fps", "median"),
        fps_desvio=("fps", "std"), payload_mb_medio=("payload_mb", "mean"),
        repeticoes=("run_id", "nunique"),
    )
    resumo_quadro = quadros.groupby(chaves).agg(
        proc_ms_mediana=("proc_ms", "median"),
        e2e_ms_mediana=("rtt_or_e2e_ms", "median"),
        e2e_ms_p95=("rtt_or_e2e_ms", lambda s: s.quantile(0.95)),
    )
    resultado = resumo_exec.join(resumo_quadro).reset_index()
    resultado.insert(0, "ambiente", ambiente)
    return resultado


def salvar_grafico(dados, metrica, titulo, unidade, destino):
    tabela = dados.pivot(index="scenario", columns=["ambiente", "strategy"],
                         values=metrica)
    if tabela.empty:
        return
    tabela.columns = [f"{ambiente}-{strategy}" for ambiente, strategy in tabela.columns]
    ax = tabela.plot(kind="bar", rot=0, title=titulo)
    ax.set_xlabel("Cenário")
    ax.set_ylabel(unidade)
    ax.legend(title="Ambiente e estratégia")
    plt.tight_layout()
    plt.savefig(destino, dpi=200)
    plt.close()


def main():
    raiz = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Compara ambientes A e B")
    parser.add_argument("--ambiente-a", type=Path,
                        default=raiz / "Resultados" / "Ambiente_A")
    parser.add_argument("--ambiente-b", type=Path,
                        default=raiz / "Resultados" / "Ambiente_B")
    parser.add_argument("--saida", type=Path,
                        default=raiz / "Resultados" / "Comparacao_A_B")
    args = parser.parse_args()
    saida = args.saida.resolve()
    saida.mkdir(parents=True, exist_ok=True)

    dados = pd.concat([
        carregar(args.ambiente_a, "A"),
        carregar(args.ambiente_b, "B"),
    ], ignore_index=True)
    dados.round(3).to_csv(saida / "comparativo_ambientes.csv", index=False,
                          sep=";", encoding="utf-8-sig")
    salvar_grafico(dados, "fps_media", "FPS médio por ambiente e estratégia",
                   "quadros/s", saida / "fps_ambientes.png")
    salvar_grafico(dados, "e2e_ms_p95", "Latência ponta a ponta P95",
                   "ms", saida / "latencia_p95_ambientes.png")
    salvar_grafico(dados, "proc_ms_mediana", "Processamento mediano",
                   "ms", saida / "processamento_ambientes.png")
    print(f"Comparativo salvo em {saida}")


if __name__ == "__main__":
    main()
