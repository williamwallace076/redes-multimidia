# Tutorial de apresentação: demonstração Edge–Cloud

Guia para iniciar a EC2, a API Python local e a interface Next.js antes da apresentação. Inclui um roteiro falado e solução de problemas comuns.

> **Escopo:** este é um roteiro para a demonstração interativa. Os valores mostrados pela telemetria variam conforme câmera, cena, perfil e rede; são ilustrativos e não devem ser apresentados como resultados da bateria científica do artigo. Não registrar nem reutilizar métricas, capturas de tela ou contagens desta demonstração como resultados experimentais.

## 1. Como as partes se conectam

```text
Webcam USB ou vídeo local
        ↓
Navegador no PC (localhost:3000)
        ↓ WebSocket local
API Python / sentinela Edge (localhost:8080)
        ↓ HTTP, somente quando há evento candidato
API de detecção na EC2 (porta 8000)
        ↓
Resultado retorna à interface
```

- A webcam USB é a fonte de vídeo; o PC atua como gateway/nó Edge.
- A interface Next.js roda no PC local.
- A API Python local captura/processa os quadros e, quando necessário, consulta a API na EC2.
- O token da EC2 fica no ambiente do processo Python local, nunca no frontend.
- A conexão atual com a EC2 usa HTTP. Restrinja a porta 8000 ao IP público do apresentador e não use imagens sensíveis.

## 2. Preparação antes do dia

Faça estes passos antes da apresentação, não durante a fala:

1. Confirme que a EC2 está criada na região esperada e que o serviço `redes-multimidia.service` está instalado.
2. Confirme o Node.js (20.9 ou superior) e o ambiente Python do projeto.
3. Faça uma execução completa com a mesma webcam, navegador, perfil de rede e sala que serão usados na apresentação.
4. Verifique a permissão de câmera no navegador; o microfone não é usado.
5. Deixe o arquivo `.env` local e `frontend/.env.local` preparados. Não mostre nem compartilhe seus conteúdos.
6. Pare a EC2 ao terminar o ensaio se não for usá-la até a apresentação.

O arquivo `.env` da raiz deve conter `API_TOKEN` válido para o servidor e pode conter `CLOUD_URL`. O arquivo `frontend/.env.local` deve apontar o frontend para `http://127.0.0.1:8080`. Esses arquivos não devem ser enviados ao Git nem projetados na tela.

## 3. Iniciar e conferir a EC2

### 3.1 Iniciar a instância

1. No Console AWS, selecione a região `us-east-2` (Ohio).
2. Abra **EC2 → Instances**, selecione a instância e escolha **Instance state → Start instance**.
3. Aguarde o estado **Running** e os status checks ficarem prontos.
4. Copie o **Public IPv4 address** atual. O IP pode mudar depois de parar e iniciar a instância.
5. Em **Security Groups → Inbound rules**, confirme:
   - TCP 8000 liberada somente para o IP público atual do apresentador (`My IP`);
   - SSH (TCP 22) limitado ao IP autorizado, se for necessário entrar por SSH;
   - não use `0.0.0.0/0` para essas portas.

### 3.2 Conferir a API remota

Se o serviço `systemd` já estiver configurado, normalmente basta confirmar que está ativo. Se necessário, conecte-se por SSH a partir do PowerShell:

```powershell
$env:EC2_IP = "IP_PUBLICO_ATUAL_DA_EC2"
$env:EC2_KEY = ".\caminho\para\chave-ec2.pem"
ssh -i $env:EC2_KEY ubuntu@$env:EC2_IP
```

No terminal SSH:

```bash
sudo systemctl status redes-multimidia.service --no-pager
```

Se estiver parado:

```bash
sudo systemctl start redes-multimidia.service
sudo systemctl status redes-multimidia.service --no-pager
```

Para inspecionar falhas recentes sem imprimir arquivos de configuração:

```bash
sudo journalctl -u redes-multimidia.service -n 40 --no-pager
```

O serviço executa `uvicorn servidor:app` na porta 8000. Não inicie uma segunda cópia manual se o serviço já estiver ativo.

### 3.3 Preparar o terminal da API local

Abra um PowerShell na raiz do projeto. Este será o terminal usado para iniciar a API local na seção 4; mantenha-o aberto. Informe o IP público atual, carregue o token do `.env` local sem imprimi-lo e configure o backend da apresentação:

```powershell
$env:EC2_IP = "IP_PUBLICO_ATUAL_DA_EC2"

$localConfig = @{}
Get-Content .env | ForEach-Object {
  if ($_ -match '^\s*([^#=]+?)\s*=\s*(.*)$') {
    $localConfig[$matches[1].Trim()] = $matches[2].Trim()
  }
}

$env:API_TOKEN = $localConfig["API_TOKEN"]
$env:CLOUD_URL = "http://$($env:EC2_IP):8000"
$env:WEB_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"

if (-not $env:API_TOKEN) { throw "API_TOKEN não foi encontrado no .env local." }
```

