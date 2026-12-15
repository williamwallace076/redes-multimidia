# Contexto Completo do Projeto e Guia Linear de Implementação (Edge vs. Cloud + Camada Híbrida Interativa)

> **Propósito deste documento:** Servir como arquivo de contexto mestre para o **Codex (VS Code)** e como **manual passo a passo linear** para implementação local e deploy na nuvem AWS EC2, consolidando todo o histórico de decisões, premissas, requisitos técnicos e códigos discutidos.
> **Nota:** Os arquivos originais do repositório (`main.py`, `pipeline.py`, `servidor.py`, `analisar.py`, `requirements.txt`, `requirements-servidor.txt` e o PDF de protocolo da equipe) já estão no diretório de trabalho e servem como base intocável para a coleta científica oficial.

---

## 1. Diretrizes e Restrições Obrigatórias (Memória Permanente do Projeto)

Estas regras devem ser respeitadas em qualquer alteração de código ou geração de novos módulos pelo Codex:

1. **CSVs atuais são descartáveis:** Os arquivos CSV existentes atualmente em `Resultados/experimentos` (`quadros_*.csv`, `execucoes_*.csv`, etc.) são apenas de testes preliminares locais e **não são os resultados finais**, pois ainda não houve execução real em nuvem (AWS EC2). Eles podem e devem ser excluídos/limpos antes das execuções oficiais.
2. **Infraestrutura AWS disponível:** Conta AWS nova com **$100 de crédito** de primeiro usuário para criar e testar a instância EC2. Deve-se sempre lembrar de **parar (`Stop instance`)** a instância ao final dos testes/apresentação para preservar créditos.
3. **Nível de experiência em Nuvem:** O usuário é **iniciante/amador em AWS**, portanto toda instrução envolvendo nuvem deve detalhar exatamente onde clicar, quais menus navegar e quais campos preencher no Console da AWS.
4. **Preservação do Rigor Científico vs. Camada Demonstrativa:**
   - **Não alterar nem corromper** o fluxo de coleta oficial (`main.py` sem `--mostrar`, `pipeline.py`, `analisar.py`) utilizado para gerar os dados dos **Ambientes A e B** para o artigo SBC.
   - A nova camada híbrida e interativa deve ser construída como um **módulo complementar isolado** (ex.: `demo_hibrida.py` e/ou interface web dedicada), gravando eventuais logs de demonstração em pasta separada para nunca contaminar `Resultados/experimentos`.

---

## 2. Histórico Consolidado da Conversa e Evolução da Solução

### 2.1. Diagnóstico Inicial (Problema Apresentado pelo Usuário)
* **Cenário atual:** O projeto atual possui forte rigor técnico e analítico (comparação Edge vs. Cloud em 3 cenários progressivos, medindo `proc_ms`, `rtt_or_e2e_ms`, P95, `payload_bytes`, FPS efetivo e concordância entre Edge e Cloud).
* **Problema percebido:** Perante projetos de outras equipes da disciplina de Redes Multimídia (como minisservidor Torrent com múltiplos seeds, clone interativo do Kahoot em sala e sintetizador musical por visão computacional da posição dos dedos), o projeto atual soa puramente analítico/estático na apresentação.
* **Objetivo:** Elevar o nível demonstrativo e interativo sem perder o rigor técnico da pesquisa.

### 2.2. Ideias Levantadas e Avaliação Crítica
Foram propostas 5 ideias iniciais para enriquecer o projeto:
1. **Dashboard Web / Ao Vivo de "Raio-X" da Rede e do Quadro** (telemetria em tempo real de latência vs. meta de `33,33 ms` para 30 FPS, payload JPEG, FPS e estado Edge/Cloud).
2. **Modo Híbrido "Sentinela na Borda" com Gatilho de Movimento** (triagem leve no Edge; envio à EC2 apenas quando movimento é detectado, economizando banda).
3. **Simulador Interativo de Condições de Rede** (`tc netem` / atraso artificial para mostrar ponto de virada).
4. **Comparador Visual "Caça ao Artefato"** (Original vs. compressão JPEG da Cloud vs. divergência de máscaras).
5. **Modo "Arena / Teste Ao Vivo" com Webcam ou Vídeo Escolhido pela Turma**.

