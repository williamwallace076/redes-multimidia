# Organização e método do projeto

O projeto tem dois módulos independentes. Eles compartilham o algoritmo em
`pipeline.py`, mas respondem a perguntas diferentes e guardam seus dados em
locais distintos.

## Módulo do artigo

Os arquivos existentes na raiz continuam sendo a coleta científica:

- `main.py`: executa Edge, Cloud ou EC2 nos vídeos fixos e grava CSV em
  `Resultados/experimentos`.
- `pipeline.py`: cenários 1, 2 e 3 usados pela coleta e pela Cloud da demo.
- `servidor.py`: API FastAPI implantada na EC2.
- `analisar.py`: estatísticas e gráficos dos CSV.
- `comparar_ambientes.py`: relatório agregado A vs. B, mantendo os CSVs brutos
  separados.

Procedimento de coleta: arquivos fixos, mesmos parâmetros e cinco repetições por
vídeo/cenário. A coleta inicial pode ser feita somente no Ambiente A; isso já
permite comparar Edge × Cloud nessa máquina e não depende da disponibilidade de
B. Quando o computador do colega estiver disponível, repetir todo o protocolo em
diretório separado. Não misturar os CSV antes da análise.
Para esta etapa do projeto, a EC2 fica na região `us-east-2` (Ohio), conforme a
região atribuída à conta. Registre a região e o tipo de instância nos metadados
de A e B; resultados Cloud obtidos em outras regiões não devem ser combinados,
pois a latência medida também inclui a rota entre o Brasil e Ohio. Mantenha o
mesmo tipo e modo de créditos T3 durante todas as repetições.
Não execute a demo ao mesmo tempo que a coleta Cloud: o servidor de pesquisa
mantém o estado do detector por sessão e foi planejado para uma coleta por vez.

Exemplo da coleta no Ambiente A (Pentium G4560, 16 GB RAM, SSD SATA). O
diretório de origem é `videos/`; passe os arquivos explicitamente para não
incluir rascunhos:

```powershell
$videos = @(
  '.\videos\V01_objeto_lateral.mp4',
  '.\videos\V02_tronco_lateral.mp4',
  '.\videos\V03_braco_horizontal.mp4'
)
.\.venv\Scripts\python.exe main.py --modo edge --videos $videos --saida Resultados/Ambiente_A
```

Para Cloud, carregue o `.env` sem imprimir o token e execute:

```powershell
$envLines = Get-Content .env
foreach ($line in $envLines) {
  if ($line.StartsWith('API_TOKEN=')) { $env:API_TOKEN = $line.Substring(10) }
  if ($line.StartsWith('CLOUD_URL=')) { $env:CLOUD_URL = $line.Substring(10) }
}
.\.venv\Scripts\python.exe main.py --modo cloud --videos $videos --url $env:CLOUD_URL --saida Resultados/Ambiente_A
.\.venv\Scripts\python.exe analisar.py --entrada Resultados/Ambiente_A
```

No ambiente B, quando disponível, use os mesmos arquivos e parâmetros,
substituindo a pasta de saída por `Resultados/Ambiente_B`. Se cair a conexão,
repita com `--retomar`; o coletor pula combinações concluídas e executa as
ausentes. Ele renova a conexão HTTP entre cada vídeo/cenário para reduzir falhas
de keep-alive. CSVs antigos continuam legíveis, mas não oferecem pareamento por
repetição. A bateria A e seus resultados estão em `Resultados/Ambiente_A`.

## Módulo demonstrativo

`frontend/` é a aplicação Next.js em JavaScript; `demo_web/` é sua API FastAPI
local. O navegador seleciona webcam ou vídeo; o backend roda uma sentinela em
320x240 e guarda quadros recentes em memória. Se a sentinela abre um evento, o
backend envia uma sequência curta (pré-evento e evento) à EC2. A Cloud roda o
cenário selecionado e produz a decisão final. Em repouso, nenhum quadro é enviado
à EC2.
O navegador amostra até 10 quadros por segundo e aguarda cada resposta antes de
enviar outro quadro, evitando filas grandes durante RTTs elevados.

As métricas da demo não são amostras do artigo. A interface mostra payload real
enviado e payload evitado estimado. O payload evitado usa a média móvel dos JPEGs
que foram enviados; não representa economia de CPU, pois a sentinela e a
preparação local dos quadros também consomem recursos.

