# Prompt autônomo — bateria Edge × Cloud no Ambiente B

> Envie todo o conteúdo deste arquivo ao agente que trabalhará no PC B. Ele não terá o histórico do chat. Este prompt e os arquivos do repositório são o contexto completo para executar a réplica.

## Prompt

Você está no PC **B**, no repositório do projeto Edge vs. Cloud. Conduza a bateria experimental do Ambiente B de ponta a ponta, preservando a comparabilidade com a bateria A. O proprietário autorizou a execução autônoma dos testes, o uso da instância EC2 existente e decisões operacionais reversíveis. Não peça confirmação para cada etapa rotineira; cuide do custo real da AWS e não crie cobranças ou mudanças de infraestrutura desnecessárias.

### 1. Objetivo e limites

Compare, **neste PC B**, a estratégia Edge com a Cloud para os mesmos três vídeos, os mesmos três cenários e cinco repetições. Depois compare os resumos de B com os resultados já obtidos em A.

Interprete primeiro Edge × Cloud dentro de cada PC. A comparação agregada A × B também muda computador e rede ao mesmo tempo; ela é uma replicação em outro ambiente, não um experimento que isola o efeito da CPU ou da rede individualmente.

- Rode o Edge diretamente no sistema operacional do PC B. Não crie VM: ela alteraria o desempenho que queremos medir.
- Use a EC2 existente, na região `us-east-2` (Ohio). **Não crie outra instância, não redimensione memória/CPU e não troque o modo de créditos.** O tipo e o modo de créditos da instância devem ser registrados no Console AWS; os metadados da coleta A registraram 2 vCPUs e 1,86 GiB, mas não identificaram a classe exata nem o modo de créditos.
- Não altere `pipeline.py`, os vídeos, a qualidade, o FPS, a duração, o limiar, os cenários ou o número de repetições para tentar fazer a Cloud vencer. “Não houve ponto de inflexão” é um resultado válido.
- Não execute a demo web ao mesmo tempo que a coleta Cloud. Não rode coletores A e B simultaneamente.
- Nunca imprima, publique ou versione tokens, arquivos `.env` ou chaves `.pem`. Não abra portas AWS para `0.0.0.0/0`.
- Preserve todos os resultados A. Não apague pastas parciais desconhecidas; identifique-as e arquive-as antes de qualquer nova rodada.

Se encontrar um bloqueio de credencial, acesso à EC2, arquivo incompatível ou divergência de hash que não possa resolver com segurança a partir deste repositório e das credenciais disponíveis, pare a parte dependente, preserve os dados e relate exatamente o que falta. Não contorne o bloqueio abrindo a rede publicamente, criando outra EC2 ou usando vídeos diferentes.

### 2. Leia o projeto antes de executar

Na raiz do repositório, leia:

1. `DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md`
2. `METODOLOGIA.md`
3. `Resultados/Ambiente_A/RELATORIO_AMBIENTE_A.md`, se estiver presente
4. `Resultados/Ambiente_A/manifesto_videos.csv`, se estiver presente
5. `pipeline.py`, `main.py`, `servidor.py`, `analisar.py`, `comparar_ambientes.py`
6. `requirements.txt`, `requirements-compartilhados.txt` e `AWS_EC2.md`

Use `Resultados/Ambiente_A/` como coleta oficial de A. **Não incorpore** `Resultados/preflight_A/`: o preflight Cloud foi executado antes de sincronizar o C1 na EC2 e está marcado como não incluível na análise.

Confira se os CSVs brutos de A estão realmente no checkout. O `.gitignore` contém padrões `Ambiente_A/` e `Ambiente_B/` que podem excluir essas pastas do repositório; verifique com `git check-ignore`. Se os CSVs A estiverem ausentes, faça a bateria B normalmente, mas não rode `comparar_ambientes.py` com dados inventados: deixe explícito que a comparação automatizada depende do proprietário incluir os CSVs A. Nunca force a inclusão de `.env` ou `.pem`.

### 3. Referência experimental de A

**Ambiente A:** Windows 11; Intel Pentium G4560, 2 núcleos físicos/4 threads; 16 GB RAM; SSD SATA; Python 3.12.10; OpenCV 4.10.0; NumPy 1.26.4.

**EC2 compartilhada:** `us-east-2`, Ubuntu 24.04.5 LTS, 2 vCPUs e 1,86 GiB reportados pela API; Python 3.12.3, OpenCV 4.10.0 e NumPy 1.26.4. A instância foi desligada após a bateria A para controlar custos. Ao iniciá-la, o IPv4 público pode mudar.

**Configuração de cenários atualmente implementada em `pipeline.py`:**

