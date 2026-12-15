# Preparar e usar a EC2

O servidor existente do artigo roda na EC2. A interface web e a sentinela ficam
no PC local; imagens não são enviadas pelo navegador diretamente à AWS. O
backend local envia à EC2 somente as sequências candidatas.

## Criar a instância

1. Entre em `console.aws.amazon.com`, pesquise **EC2** e abra o serviço.
2. Use a região `us-east-2` (US East, Ohio), definida para esta conta. Mantenha
   essa região durante toda a coleta e registre-a nos metadados do ambiente.
3. Em **Instances**, escolha **Launch instances**.
4. Dê o nome `servidor-redes-multimidia`.
5. Em **Application and OS Images**, selecione Ubuntu Server 24.04 LTS, x86-64.
6. Escolha `t3.small` (2 vCPUs, 2 GB RAM), On-Demand, e registre tipo e região.
   Em **Advanced details**, selecione o modo de créditos `Standard` para evitar
   cobrança por créditos excedentes; registre o modo, pois o desempenho pode
   cair quando os créditos de CPU se esgotarem.
7. Em **Key pair**, crie uma chave RSA `.pem` e guarde-a fora do Git.
8. Em **Network settings**, crie um security group com:
   - SSH, porta 22, origem **My IP**.
   - Custom TCP, porta 8000, origem **My IP**. Para o Ambiente B, acrescente o
     IP público do colega como outra regra. Não deixe `0.0.0.0/0`.
9. Use um volume raiz gp3 de 10 GB e confirme **Delete on termination**.
10. Clique **Launch instance**, aguarde **Running** e copie o **Public IPv4
   address**. Se parar e iniciar a instância, confira o IP de novo.

## Instalar e iniciar o servidor

No PowerShell local, na raiz deste projeto, defina o IP e a chave:

```powershell
$env:EC2_IP = "IP_PUBLICO_EC2"
$env:EC2_KEY = ".\chave-ec2-ufpa.pem"
ssh -i $env:EC2_KEY ubuntu@$env:EC2_IP
```

No terminal SSH, instale os utilitários Python e prepare a pasta. Ubuntu 24.04
usa Python 3.12 como `python3` padrão:

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip
mkdir -p ~/projeto
```

Em outro PowerShell local, envie os arquivos do servidor e a unidade do `systemd`:

```powershell
scp -i $env:EC2_KEY servidor.py pipeline.py requirements-servidor.txt requirements-compartilhados.txt ubuntu@${env:EC2_IP}:~/projeto/
scp -i $env:EC2_KEY deploy/redes-multimidia.service ubuntu@${env:EC2_IP}:/tmp/
```

Crie um token temporário no arquivo `.env` local (esse arquivo já é ignorado pelo
Git) e configure o endereço atual da EC2. Envie o arquivo por SSH e mantenha
permissão restrita:

```powershell
$randomBytes = New-Object byte[] 32
$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($randomBytes)
$apiToken = [BitConverter]::ToString($randomBytes).Replace("-", "").ToLowerInvariant()
[System.IO.File]::WriteAllText((Join-Path (Get-Location) ".env"), "API_TOKEN=$apiToken`nCLOUD_URL=http://$($env:EC2_IP):8000`n", [System.Text.Encoding]::ASCII)
scp -i $env:EC2_KEY .env ubuntu@${env:EC2_IP}:~/projeto/.env
ssh -i $env:EC2_KEY ubuntu@$env:EC2_IP "chmod 600 ~/projeto/.env"
```

Volte ao SSH, instale as dependências e ative o serviço:

```bash
cd ~/projeto
python3 -m venv .venv
.venv/bin/pip install -r requirements-servidor.txt
sudo install -o root -g root -m 644 /tmp/redes-multimidia.service /etc/systemd/system/redes-multimidia.service
sudo systemctl daemon-reload
sudo systemctl enable --now redes-multimidia.service
sudo systemctl status redes-multimidia.service --no-pager
```

O serviço reinicia automaticamente se a instância reiniciar. Os logs ficam em
`sudo journalctl -u redes-multimidia.service -f`. O arquivo `.env` local contém
o token e não deve ser commitado. No PowerShell local, carregue as variáveis
desse arquivo para usar a coleta Cloud e a API local da demo:

```powershell
$config = @{}
Get-Content .env | ForEach-Object { $key, $value = $_ -split "=", 2; $config[$key] = $value }
$env:CLOUD_URL = $config.CLOUD_URL
$env:API_TOKEN = $config.API_TOKEN
$env:WEB_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.\.venv\Scripts\python.exe -m uvicorn demo_web.app:app --host 127.0.0.1 --port 8080
```

Em outro terminal PowerShell, copie `frontend/.env.local.example` para
`frontend/.env.local`, entre em `frontend/` e execute `npm.cmd ci` e
`npm.cmd run dev`. Abra `http://localhost:3000`, permita a webcam ou selecione um
vídeo. A interface aceita uma sessão ativa por vez. Encerre a demo antes da coleta.

## Coleta científica

Use os mesmos vídeos, parâmetros, Python/OpenCV/NumPy e cinco repetições. A
coleta Edge × Cloud pode começar no Ambiente A sem esperar pelo B; quando B
estiver disponível, repita nele o mesmo protocolo. Pare a demo antes de executar
a coleta Cloud. Mantenha os dados
de cada ambiente em diretórios separados:

```powershell
.\.venv\Scripts\python.exe main.py --modo edge --saida Resultados/Ambiente_A
.\.venv\Scripts\python.exe main.py --modo cloud --url $env:CLOUD_URL --token $env:API_TOKEN --saida Resultados/Ambiente_A
.\.venv\Scripts\python.exe analisar.py --entrada Resultados/Ambiente_A
```

No Ambiente B, use `Resultados/Ambiente_B`; depois copie os CSVs para análise.
Guarde também os arquivos `ambiente_*.json` junto dos dados.

## Encerrar e controlar custos

1. Encerre o Uvicorn no SSH com `Ctrl+C`.
2. No Console AWS, abra **EC2 → Instances**.
3. Selecione a instância e escolha **Instance state → Stop instance**.
4. Confirme o estado **Stopped**. Antes de usar novamente, inicie a instância,
   copie o novo IP público e atualize `CLOUD_URL`.

O servidor usa HTTP na porta 8000. Restrinja o security group aos IPs
necessários, use token temporário e não envie imagens pessoais ou sensíveis.