### 2.3. Análise Crítica do Usuário e Fusão das Ideias (Decisão Arquitetural)
O usuário identificou os pontos fracos isolados das ideias 2 e 5 e definiu a arquitetura final:
* **Ponto fraco da Ideia 5 isolada:** Fazer apenas troca ao vivo entre cenários 1, 2 e 3 repete uma comparação que já foi respondida sistematicamente no artigo.
* **Ponto fraco da Ideia 2 isolada:** Rodar o modo híbrido apenas sobre vídeos pré-carregados limita a interação com o público em sala.
* **Solução Definida (Fusão das Ideias 2 + 5 + Telemetria Visual):**
  * Mantém-se intacto o protocolo rigoroso de comparação **Edge vs. Cloud nos Ambientes A e B** para gerar os dados estatísticos e gráficos do artigo.
  * Cria-se uma **camada interativa e inteligente** que implementa a **rede adaptativa/híbrida** (alterna dinamicamente entre processamento local no Edge e disparo para a nuvem EC2 somente quando há detecção de movimento) **combinada com um seletor de entrada interativo** (permitindo escolher na hora entre **Webcam ao vivo** ou **Vídeo de teste via seleção/upload**).
  * **Valor da entrega (frase-chave do usuário):** *"Dessa forma temos um sistema que deixa de ser apenas uma comparação e se torna uma demo de economia e aplicação de redes multimídia em tempo real enviando dados em tempo de execução."*

---

## 3. Arquitetura Técnica da Solução Completa

O projeto passa a operar em **dois trilhos paralelos e independentes**:

```text
TRILHO 1: COLETA CIENTÍFICA OFICIAL (Artigo SBC - Ambientes A e B)
[Vídeos .mp4 fixos] ---> [main.py (--modo edge / cloud)] ---> [EC2: servidor.py]
                                |
                                v
                   [Resultados/experimentos/*.csv] ---> [analisar.py] ---> Gráficos PNG

TRILHO 2: DEMO INTERATIVA HÍBRIDA EM TEMPO REAL (Apresentação em Sala)
[Webcam Ao Vivo OU Upload/Seleção de Vídeo]
        |
        v
[Sentinela Local no Edge (320x240 leve)]
        |
        +---> SEM MOVIMENTO ---> Fica 100% no Edge (0 KB enviados, economia de banda)
        |
        +---> COM MOVIMENTO ---> Codifica JPEG ---> POST /detectar ---> [EC2: servidor.py]
                                                                               |
        +<-- Desenha Bounding Boxes + Telemetria Ao Vivo (FPS, RTT, MB) <------+
```

---

## 4. Plano de Implementação Linear em 5 Blocos

### Bloco 1 — Limpeza e Preparação do Ambiente Local

**Objetivo:** Remover resíduos de testes preliminares e garantir que o ambiente Python local esteja pronto.

1. **Limpar dados de testes antigos:**
   - Acesse a pasta `Resultados/experimentos` do projeto.
   - Exclua todos os arquivos antigos (`quadros_*.csv`, `execucoes_*.csv`, `ambiente_*.json` e imagens `.png`). Eles são de testes locais sem EC2 e não devem ser misturados com os dados oficiais.
2. **Verificar/Criar Ambiente Virtual Python no PC:**
   - Abra o terminal integrado do VS Code (`Ctrl + '`) na raiz do projeto.
   - Crie e ative o ambiente virtual:
     - **Windows (PowerShell):**
       ```powershell
       python -m venv .venv
       .\.venv\Scripts\Activate.ps1
       ```
     - **Linux / macOS:**
       ```bash
       python3 -m venv .venv
       source .venv/bin/activate
       ```
   - Instale as dependências locais:
     ```bash
     pip install -r requirements.txt
     ```

---

### Bloco 2 — Lógica Híbrida (Sentinela na Borda) + Fonte Interativa (Webcam ou Vídeo)

**Objetivo:** Criar a camada demonstrativa sem alterar `main.py` ou `pipeline.py`.

#### Regras de Negócio da Camada Híbrida (`demo_hibrida.py` / interface web)
1. **Seleção de Fonte de Entrada:**
   - Modo `webcam`: captura quadros em tempo real da câmera do notebook/PC (`cv2.VideoCapture(0)`).
   - Modo `video`: recebe um arquivo `.mp4` escolhido ou enviado pelo usuário na hora (rodando em loop contínuo na apresentação).