| Cenário | Resolução processada | JPEG Cloud | Área mínima | Detector |
|---|---:|---:|---:|---|
| C1 | 640×360 | 70 | 225 px | diferença entre quadros |
| C2 | 1280×720 | 85 | 900 px | MOG2 |
| C3 | 1920×1080 | 92 | 2025 px | MOG2, filtros adicionais |

C1 foi revisado de 640×480 para 640×360 para preservar a proporção 16:9 da fonte. A área mínima passou de 300 para 225 px para manter a proporção de área. Os demais parâmetros estão no `pipeline.py`; use esse arquivo como autoridade. O hash SHA-256 de `pipeline.py` neste prompt é `09B3A42131159EA97EBF8454D90DB7E6218494AFC21FC4F299A229CE177FBB5A`.

O hash atual de `main.py` é `026A600B298F8F626365A117E0BC50F5681D5A742864A096772C47A398916E5B`. Ele inclui a opção `--retomar` e renovação da conexão HTTP entre execuções para reduzir resets. A bateria A teve dois resets e foi retomada; parte dos casos A usou conexões HTTP persistentes entre vários casos e os casos finais usaram conexões renovadas. Essa diferença afeta no máximo o custo de abertura da conexão nos primeiros quadros, mas deve ser registrada como uma pequena diferença operacional ao interpretar latência Cloud A/B. Não remova a renovação de conexão do código B.

**Resultados de referência A** (médias/medianas de FPS por 15 execuções em cada cenário):

| Cenário | Edge FPS média (mediana) | Cloud FPS média (mediana) | Edge `proc_ms` mediana | EC2 `proc_ms` mediana | Cloud E2E mediana |
|---|---:|---:|---:|---:|---:|
| C1 | 68,40 (65,36) | 5,80 (5,73) | 2,23 ms | 2,36 ms | 139,5 ms |
| C2 | 28,34 (28,83) | 4,25 (4,23) | 19,83 ms | 27,07 ms | 179,6 ms |
| C3 | 8,76 (8,77) | 2,30 (2,40) | 107,30 ms | 175,00 ms | 360,1 ms |

Na bateria A, a Cloud teve FPS maior em **0 de 45** comparações pareadas e não houve crossover nos três pacotes testados. Esses números são referência, não metas nem critérios de aprovação. B pode ter valores diferentes por CPU, sistema operacional e rota de rede.

### 4. Verifique os três vídeos sem modificá-los

Os arquivos precisam ser exatamente estes, com os hashes abaixo. Use `Get-FileHash` no PowerShell. **Não transcodifique, não corte, não altere FPS, não acrescente quadros congelados e não regrave.** A bateria A usou os arquivos originais como estão.

| Arquivo | SHA-256 esperado | Propriedades lidas em A | Movimento anotado pela equipe |
|---|---|---|---|
| `videos/V01_objeto_lateral.mp4` | `883909F4E80AE3B36BA3A090FFAAFB2D5519EED2799E7442F37CB76CD31182A` | 1920×1080; 928 quadros; 29,942771 FPS; 30,992 s | 8–25 s (17 s) |
| `videos/V02_tronco_lateral.mp4` | `B4405A97A2499A5CFB0B706B6B6C61B5A87E3501E80FC36F82D84BFB95E28F8B` | 1920×1080; 951 quadros; 29,942780 FPS; 31,761 s | 6–30 s (24 s) |
| `videos/V03_braco_horizontal.mp4` | `91AAC36AF5C2E58860DEDABD09CBB5752A950BEA8A54C6989652FF76F950D680` | 1920×1080; 688 quadros; 29,942769 FPS; 22,977 s | 3–20 s (17 s) |

As gravações não cumprem integralmente o roteiro temporal original, especialmente V2 (movimento acima de 20 s e menos de 2 s de repouso final). A coleta A manteve esses arquivos sem edição. Para comparabilidade, B deve fazer o mesmo e declarar a mesma limitação; não corrija só os arquivos de B.

No PowerShell:

```powershell
Get-FileHash .\videos\V01_objeto_lateral.mp4 -Algorithm SHA256
Get-FileHash .\videos\V02_tronco_lateral.mp4 -Algorithm SHA256
Get-FileHash .\videos\V03_braco_horizontal.mp4 -Algorithm SHA256
```

Se um hash não corresponder, procure a cópia original no repositório/histórico e restaure-a sem transcodificar. Se não for possível obter a mesma cópia, **não execute a bateria comparativa** com esse arquivo; preserve o que existe e relate a divergência.

### 5. Prepare o PC B e registre as condições