Teste a conexão e a autenticação sem exibir o token:

```powershell
$headers = @{ "X-Token" = $env:API_TOKEN }
$remoteInfo = Invoke-RestMethod `
  -Uri "$env:CLOUD_URL/ambiente" `
  -Headers $headers `
  -TimeoutSec 10

Write-Host "API EC2 respondeu. OpenCV remoto: $($remoteInfo.opencv)"
```

Se o teste falhar, confira o IP atual, os status checks, a regra TCP 8000 e o token configurado no serviço EC2. Não cole o token em comandos que ficarão no histórico nem em mensagens.

## 4. Iniciar a API Python local (Edge/backend)

No mesmo PowerShell preparado na seção 3.3, ainda na raiz do projeto, inicie a API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn demo_web.app:app --host 127.0.0.1 --port 8080
```

Deixe esse terminal aberto. Em outro PowerShell, valide que a API local está online e reconhece a configuração da Cloud:

```powershell
$localInfo = Invoke-RestMethod -Uri "http://127.0.0.1:8080/api/config" -TimeoutSec 5
$localInfo
```

O resultado esperado informa `cloud_configured: True`, o host da EC2 e se o token está configurado. Esse endpoint não deve retornar o token.

Se as dependências da API ainda não estiverem instaladas, faça isso antes do dia:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
```

## 5. Iniciar a interface web

Abra outro PowerShell:

```powershell
Set-Location frontend
```

Na primeira configuração, crie o arquivo de ambiente a partir do exemplo:

```powershell
if (-not (Test-Path .env.local)) {
  Copy-Item .env.local.example .env.local
}
```

O conteúdo esperado de `.env.local` aponta para a API local, não para a EC2:

```text
NEXT_PUBLIC_BACKEND_URL=http://127.0.0.1:8080
```

Instale as dependências antes da apresentação, se ainda não o fez:

```powershell
npm.cmd ci
```

Inicie o frontend:

```powershell
npm.cmd run dev
```

Deixe o terminal aberto e navegue no Edge ou Chrome para:

```text
http://localhost:3000
```

`localhost` permite ao navegador solicitar acesso à webcam. Não abra a página por um endereço HTTP público.

## 6. Iniciar a demonstração na interface

1. Conecte a webcam USB antes de abrir a página, se possível.
2. No painel **Fonte de Captura**, selecione **Webcam** ou **Arquivo Local**.
3. Para webcam, permita o acesso quando o navegador solicitar e selecione o dispositivo correto. Use **Buscar câmeras novamente** se a lista estiver vazia.
4. Para arquivo, selecione um vídeo adequado e autorizado para apresentação.
5. Selecione o perfil de resolução. O perfil escolhido afeta a preparação e o processamento Cloud; a sentinela local atua como triagem.
6. Ajuste o limiar somente se necessário. Um limiar mais sensível pode gerar mais candidatos; o comportamento depende da cena e da iluminação.
7. Clique **Iniciar** e aguarde o estado do pipeline. A interface verifica a API local e esta verifica a conectividade com a EC2.
8. Acompanhe o vídeo, o estágio Edge/Rede/Cloud e os cartões de telemetria.
9. Ao terminar, clique **Encerrar** para liberar a câmera e fechar a sessão.

Uma sessão ativa por vez é permitida nesta máquina. Não execute simultaneamente a coleta científica `main.py --modo cloud`.

## 7. Como explicar a tela sem extrapolar

- **Edge:** triagem local dos quadros recebidos; nessa etapa é identificado um candidato, não uma classificação semântica de pessoa ou animal.
- **Rede:** quando há candidato, o backend local encaminha uma sequência para análise remota.
- **Cloud EC2:** executa o detector disponível e devolve uma decisão para os quadros recebidos. Não afirmar que há reconhecimento facial, classificação de objetos ou armazenamento de longo prazo.
- **Enviados/amostrados e suprimidos:** contagens da sessão interativa atual; podem mudar muito conforme a cena.
- **Payload:** bytes de imagem informados pela aplicação para esta sessão, não uma medição total de todos os bytes no enlace.
- **Banda economizada (estimativa):** valor estimado pela aplicação, não tráfego total medido nem economia financeira.
- **RTT:** tempo observado para a requisição à EC2 e a resposta correspondente, não tempo desde o início real do movimento até um alarme.
- **FPS:** taxa observada durante a sessão, dependente da cena, do equipamento e da rede; não é resultado da bateria científica.

Ao relacionar a demo ao artigo, diga que a bateria Edge–Cloud mediu outra configuração: envio sequencial de cada quadro à EC2. A arquitetura híbrida é uma alternativa discutida teoricamente; os valores que aparecem durante a apresentação não validam nem alteram os resultados científicos.

## 8. Roteiro falado (aproximadamente 2–3 minutos)

Adapte a fala ao que estiver realmente visível. Não memorize nem prometa valores específicos: os indicadores são dinâmicos.

### 1. Contexto e pergunta (20–30 s)

> “Nosso projeto estuda onde executar a detecção de movimento em vídeo: no Edge, próximo à câmera, ou em uma Cloud remota. A pergunta experimental é se o custo de enviar quadros à nuvem compensa nas configurações avaliadas. A câmera USB funciona como fonte de vídeo e o computador conectado a ela atua como gateway Edge; a EC2 é o serviço remoto.”

### 2. Componentes do sistema (30–40 s)

> “A interface no navegador captura a webcam ou um arquivo e se comunica com uma API Python local. Essa API é responsável pela etapa local e, quando necessário, consulta a API de detecção na EC2. As credenciais ficam no backend, não no código JavaScript do navegador.”

### 3. Fluxo visual (40–50 s)

> “A tela organiza o fluxo em três partes: Edge, rede e Cloud. A triagem local identifica quadros candidatos; quando há um candidato, a API local envia dados à EC2. A Cloud responde com a decisão do detector que está implementado. Os indicadores mostram somente esta sessão de demonstração e podem variar com movimento, iluminação, perfil e rede.”

### 4. Leitura crítica e relação com a pesquisa (30–40 s)

> “Esses números ao vivo são ilustrativos, não fazem parte da bateria do artigo. Na bateria científica, com envio sequencial de quadros, o Edge apresentou maior FPS que a Cloud nos três perfis testados no Ambiente A. Isso não prova que a nuvem seja sempre pior; descreve os equipamentos, vídeos e a rota usados. A arquitetura híbrida é uma alternativa teórica para distribuir triagem local e processamento remoto, mas seus benefícios ainda precisariam de um experimento próprio.”

### 5. Fechamento (10–15 s)

> “A contribuição é mostrar o compromisso entre processamento local e comunicação remota com limites explícitos. A demonstração ajuda a visualizar o fluxo; a conclusão quantitativa vem apenas dos dados controlados da bateria Edge–Cloud.”

## 9. Plano de contingência

### A página abre, mas informa que a Cloud não está configurada

- Confirme que `CLOUD_URL` e `API_TOKEN` foram definidos no terminal em que a API local foi iniciada.
- Encerre a API local com `Ctrl+C` e inicie-a novamente no mesmo terminal preparado.
- Consulte `/api/config` e confirme `cloud_configured: True` e `token_configured: True`.

### A API local não alcança a EC2

- Confirme que a instância está **Running** e os status checks estão prontos.
- Verifique se o IP público mudou após reiniciar a instância.
- Atualize `EC2_IP` e `CLOUD_URL` no PowerShell local.
- Confirme no Security Group a regra TCP 8000 para o IP público atual do apresentador.
- Verifique `sudo systemctl status redes-multimidia.service --no-pager` e os logs no servidor.
- Para erro 401, confira se o token local corresponde ao `API_TOKEN` do serviço EC2; não mostre nem envie esse valor.

### A webcam não aparece ou não inicia

- Conecte a webcam antes de abrir a página, feche outros aplicativos que possam estar usando-a e recarregue a lista de câmeras.
- Confirme a permissão de câmera para `localhost` nas configurações do navegador.
- Se necessário, mude temporariamente para **Arquivo Local** para demonstrar o restante do fluxo.

### A interface não alcança a API Python local

- Confirme que o Uvicorn local continua rodando na porta 8080.
- Confirme que `.env.local` aponta para `http://127.0.0.1:8080`.
- Se `.env.local` foi alterado com o servidor Next.js aberto, encerre e reinicie `npm.cmd run dev`.

## 10. Encerramento seguro

1. Clique **Encerrar** na interface.
2. No terminal do frontend, pressione `Ctrl+C`.
3. No terminal da API local, pressione `Ctrl+C`.
4. Se acessou a EC2 por SSH, saia com `exit`.
5. No Console AWS, selecione **Instance state → Stop instance**. Não escolha **Terminate**.
6. Não apague `.env`, `.env.local` ou a chave SSH durante a apresentação; mantenha-os fora do Git e restritos ao computador autorizado.

Ao iniciar a instância em outra ocasião, confira novamente o IP público e as regras de entrada do Security Group.

## 11. Referências internas do projeto

- [`AWS_EC2.md`](./AWS_EC2.md): criação da instância, segurança, serviço `systemd` e deploy do servidor.
- [`DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md`](./DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md): separação entre a bateria científica e a demonstração web.
- [`frontend/README.md`](./frontend/README.md): configuração e execução do Next.js.
- [`frontend/.env.local.example`](./frontend/.env.local.example): endereço padrão da API Python local para o frontend.