2. **Triagem Local (Sentinela na Borda):**
   - Redimensiona o quadro para uma escala leve (`320x240`), converte para tons de cinza e aplica desfoque gaussiano `(15, 15)`.
   - Calcula `cv2.absdiff` entre o quadro atual e o anterior.
   - Se algum contorno ultrapassar a área mínima de gatilho, ativa o estado **MOVIMENTO DETECTADO** e mantém um *cooldown* (ex.: `10` quadros) para evitar chaveamento intermitente ("pisca-pisca") entre Edge e Cloud.
3. **Decisão de Roteamento em Tempo de Execução:**
   - **Sem movimento:** Não codifica nem envia pacote HTTP para a EC2. Incrementa o contador de **bytes economizados** com o tamanho que o JPEG teria caso fosse transmitido.
   - **Com movimento:** Codifica o quadro redimensionado (`CENARIOS[cenario]["tamanho"]` e `CENARIOS[cenario]["jpeg"]`) e envia via `HTTP POST /detectar` para a instância EC2, medindo `rtt_ms` e exibindo `proc_ms` e as `boxes` retornadas.
4. **Telemetria Visual na Tela (HUD / Dashboard):**
   - Exibir em tempo real:
     - Fonte ativa (`WEBCAM` ou nome do vídeo).
     - Estado atual da rede (`EDGE (SEM ENVIO)` em verde/ciano vs. `CLOUD EC2 (GATILHO)` em destaque).
     - FPS efetivo atual.
     - Porcentagem de quadros enviados à nuvem.
     - Latência ponta a ponta (`RTT` em ms) e tempo de processamento remoto (`proc_ms`).
     - Volume total enviado (`MB`) vs. volume economizado (`MB`).

#### Código Base de Referência (`demo_hibrida.py`)