1. Registre modelo de CPU, núcleos/threads, RAM, tipo de armazenamento, sistema operacional, Python/OpenCV/NumPy e conexão (Ethernet/Wi-Fi). `ambiente_edge.json` registra parte disso; complete em `ambiente_rede_B.md` com data/hora, ISP se conhecido, upload/download medidos antes/depois e ping para o IPv4 EC2.
2. Use Python **3.12.10** se estiver disponível. Instale o ambiente local a partir dos requisitos do projeto; use a variante GUI `opencv-python` no cliente.

```powershell
py -3.12 --version
if (-not (Test-Path .\.venv)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import cv2,numpy,psutil,requests; print('Python/OpenCV/NumPy:',cv2.__version__,numpy.__version__)"
```

Se `.venv` já existir, confira as versões antes de reinstalar. Não atualize dependências para versões mais novas. Se Python 3.12.10 não estiver disponível, registre a versão patch real e não a esconda.

3. Faça a coleta no PC B diretamente, com o computador ligado à tomada, sem `--mostrar`, sem demo web e sem outros processamentos pesados. Mantenha a mesma rede durante a bateria; registre qualquer interrupção.
4. Não confunda a demonstração com o artigo: a webcam Full HD pertence ao Módulo 2 e não é usada nesta coleta.

### 6. Prepare a EC2 com custo controlado

1. No Console AWS, selecione `us-east-2` e **inicie a instância existente** do projeto. Não crie outra e não escolha “Modify instance type”.
2. Registre tipo exato, modo de créditos T3, IPv4 público, estado, horário de início e região. Mantenha o mesmo recurso EC2 existente usado em A. Se qualquer tela sugerir aumento/troca de classe ou configuração faturável adicional, não confirme.
3. No Security Group, autorize TCP 8000 somente para o IPv4 público atual do PC B (`/32`). Se precisar de SSH, autorize TCP 22 somente para esse mesmo IP. Nunca use `0.0.0.0/0`.
4. Atualize `CLOUD_URL` em `.env` para `http://IP_PUBLICO_ATUAL:8000`. `.env` não deve ser commitado. Carregue as variáveis no PowerShell sem exibir o token:

```powershell
$envLines = Get-Content .env
foreach ($line in $envLines) {
  if ($line.StartsWith('API_TOKEN=')) { $env:API_TOKEN = $line.Substring(10) }
  if ($line.StartsWith('CLOUD_URL=')) { $env:CLOUD_URL = $line.Substring(10) }
}
```

Se `.env` ou o token não estiverem disponíveis no PC B, procure uma cópia segura local. Se necessário e houver chave PEM autorizada, copie o `.env` remoto com `scp` diretamente para `.env`; não use `cat`, não imprima o token e não inclua a PEM no repositório. A PEM está excluída pelo `.gitignore`. Se não houver token e chave, não fragilize a API: pare Cloud e informe o bloqueio.

5. Confira a API:

```powershell
Invoke-RestMethod -Uri "$($env:CLOUD_URL.TrimEnd('/'))/ambiente" -Headers @{ 'X-Token' = $env:API_TOKEN } -TimeoutSec 15
```

Se houver chave PEM disponível, confira também que a EC2 tem o mesmo `pipeline.py` do repositório. No PC B:

```powershell
Get-FileHash .\pipeline.py -Algorithm SHA256
```

No servidor, confira com `sha256sum /home/ubuntu/projeto/pipeline.py`. O valor deve corresponder ao hash acima. Se diferir e houver SSH autorizado, copie o `pipeline.py` do repositório para `/home/ubuntu/projeto/pipeline.py` e reinicie `redes-multimidia.service`; confira `systemctl is-active redes-multimidia.service` depois. Não altere os parâmetros para contornar divergência.

### 7. Execute a bateria B completa

Faça primeiro toda a bateria Edge; em seguida faça toda a bateria Cloud. As execuções são sequenciais. A pasta de saída deve ser nova ou conter apenas a tentativa B que está sendo retomada. Não use `Resultados/Ambiente_A`.

```powershell
$videos = @(
  '.\videos\V01_objeto_lateral.mp4',
  '.\videos\V02_tronco_lateral.mp4',
  '.\videos\V03_braco_horizontal.mp4'
)

.\.venv\Scripts\python.exe -u main.py --modo edge --cenarios 1 2 3 --repeticoes 5 --videos $videos --saida Resultados\Ambiente_B
```

Depois que Edge concluir sem erros, carregue/reconfira `.env` e rode Cloud:

```powershell
.\.venv\Scripts\python.exe -u main.py --modo cloud --url $env:CLOUD_URL --token $env:API_TOKEN --cenarios 1 2 3 --repeticoes 5 --videos $videos --saida Resultados\Ambiente_B
```