## Requisitos e ambientes

Use Python 3.12 em Edge e EC2 e registre as versões de Python, OpenCV e NumPy
salvas em `ambiente_*.json`. Instale a variante GUI de OpenCV no PC e a variante
headless na EC2. Mantenha as versões numéricas de OpenCV e NumPy iguais nos dois
ambientes; os arquivos de requisitos fixam versões para as dependências
compartilhadas.

- PC: `pip install -r requirements.txt`
- PC com a API Python da demo: `pip install -r requirements-demo.txt`
- EC2: `pip install -r requirements-servidor.txt`
- Frontend: Node.js 20.9 ou superior; dependências em `frontend/package.json`.

No Windows, os comandos podem chamar diretamente o Python do ambiente virtual,
sem depender de o PATH do Windows já ter sido atualizado:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
```

As imagens e CSV da coleta ficam na pasta indicada por `--saida` (o padrão
continua sendo `Resultados/experimentos`). A demo não grava CSV nesse diretório.
Antes da coleta oficial, use uma pasta limpa por ambiente e confirme que os
dados de testes que devem ser preservados têm cópia.

## Rodar a interface local

Copie `frontend/.env.local.example` para `frontend/.env.local`. Para iniciar a
API Python, configure o endpoint EC2, o token e a origem permitida:

```powershell
$env:CLOUD_URL = "http://IP_PUBLICO_EC2:8000"
$env:API_TOKEN = "token-configurado-no-servidor"
$env:WEB_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"
.\.venv\Scripts\python.exe -m uvicorn demo_web.app:app --host 127.0.0.1 --port 8080
```

Em outro PowerShell, inicie o frontend:

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Abra `http://localhost:3000`, permita a webcam ou selecione um vídeo e inicie a
demonstração. A interface aceita uma sessão ativa por vez. Ao finalizar a demo
ou a coleta, pare a instância EC2 no Console AWS.

O passo a passo de criação da instância, regras de rede e envio do servidor está
em [AWS_EC2.md](AWS_EC2.md).

### Preparação local sem EC2

Para exercitar a interface e o contrato HTTP antes de configurar a AWS, use o
mesmo `servidor.py` localmente e o vídeo sintético de desenvolvimento. Em um
PowerShell, inicie a API que simula o serviço remoto:

```powershell
$env:API_TOKEN = "token-local-de-desenvolvimento"
.\.venv\Scripts\python.exe -m uvicorn servidor:app --host 127.0.0.1 --port 8001
```

Em outro PowerShell, gere o vídeo e inicie a API local da demo:

```powershell
.\.venv\Scripts\python.exe devtools/gerar_video_sintetico.py
$env:CLOUD_URL = "http://127.0.0.1:8001"
$env:API_TOKEN = "token-local-de-desenvolvimento"
.\.venv\Scripts\python.exe -m uvicorn demo_web.app:app --host 127.0.0.1 --port 8080
```

Em um terceiro terminal, entre em `frontend/`, copie `.env.local.example` para
`.env.local` e rode `npm.cmd ci` e `npm.cmd run dev`. Abra
`http://localhost:3000` e escolha `dev_assets/movimento_sintetico.mp4`.
Essa execução confirma apenas o encadeamento local da interface e da API; não
mede latência de rede e não gera resultados para o artigo.

## Limites e interpretação

- A sentinela local é um filtro de tráfego; um evento abaixo do seu limiar não
  chega à Cloud e não pode ser confirmado por ela.
- A EC2 recebe pré-evento e quadros do evento para que o detector tenha contexto.
  Esses quadros entram na contagem de payload transmitido.
- A sentinela usa diferença entre quadros. Os cenários 2 e 3 na Cloud usam MOG2,
  cujo comportamento depende do histórico. O pré-evento dá um fundo inicial,
  mas não equivale a transmitir todos os quadros. Portanto, a demo ilustra uma
  política híbrida; não substitui os resultados Edge x Cloud do artigo.
- Teste com pessoas e vídeos autorizados para exibição. A URL HTTP e o token são
  configurados apenas no backend local; não use essa configuração em rede
  pública sem restringir a porta 8000 aos IPs necessários.