```python
"""Demo híbrida interativa: triagem leve no Edge + envio à EC2 só quando há movimento.

Exemplos de uso:
  Webcam:
    python demo_hibrida.py --fonte webcam --url http://IP_DA_EC2:8000 --token um-segredo

  Vídeo escolhido/enviado na hora:
    python demo_hibrida.py --fonte video --caminho caminho/do/video.mp4 --url http://IP_DA_EC2:8000 --token um-segredo
"""
import argparse
import os
import time
import uuid
from pathlib import Path

import cv2
import requests

from pipeline import CENARIOS


class SentinelaLocal:
    """Triagem super leve no Edge para decidir se vale gastar rede e EC2."""

    def __init__(self, limiar_pixel=25, area_min_gatilho=1200, cooldown_quadros=10):
        self.limiar_pixel = limiar_pixel
        self.area_min_gatilho = area_min_gatilho
        self.cooldown_quadros = cooldown_quadros
        self.anterior_pequeno = None
        self.restante_cooldown = 0

    def ha_movimento(self, quadro_bgr):
        pequeno = cv2.resize(quadro_bgr, (320, 240), interpolation=cv2.INTER_AREA)
        cinza = cv2.cvtColor(pequeno, cv2.COLOR_BGR2GRAY)
        cinza = cv2.GaussianBlur(cinza, (15, 15), 0)

        if self.anterior_pequeno is None:
            self.anterior_pequeno = cinza
            return False

        diff = cv2.absdiff(self.anterior_pequeno, cinza)
        self.anterior_pequeno = cinza

        _, thresh = cv2.threshold(diff, self.limiar_pixel, 255, cv2.THRESH_BINARY)
        thresh = cv2.dilate(thresh, None, iterations=2)
        contornos, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        movimento_agora = any(cv2.contourArea(c) >= self.area_min_gatilho for c in contornos)

        if movimento_agora:
            self.restante_cooldown = self.cooldown_quadros
            return True

        if self.restante_cooldown > 0:
            self.restante_cooldown -= 1
            return True

        return False


def abrir_fonte(fonte, caminho, indice_cam):
    if fonte == "webcam":
        cap = cv2.VideoCapture(indice_cam)
        origem_label = f"WEBCAM ({indice_cam})"
    else:
        if not caminho or not Path(caminho).exists():
            raise FileNotFoundError(f"Vídeo não encontrado: {caminho}")
        cap = cv2.VideoCapture(str(caminho))
        origem_label = f"VIDEO: {Path(caminho).name}"

    if not cap.isOpened():
        raise RuntimeError(f"Não foi possível abrir a fonte: {origem_label}")
    return cap, origem_label


def main():
    p = argparse.ArgumentParser(description="Demo Híbrida Edge + Cloud com Webcam ou Vídeo")
    p.add_argument("--fonte", choices=["webcam", "video"], required=True)
    p.add_argument("--caminho", help="Caminho do vídeo .mp4 (obrigatório quando --fonte video)")
    p.add_argument("--indice-cam", type=int, default=0, help="Índice da webcam (padrão: 0)")
    p.add_argument("--cenario", type=int, choices=[1, 2, 3], default=2,
                   help="Cenário usado quando envia para a EC2 (padrão: 2)")
    p.add_argument("--limiar", type=int, default=25)
    p.add_argument("--url", required=True, help="Ex.: http://IP_DA_EC2:8000")
    p.add_argument("--token", default=os.getenv("API_TOKEN", ""))
    args = p.parse_args()

    cap, origem_label = abrir_fonte(args.fonte, args.caminho, args.indice_cam)
    sentinela = SentinelaLocal(limiar_pixel=args.limiar)
    sessao = f"demo-{uuid.uuid4().hex[:8]}"

    url_base = args.url.rstrip("/")
    http = requests.Session()
    http.headers.update({"X-Token": args.token, "Content-Type": "image/jpeg"})

    w, h = CENARIOS[args.cenario]["tamanho"]
    qualidade_jpg = CENARIOS[args.cenario]["jpeg"]

    quadros_totais = 0
    quadros_enviados_cloud = 0
    bytes_economizados_estimados = 0
    bytes_enviados = 0
    t_inicio = time.perf_counter()

    print(f"Iniciando demo em {origem_label} | Cenário Cloud: {args.cenario} ({w}x{h}) | Pressione 'q' para sair")

    try:
        while True:
            ok, quadro = cap.read()
            if not ok:
                if args.fonte == "video":
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                break

            quadros_totais += 1
            quadro_red = cv2.resize(quadro, (w, h), interpolation=cv2.INTER_AREA)
            enviar_cloud = sentinela.ha_movimento(quadro_red)

            _, jpg_ref = cv2.imencode(".jpg", quadro_red, [cv2.IMWRITE_JPEG_QUALITY, qualidade_jpg])
            tam_jpg = len(jpg_ref.tobytes())

            caixas = []
            modo_atual = "EDGE (SEM ENVIO)"
            rtt_ms = 0.0
            proc_ms = 0.0

            if enviar_cloud:
                t0 = time.perf_counter()
                resp = http.post(
                    f"{url_base}/detectar",
                    data=jpg_ref.tobytes(),
                    timeout=15,
                    params={"sessao": sessao, "cenario": args.cenario, "limiar": args.limiar},
                )
                resp.raise_for_status()
                rtt_ms = (time.perf_counter() - t0) * 1000
                dados_resp = resp.json()
                caixas = dados_resp.get("boxes", [])
                proc_ms = dados_resp.get("proc_ms", 0.0)
                modo_atual = "CLOUD EC2 (GATILHO)"
                quadros_enviados_cloud += 1
                bytes_enviados += tam_jpg
            else:
                bytes_economizados_estimados += tam_jpg

            for x, y, cw, ch in caixas:
                cv2.rectangle(quadro_red, (x, y), (x + cw, y + ch), (0, 255, 0), 2)

            elapsed = max(time.perf_counter() - t_inicio, 1e-6)
            fps_atual = quadros_totais / elapsed
            pct_enviado = (quadros_enviados_cloud / quadros_totais) * 100

            cv2.putText(quadro_red, f"{origem_label} | {modo_atual}", (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
            cv2.putText(quadro_red,
                        f"FPS: {fps_atual:.1f} | Enviados: {pct_enviado:.0f}% | RTT: {rtt_ms:.1f}ms (proc: {proc_ms:.1f}ms)",
                        (10, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
            cv2.putText(quadro_red,
                        f"Enviado: {bytes_enviados / (2**20):.2f} MB | Economizado ~: {bytes_economizados_estimados / (2**20):.2f} MB",
                        (10, 82), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (100, 255, 100), 2)

            cv2.imshow("Demo Hibrida - Redes e Multimidia", quadro_red)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
```