O total previsto é **45 execuções Edge + 45 Cloud**: 3 vídeos × 3 cenários × 5 repetições por estratégia. Não reduza quadros, cenários nem repetições para acelerar. A bateria Cloud pode levar várias horas porque cada quadro é enviado em uma requisição sequencial.

### 8. Recuperação de falhas sem duplicar dados

O coletor salva cada combinação vídeo/cenário/repetição concluída. Se ocorrer reset de conexão ou a execução for interrompida:

1. Não apague nem sobrescreva os CSVs.
2. Verifique estado da EC2, serviço, endereço público, Security Group, token e conexão do PC B.
3. Corrija apenas a causa identificada.
4. Retome o mesmo modo na mesma pasta usando o mesmo comando e acrescentando `--retomar`:

```powershell
.\.venv\Scripts\python.exe -u main.py --modo cloud --retomar --url $env:CLOUD_URL --token $env:API_TOKEN --cenarios 1 2 3 --repeticoes 5 --videos $videos --saida Resultados\Ambiente_B
```

O mesmo sinalizador pode ser usado para Edge se ele tiver sido interrompido. O coletor pula combinações completas e reexecuta a combinação incompleta com um detector novo. Não repita manualmente uma execução já registrada. Se o programa disser que os CSVs de quadros e execuções estão inconsistentes, preserve a pasta, não mescle linhas à mão e documente o problema antes de usar uma pasta limpa para uma nova bateria.

### 9. Valide, analise e compare

Ao terminar, confirme:

- `execucoes_edge.csv` tem 45 linhas e `execucoes_cloud.csv` tem 45;
- cada modo tem 15 execuções em cada cenário;
- cada combinação vídeo × cenário × repetição existe uma vez por estratégia;
- cada modo tem 38.505 registros de quadro, sem duplicações e sem casos parciais;
- os CSVs e `ambiente_edge.json`/`ambiente_cloud.json` estão em `Resultados/Ambiente_B`.

Gere análise específica de B:

```powershell
.\.venv\Scripts\python.exe analisar.py --entrada Resultados\Ambiente_B
```

Se os CSVs brutos A estiverem no repositório, compare agregados A/B:

```powershell
.\.venv\Scripts\python.exe comparar_ambientes.py --ambiente-a Resultados\Ambiente_A --ambiente-b Resultados\Ambiente_B --saida Resultados\Comparacao_A_B
```

Se `Resultados/Ambiente_A` não estiver presente (pode estar excluído pelo `.gitignore`), não invente dados nem tente reconstruí-los dos gráficos. Termine B, entregue a análise B e compare descritivamente com a tabela de referência deste prompt; registre que o comparador A/B exige os CSVs brutos A. O proprietário precisa incluir esses CSVs no repositório privado para permitir a comparação automatizada.

Crie `Resultados/Ambiente_B/RELATORIO_AMBIENTE_B.md` com hardware/rede reais, versões, região/tipo/modo de crédito EC2, hashes, integridade da bateria, médias/medianas/desvios/P95, latência Cloud ponta a ponta, `proc_ms`, concordância e comparação com A. Separe FPS de execução (inclui leitura/redimensionamento), processamento do algoritmo e latência Cloud ponta a ponta. `cpu_percent`/`ram_mb` medem o processo cliente B, não os recursos da EC2. Concordância Edge/Cloud não é acurácia sem verdade-terreno. Não afirme ponto de inflexão se a Cloud não vencer nos cenários observados; com três pacotes, não prometa um limiar contínuo.

### 10. Encerre a EC2 após a Cloud

Ao concluir e validar os arquivos, pare a instância existente no Console AWS (**Instance state → Stop instance**), não a encerre/termine. Confirme `Stopped`. O EBS continua podendo gerar cobrança; o estado parado evita cobrança de computação. Registre horário de parada e avise que o IPv4 público pode mudar ao iniciar novamente.

### 11. Relato final obrigatório

Ao terminar, entregue um resumo com:

1. confirmação 45/45 Edge e 45/45 Cloud, ou os casos que ficaram pendentes;
2. integridade/contagens dos CSVs e SHA-256 dos três vídeos;
3. resultados por cenário e se houve crossover;
4. diferenças de hardware/rede B em relação a A e limitações do vídeo V2;
5. falhas ocorridas e como foram retomadas;
6. estado final da EC2 e arquivos criados;
7. qualquer ponto que impeça chamar os dados de uma comparação metodologicamente completa.

Seja fiel aos dados. Um resultado em que Edge vence todos os cenários, ou não aparece crossover, é uma conclusão experimental legítima; não altere o protocolo para produzir outro resultado.
