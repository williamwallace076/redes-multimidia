# Edge vs. Cloud: experimento e demonstração

O projeto agora tem dois fluxos separados:

- **Artigo:** `main.py`, `pipeline.py`, `servidor.py` e `analisar.py` na raiz.
  A coleta pode gravar cada ambiente em uma pasta própria com `--saida`.
- **Seminário:** `frontend/` contém a interface Next.js em JavaScript, organizada
  em `app/`, `components/` e `lib/`. `demo_web/` é a API FastAPI local, com
  sentinela Edge e envio condicionado de sequências à EC2.

Leia [METODOLOGIA.md](METODOLOGIA.md) para o protocolo e os comandos de coleta.
Leia [AWS_EC2.md](AWS_EC2.md) para preparar a instância e executar o servidor.
Leia [DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md](DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md) para a metodologia revisada, as regras dos dois módulos e o tutorial de produção/validação dos vídeos científicos.

Para criar uma entrada de desenvolvimento sem usar os vídeos do protocolo,
gere `dev_assets/movimento_sintetico.mp4` com
`.venv/Scripts/python.exe devtools/gerar_video_sintetico.py`. Esse vídeo não deve entrar na análise
científica. Quando houver dados reais de A e B, compare-os com
`.venv/Scripts/python.exe comparar_ambientes.py --ambiente-a Resultados/Ambiente_A --ambiente-b Resultados/Ambiente_B`.

O frontend precisa de Node.js 20.9 ou superior. Instale as dependências dentro
de `frontend/` com `npm.cmd ci`; veja [frontend/README.md](frontend/README.md)
para a estrutura dos componentes.

A demo não grava nos CSVs do artigo. O Edge abre um evento candidato; a EC2
processa os quadros pré-evento e do evento e fornece a decisão final. Os dados
da demo não substituem nem se misturam aos resultados científicos.