*(Nota para evolução opcional no VS Code via Codex: Caso se deseje uma interface Web local com botão de upload de vídeo/seleção de webcam e gráficos em tempo real no navegador, criar um app FastAPI/HTML local que consuma esse mesmo fluxo sem modificar `servidor.py` nem `main.py`.)*

---

### Bloco 3 — Servidor na EC2 (`servidor.py`) Compatível com o Modo Híbrido

**Objetivo:** Garantir que o servidor FastAPI na AWS EC2 atenda tanto às requisições da coleta oficial (`main.py`) quanto aos disparos condicionais da demo híbrida (`demo_hibrida.py`).

1. **Compatibilidade nativa:** O `servidor.py` existente já expõe:
   - `GET /ambiente` (retorna SO, vCPUs, RAM, versão do Python e OpenCV).
   - `POST /detectar` (recebe bytes JPEG no corpo da requisição, parâmetros `sessao`, `cenario`, `limiar` e cabeçalho `X-Token`).
2. **Atenção operacional importante:**
   - O `servidor.py` atual mantém um dicionário `sessoes = {}` que é limpo (`sessoes.clear()`) sempre que um novo `sessao` ID chega.
   - Portanto, **nunca** execute `main.py --modo cloud` (Ambiente A ou B) ao mesmo tempo que a `demo_hibrida.py` ou que o colega esteja testando.

---

### Bloco 4 — Passo a Passo no Console da AWS (Guia para Iniciantes)

**Objetivo:** Criar a máquina virtual na AWS usando os $100 de crédito, liberar a porta 8000 e obter o acesso SSH.

#### Etapa 4.1: Acessar o Serviço EC2
1. Entre no **AWS Management Console** (`console.aws.amazon.com`).
2. No canto superior direito, verifique a **Região** selecionada (ex.: `us-east-1` N. Virginia ou `sa-east-1` São Paulo). **Anote essa região** para a tabela do artigo.
3. Na barra de pesquisa no topo, digite `EC2` e clique no resultado **EC2**.

#### Etapa 4.2: Criar a Instância Virtual (Launch Instance)
1. No painel EC2, clique no botão laranja **Launch instance** (Executar instância).
2. **Name and tags:** Em *Name*, digite `servidor-redes-multimidia`.
3. **Application and OS Images (Amazon Machine Image):**
   - Clique no ícone **Ubuntu**.
   - Em *Amazon Machine Image (AMI)*, mantenha **Ubuntu Server 24.04 LTS** (ou `22.04 LTS`) com arquitetura **64-bit (x86)**.
4. **Instance type (Tipo de instância):**
   - Selecione `t3.small` (2 vCPUs, 2 GB RAM) ou `t3.micro` (2 vCPUs, 1 GB RAM) — são baratas, suficientes para o OpenCV headless e consomem pouquíssimo dos seus $100 de crédito.
5. **Key pair (login):**
   - Clique em **Create new key pair**.
   - *Key pair name:* `chave-ec2-ufpa`.
   - *Key pair type:* `RSA`.
   - *Private key file format:* `.pem`.
   - Clique em **Create key pair**. O navegador baixará o arquivo `chave-ec2-ufpa.pem`. Guarde-o na pasta do projeto (ou em local seguro, sem enviá-lo ao Git público).
6. **Network settings (Configurações de rede e Firewall):**
   - Marque **Allow SSH traffic from** (deixe `Anywhere` durante os testes rápidos ou `My IP` para maior segurança).
   - Clique no botão **Edit** no canto superior direito de *Network settings*.
   - Clique em **Add security group rule** e preencha:
     - **Type:** `Custom TCP`
     - **Port range:** `8000`
     - **Source type:** `Anywhere` (`0.0.0.0/0`) durante os testes iniciais — *Dica: antes da coleta oficial, restrinja para `My IP` + o IP público do colega, conforme o protocolo.*
7. Clique no botão laranja **Launch instance** no canto inferior direito.
8. Clique em **View all instances** e aguarde até a coluna *Instance state* mudar para **Running** (verde).

#### Etapa 4.3: Obter o IP Público e Conectar via Terminal (SSH)
1. Marque a caixa de seleção ao lado da instância `servidor-redes-multimidia`.
2. Na aba inferior **Details**, localize e copie o **Public IPv4 address** (ex.: `54.232.10.20`). Este será o seu `IP_DA_EC2`.
   - *Atenção:* Toda vez que você parar (`Stop`) e iniciar (`Start`) a instância novamente, **esse IP público muda** e deve ser copiado de novo.
3. Abra o terminal na pasta onde está o arquivo `chave-ec2-ufpa.pem`:
   - *(Somente Linux/macOS)* Ajuste a permissão da chave:
     ```bash
     chmod 400 chave-ec2-ufpa.pem
     ```
   - Conecte na máquina Ubuntu da AWS:
     ```bash
     ssh -i chave-ec2-ufpa.pem ubuntu@IP_DA_EC2
     ```
   - Quando aparecer a mensagem `Are you sure you want to continue connecting (yes/no)?`, digite `yes` e tecle `Enter`.

---

### Bloco 5 — Subir o Código na EC2, Rodar a Demo Interativa e Fazer a Coleta Oficial

#### Etapa 5.1: Configurar o Servidor Dentro da EC2
1. No terminal SSH conectado à EC2, prepare as pastas e o Python:
   ```bash
   sudo apt update
   sudo apt install -y python3-venv python3-pip
   mkdir -p ~/projeto
   ```
2. **Em outro terminal no seu PC local** (na raiz do projeto), envie os 3 arquivos necessários para a EC2 via `scp`:
   ```bash
   scp -i chave-ec2-ufpa.pem servidor.py pipeline.py requirements-servidor.txt ubuntu@IP_DA_EC2:~/projeto/
   ```
3. **Voltando ao terminal SSH da EC2**, crie o ambiente virtual, instale as bibliotecas e inicie o servidor FastAPI:
   ```bash
   cd ~/projeto
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-servidor.txt
   API_TOKEN=um-segredo uvicorn servidor:app --host 0.0.0.0 --port 8000
   ```
   - O terminal exibirá `Uvicorn running on http://0.0.0.0:8000`. Deixe esse terminal aberto.

#### Etapa 5.2: Validar e Apresentar a Demo Interativa Híbrida (No PC Local)
Com o servidor rodando na EC2, abra um terminal no seu PC (com `.venv` ativo) e teste:

1. **Teste com Webcam ao vivo:**
   ```bash
   python demo_hibrida.py --fonte webcam --cenario 2 --url http://IP_DA_EC2:8000 --token um-segredo
   ```
2. **Teste com Vídeo escolhido/enviado na hora:**
   ```bash
   python demo_hibrida.py --fonte video --caminho Vídeos/seu_video.mp4 --cenario 2 --url http://IP_DA_EC2:8000 --token um-segredo
   ```
   - Pressione `q` na janela de vídeo para encerrar.

#### Etapa 5.3: Executar a Coleta Científica Oficial para o Artigo (Ambientes A e B)
Quando for gerar os resultados reais para o artigo SBC:

1. Certifique-se de que **nenhum outro processo** está acessando a EC2 e que a pasta `Resultados/experimentos` está vazia.
2. Execute a coleta do modo **Edge**:
   ```bash
   python main.py --modo edge
   ```
3. Execute a coleta do modo **Cloud** apontando para a EC2:
   ```bash
   python main.py --modo cloud --url http://IP_DA_EC2:8000 --token um-segredo
   ```
4. Gere as tabelas estatísticas e gráficos finais:
   ```bash
   python analisar.py
   ```
5. Salve uma cópia da pasta `Resultados/experimentos` como `Ambiente_A` (e repita no computador/rede do colega salvando como `Ambiente_B`).

#### Etapa 5.4: Economia de Créditos AWS (Obrigatório ao Finalizar)
Sempre que terminar seus testes ou a apresentação em sala:
1. Volte ao **Console da AWS -> EC2 -> Instances**.
2. Selecione a instância `servidor-redes-multimidia`.
3. Clique no menu superior **Instance state** -> **Stop instance** (Interromper instância).
4. Confirme que o estado mudou para **Stopped**. Isso interrompe a cobrança por hora de computação e preserva seus **$100 de crédito**.