# Edge vs. Cloud: metodologia atualizada e guia de execução

**Versão de referência:** 1.0  
**Base:** `Trabalho Edge vs Cloud - revisao da equipe.pdf`, versão 2, de 12/12/2026, e implementação atual do repositório.  
**Estado da infraestrutura:** bateria Edge × Cloud do Ambiente A concluída. A EC2 em `us-east-2` foi desligada após os testes para controlar custos; inicie-a antes da bateria B. Se não houver Elastic IP, confirme o novo IPv4 público após reiniciar e atualize `.env` e Security Group. O computador A é o Pentium G4560, 16 GB RAM e SSD SATA. O Ambiente B será a replicação posterior, quando o computador do colega estiver disponível. A webcam Full HD fica reservada para a demonstração interativa do Módulo 2.

Este documento atualiza o plano de execução sem substituir a pergunta e as métricas do protocolo original. A resolução do Cenário 1 foi revisada de 640×480 para 640×360 para preservar a proporção 16:9 dos vídeos 1920×1080; a área mínima foi ajustada proporcionalmente. Esta revisão deve ser descrita no artigo como decisão metodológica. As decisões para a demonstração web são uma extensão didática e seus dados não devem ser apresentados como resultados do artigo.

## 1. Pergunta e hipótese preservadas

O projeto investiga a partir de que carga de processamento e sob quais condições de rede executar a detecção de movimento na nuvem compensa em relação a executá-la em um computador comum. A comparação Edge × Cloud no Ambiente A pode começar sem esperar pelo computador B. Os resultados de A constituem o primeiro caso experimental; a replicação em B posteriormente permitirá avaliar se os achados se mantêm em outro computador e outra rede.

A hipótese original é que o Edge pode ser mais rápido sob carga leve por evitar o custo de rede quadro a quadro. À medida que o processamento fica mais pesado, essa diferença pode diminuir. A Cloud não precisa vencer: resultados que não confirmem a hipótese devem ser registrados e discutidos.

O PDF registra que a implementação-base havia sido testada com Edge e servidor Cloud na mesma máquina, sem EC2 real nem tráfego pela Internet. Esses resultados serviram para desenvolvimento e não são resultados válidos do experimento final. A rodada com a instância em `us-east-2` e os ambientes A/B deverá produzir a evidência experimental nova.

## 2. Módulos do projeto

### 2.1 Módulo de pesquisa — protocolo do artigo

Este módulo responde à pergunta experimental do PDF, com entradas fixas e condições repetíveis.

- `main.py` executa as estratégias `edge`, `cloud` e `ec2` e grava CSVs e metadados.
- `pipeline.py` contém os três cenários e o detector compartilhado.
- `servidor.py` fornece a API FastAPI implantada na EC2 para a estratégia Cloud.
- `analisar.py` calcula estatísticas e gráficos de um ambiente por vez.
- `comparar_ambientes.py` compara os resumos de A e B sem misturar os CSVs brutos.

No Edge, cada quadro é decodificado, redimensionado e processado no computador local. Na Cloud, o cliente redimensiona e codifica o quadro em JPEG, envia um `POST` à EC2, recebe a decisão e só então envia o quadro seguinte. O algoritmo de detecção vem do mesmo `pipeline.py` nos dois lados.

O `main.py --modo ec2` mede processamento executado na própria máquina onde o coletor roda, sem a ida e volta HTTP. Esse modo é útil para diagnóstico, mas não substitui uma das duas estratégias do protocolo original nem deve entrar na contagem principal de Edge × Cloud sem uma revisão explícita do método.

### 2.2 Módulo demonstrativo — seminário interativo

O módulo web deixa o público selecionar uma webcam ou um vídeo e observar o funcionamento em tempo real. Ele é separado da coleta científica:

- `frontend/` é a interface Next.js em JavaScript, com componentes agrupados por função.
- `demo_web/` é a API Python local que recebe os quadros do navegador e executa a sentinela Edge.
- A sentinela redimensiona para 320×240 e serve somente como gatilho local.
- Em repouso, nenhum quadro é enviado à EC2. Quando há um evento candidato, a API local envia pré-evento e quadros do evento.
- A EC2 executa o cenário selecionado e produz a decisão final. A nuvem, portanto, continua decidindo o evento que recebeu; a sentinela apenas reduz o tráfego enviado.
- A interface amostra até 10 quadros por segundo e espera a resposta antes de enviar o próximo.
- A demonstração aceita uma sessão ativa por máquina. Ela não deve rodar junto com a coleta Cloud.

O painel pode exibir bytes enviados e bytes evitados estimados. A estimativa de bytes evitados usa o tamanho médio dos JPEGs enviados; ela não equivale a economia medida de energia, CPU ou custo de rede. Nenhuma métrica da demonstração deve ser juntada aos CSVs do artigo.

Essa camada híbrida transforma em demonstração uma ideia que o PDF listava como trabalho futuro, sem substituir nem alterar a comparação Edge × Cloud do artigo.

## 3. Cenários experimentais do PDF

Os cenários mudam juntos resolução, processamento e qualidade JPEG. A comparação mede o efeito do pacote de configurações; não permite atribuir uma diferença a apenas um desses fatores.

| Parâmetro | Cenário 1 — leve | Cenário 2 — intermediário | Cenário 3 — pesado |
|---|---:|---:|---:|
| Resolução processada | 640×360* | 1280×720 | 1920×1080 |
| Pré-filtro | Nenhum | Nenhum | Bilateral (9, 75, 75) e CLAHE (clip 2.0, grade 8×8) |
| Suavização gaussiana | 21×21 | 21×21 | 21×21 |
| Detecção | Diferença entre quadros | MOG2 | MOG2 |
| Limiar da máscara | 25 | 200, para remover sombras | 200, para remover sombras |
| Morfologia | Dilatação 3×3, 2 iterações | Elipse 5×5; abertura, fechamento e dilatação, 1 iteração | Elipse 7×7; abertura, fechamento e dilatação, 2 iterações |
| Contornos | Externos e simplificados | Externos e simplificados | Todos os pontos, casco convexo e aproximação de 2 px |
| Área mínima | 225 px* | 900 px | 2025 px |
| Qualidade JPEG na Cloud | 70 | 85 | 92 |

Nos cenários MOG2, manter histórico 300, `varThreshold=16` e detecção de sombras ligada. O primeiro quadro de cada execução não produz detecção. O redimensionamento usa `INTER_AREA` e fica fora do cronômetro de processamento.

Os valores devem permanecer idênticos em Edge e Cloud. Se os parâmetros forem alterados, registrar a mudança como revisão metodológica e não combinar silenciosamente resultados de versões diferentes.

\* Revisão metodológica em relação ao PDF: o Cenário 1 usa 640×360 para manter 16:9 sem deformar a fonte. A área mínima 225 px mantém a proporção aproximada de área mínima usada nos demais cenários (cerca de 0,098% dos pixels). A fonte original do PDF permanece registrada; o artigo deve explicar esta correção de proporção.

## 4. Regras de coleta e análise

1. Iniciar pelo Ambiente A usando a mesma lista fixa de vídeos, código, parâmetros e cinco repetições. A ausência temporária de B não impede a comparação Edge × Cloud em A.
2. Em cada ambiente disponível, executar Edge e Cloud para os três cenários. São `2 estratégias × 3 cenários × 5 repetições = 30 execuções por vídeo e por ambiente`; para `N` vídeos, multiplicar por `N`. Quando B estiver disponível, repetir nele exatamente o mesmo protocolo e os mesmos arquivos.
3. A estratégia Cloud usa a mesma EC2. Executar A e B em horários separados; a API guarda estado do detector por sessão e não foi projetada para dois coletores simultâneos.
4. Cada repetição começa com um detector novo. Não reutilizar o estado de movimento/fundo de outra execução.
5. Salvar os dados em diretórios separados, por exemplo `Resultados/Ambiente_A` e `Resultados/Ambiente_B`. Não mesclar CSVs brutos de A e B.
6. Se uma execução falhar, preservar ou arquivar a saída incompleta e recomeçar a coleta daquela unidade em uma pasta limpa, para garantir cinco repetições válidas.
7. Não usar `--mostrar` durante a coleta oficial. Fechar aplicações pesadas, manter o computador na tomada e não trocar de rede durante uma rodada.
8. Guardar `ambiente_edge.json` e `ambiente_cloud.json` junto dos resultados. Registrar também manualmente computador (A/B), conexão cabeada/Wi-Fi, upload, ping até a EC2, data/horário, tipo da instância, região e modo de créditos T3.
9. A EC2 do projeto está fixada em `us-east-2` (Ohio), segundo a configuração informada para a conta. A latência inclui a rota Brasil–Ohio. Não misturar resultados obtidos em outra região, tipo de instância ou modo de crédito.

### Métricas

- `proc_ms`: tempo somente do algoritmo; no Edge é medido no computador cliente e, na Cloud, dentro da EC2.
- `rtt_or_e2e_ms`: no Edge, processamento local após o quadro estar redimensionado em memória; na Cloud, inclui codificação JPEG, rede, processamento no servidor e resposta.
- `payload_bytes`: tamanho dos bytes JPEG enviados, sem cabeçalhos HTTP; zero no Edge.
- FPS efetivo: quadros divididos pelo tempo total da execução, incluindo leitura e redimensionamento.
- `cpu_percent` e `ram_mb`: recursos do processo cliente, amostrados aproximadamente a cada 0,5 s. Na coleta Cloud, não são métricas da CPU/RAM da EC2.
- Concordância Edge × Cloud: proporção de quadros pareados que receberam a mesma decisão.
- Relatar média, mediana, desvio padrão e P95 por cenário e estratégia. Usar 30 FPS (33,33 ms/quadro) como referência de tempo real, sem tratar esse limite como garantia de qualidade da detecção.

As versões de Python, OpenCV e NumPy devem ser registradas. A metodologia atual fixa Python 3.12 e variantes OpenCV GUI no PC e headless na EC2, mantendo os números de versão do OpenCV e NumPy iguais. No Ambiente A, registrar Intel Pentium G4560 (2 núcleos físicos/4 threads), 16 GB RAM, SSD SATA, sistema operacional e rede usada.

## 5. Tutorial para produzir os vídeos de teste

### 5.1 Requisitos obrigatórios do escopo original

O protocolo-alvo do PDF (seção 7) pede:

- contêiner `.mp4` e vídeo codificado em H.264;
- resolução de origem 1920×1080, orientação horizontal;
- 30 quadros por segundo constantes (CFR, não variável);
- duração total entre 15 e 30 segundos (a soma dos trechos a seguir exige pelo menos 20 segundos);
- 5 segundos sem movimento no começo;
- de 10 a 20 segundos com movimento (25 s totais e 15 s de movimento são um alvo simples de produção);
- 5 segundos sem movimento ao final;
- câmera fixa, ambiente interno e iluminação constante;
- exatamente os mesmos arquivos usados nos ambientes A e B.

A combinação recomendada de 25 s resulta em 5 s parado + 15 s de movimento + 5 s parado. Outras combinações dentro das faixas do PDF são possíveis, desde que cada fase seja anotada. Não deixar outros `.mp4` dentro de `Vídeos/`: o coletor lê automaticamente todos os arquivos com essa extensão. O PDF cita `teste.mp4` vertical (478×850, cerca de 11 s) como arquivo a remover.

### 5.2 Como gravar com o Samsung A15

1. Limpar a lente traseira e colocar o celular na horizontal, apoiado em tripé ou suporte firme. Use a câmera traseira principal, lente 1×, sem zoom digital. Marque a posição do suporte e dos objetos para repetir o enquadramento.
2. No aplicativo Câmera, selecione vídeo **FHD/1080p a 30 FPS**. Não use 4K, 60 FPS, câmera lenta, modo retrato ou filtros. Use a mesma configuração em todos os clipes. Se a interface oferecer bloqueio AF/AE, bloqueie foco e exposição depois de enquadrar; não toque no telefone durante a gravação.
3. Grave em ambiente interno com luz constante. Evite janela com sol mudando, televisão, telas piscando, ventilador mexendo cortinas e sombras móveis. Mantenha a câmera, fundo e iluminação iguais nos clipes da mesma série.
4. Use um cronômetro à vista do participante (fora do enquadramento): comece a gravar; aguarde 5 s sem movimento; faça o movimento contínuo entre os segundos 5 e 20; pare e aguarde mais 5 s; então encerre. A gravação-alvo tem 25 s. Faça algumas tomadas e escolha a que cumprir melhor as fases, sem cortes internos.
5. Não mova a câmera. Não mude exposição, foco, iluminação ou posição dos objetos que não fazem parte do movimento estudado. Grave sem áudio se houver essa opção; o áudio não é analisado.
6. Copie os originais para uma pasta de arquivo fora de `Vídeos/`. Nomeie os arquivos finais de forma estável. Não deixe tomadas de teste ou outros `.mp4` em `Vídeos/`, pois o coletor processa todos os vídeos dessa pasta.
7. Antes da coleta, confira resolução, duração, FPS e codec. Se o A15 gravar taxa variável ou codec incompatível, normalize uma única vez com FFmpeg, inspecione o resultado e use esse mesmo arquivo final em todas as execuções.

### 5.3 Conteúdo recomendado dos vídeos

Comece com três clipes positivos de 25 s, no mesmo cômodo e enquadramento. Eles variam o estímulo de movimento sem alterar as condições técnicas:

- `V01_pessoa_lenta.mp4`: uma pessoa atravessa o campo da esquerda para a direita em ritmo normal, entre os segundos 5 e 20.
- `V02_objeto_mesa.mp4`: um objeto de cor contrastante é deslocado continuamente sobre uma mesa durante os 15 s centrais; a mão pode entrar no quadro, mas a câmera e a mesa ficam imóveis.
- `V03_pessoa_repetida.mp4`: a pessoa faz movimentos laterais repetidos ou atravessa o quadro e retorna, mantendo atividade durante todo o intervalo central.

Prefira movimento claramente visível, com contraste em relação ao fundo e sem cobrir toda a imagem. Evite movimentos tão rápidos que apareçam como borrões, objetos minúsculos, pessoas muito distantes ou fundos com movimento independente. Anote para cada clipe o estímulo, sua direção e os tempos aproximados. Se gravar pessoas identificáveis, obtenha autorização e não use cenas privadas.

Ao aprovar cada vídeo, registre também em uma planilha/manifesto o nome, o tipo de movimento, o instante real em que o movimento começa e termina (revisto no arquivo final), pausas/interrupções e SHA-256. Use esses intervalos como referência ao discutir detecções corretas e falsos positivos; os cinco reprocessamentos do mesmo clipe são repetições técnicas, não cinco cenas independentes.

Um clipe totalmente parado pode servir como controle negativo complementar, mas não substitui os três clipes com movimento e deve ser identificado como uma extensão. Não o misture à lista principal sem registrá-lo no protocolo.

### 5.4 Conversão opcional para H.264/CFR com FFmpeg

Se for necessário normalizar um arquivo gravado, confirme primeiro as fases de 5 s + 15 s + 5 s. O comando abaixo mantém os primeiros 25 s, reencoda para 1920×1080, 30 FPS constantes, H.264 e remove o áudio:

```powershell
ffmpeg -i entrada_original.mp4 `
  -t 25 `
  -vf "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2" `
  -c:v libx264 -pix_fmt yuv420p -r 30 -fps_mode cfr -an `
  -movflags +faststart Vídeos/V01_movimento.mp4
```

Faça uma inspeção visual do resultado após converter: a conversão não deve cortar o objeto em movimento nem modificar as três fases da cena. Evite reencodar a mesma fonte várias vezes, pois isso degrada a imagem.

### 5.5 Conferência dos arquivos

Com `ffprobe` instalado, conferir cada arquivo:

```powershell
ffprobe -v error -select_streams v:0 `
  -show_entries "stream=codec_name,width,height,r_frame_rate,avg_frame_rate:format=duration" `
  -of default=noprint_wrappers=1 Vídeos/V01_movimento.mp4
```

Esperado: `codec_name=h264`, `width=1920`, `height=1080`, taxas indicando 30 FPS e duração de aproximadamente 25 s. Conferir visualmente os 5 s iniciais parados, os 15 s de movimento e os 5 s finais parados. Anotar nome, duração, resolução, FPS, codec e SHA-256 de cada arquivo para garantir que todas as rodadas usem a mesma versão. No PowerShell, gerar o hash com:

```powershell
Get-FileHash Vídeos/V01_movimento.mp4 -Algorithm SHA256
```

Não iniciar os resultados oficiais até que todos os vídeos da lista final passem pela conferência.

### 5.6 Proporção e revisão do Cenário 1

A fonte de teste é 1920×1080 (16:9). O Cenário 1 foi revisado para 640×360 (16:9), evitando distorção geométrica ao redimensionar. A área mínima passou de 300 para 225 pixels, mantendo o mesmo percentual aproximado da imagem. O PDF original descreve 640×480/300 px; registrar no artigo que o protocolo implementado foi revisado antes da coleta. Não misturar resultados gerados por versões diferentes dos parâmetros.

### 5.7 Vídeos efetivamente usados no Ambiente A

A bateria A usou os arquivos recebidos em `videos/` sem recortar nem acrescentar quadros congelados. OpenCV reportou 1920×1080 e aproximadamente 29,943 FPS; nomes, hashes e intervalos de movimento informados pela equipe estão em `Resultados/Ambiente_A/manifesto_videos.csv`. Os horários de movimento são aproximações, não anotações quadro a quadro.

| Vídeo | Duração lida | Movimento anotado | Desvio relevante |
|---|---:|---:|---|
| V1 — objeto lateral | 30,992 s | 8–25 s (17 s) | 8 s parados antes do movimento |
| V2 — tronco lateral | 31,761 s | 6–30 s (24 s) | excede 30 s e 20 s de movimento; menos de 2 s restantes após o movimento |
| V3 — braço horizontal | 22,977 s | 3–20 s (17 s) | cerca de 3 s parados antes e depois |

Os arquivos foram comparados de forma pareada (o mesmo arquivo em Edge e Cloud), mas não cumprem integralmente o roteiro temporal do PDF, sobretudo V2. As medidas descrevem o desempenho nos três estímulos gravados; declarar essa limitação ao apresentar os resultados. A taxa reportada pelo OpenCV é a taxa média de leitura; CFR e codec devem ser confirmados com `ffprobe` quando disponível.

## 6. Demonstração web: regras e limites

- A demo usa câmera ao vivo ou um vídeo selecionado no navegador; não é uma etapa das 30 execuções científicas por vídeo/ambiente.
- A sentinela local apenas abre/estende uma janela candidata. A decisão final é da EC2, baseada nos quadros enviados.
- A janela inclui por padrão até 12 quadros de pré-evento e continua durante o evento/cooldown configurado. Esses quadros contam no payload real enviado.
- Em repouso, a demo mantém quadros recentes localmente e não envia imagens à nuvem.
- A tela mostra latência de rede percebida, processamento informado pela EC2 e contagens do fluxo híbrido. A estimativa de bytes evitados é aproximada.
- A demo deve parar antes da coleta científica. Não usar as métricas visuais como amostras do artigo.
- O token é configurado no backend Python, não no JavaScript do navegador. O endpoint atual usa HTTP; restringir a porta 8000 aos IPs autorizados, usar token temporário e não enviar vídeo sensível.

## 7. Situação atual e próximos passos

| Item | Situação |
|---|---|
| Conta AWS e orçamento | Criados, conforme informado pela equipe |
| EC2 em `us-east-2` | Ubuntu 24.04.5 LTS, Python 3.12.3, 2 vCPUs e 1,86 GiB RAM observados pela API; desligada após a bateria A |
| Servidor Cloud na EC2 | `pipeline.py` sincronizado com C1 640×360; API usada nas 45 execuções Cloud |
| Ambiente A — G4560, 16 GB RAM, SSD SATA | Windows 11; 2 núcleos/4 threads; Python 3.12.10, OpenCV 4.10.0, NumPy 1.26.4 |
| Vídeos usados em A | Três arquivos; hashes e características em `Resultados/Ambiente_A/manifesto_videos.csv`; desvios documentados na seção 5.7 |
| Coleta Edge × Cloud em A | Concluída: 45 execuções por estratégia, 15 por cenário, cinco repetições por vídeo/cenário |
| Análise A | Concluída em `Resultados/Ambiente_A/RELATORIO_AMBIENTE_A.md`; sem crossover Cloud/Edge nos três pacotes testados |
| Ambiente B — computador do colega | Pendente; repetir com os mesmos hashes e pipeline quando disponível |
| Webcam Full HD | Reservada para captura ao vivo no Módulo 2; não foi usada na coleta científica |
| Demo Next.js + API local | Código estruturado; falta validar o fluxo interativo completo com a EC2 e a webcam |

### Ordem de execução

1. Preservar os CSVs e o manifesto completos do Ambiente A; consultar o relatório antes de redigir conclusões.
2. Para B, copiar os três vídeos e conferir os SHA-256 em `manifesto_videos.csv`; usar o mesmo pipeline e versões.
3. Atualizar o Security Group com o IP atual de B na TCP 8000 e iniciar a EC2; conferir o endereço público, que pode mudar se não houver Elastic IP.
4. Executar Edge e Cloud em B, em horários separados, com cinco repetições em `Resultados/Ambiente_B`. `main.py --retomar` permite continuar sem duplicar casos se a conexão cair.
5. Validar a demonstração web fora do horário de coleta científica.
6. Parar a instância AWS quando a bateria terminar; o volume EBS continua sendo cobrado quando a EC2 está parada.

## 8. Questões para fechar com a equipe

Antes de chamar os dados de finais, confirmar o limiar 25 nos novos vídeos, conferir o acesso TCP 8000, fixar a lista e os hashes, e registrar os detalhes de software, hardware, rede e EC2. Também registrar data da apresentação e responsáveis pelas partes escrita e oral.

O PDF também prevê artigo no formato SBC de 5–8 páginas, entrega 48 horas antes da apresentação, exposição de até 20 minutos e arguição de até 10 minutos. A implementação compõe 5 dos 10 pontos da avaliação; todos os integrantes devem conhecer o método e conseguir explicar as decisões. Confirmar o calendário atualizado com a disciplina antes de planejar as entregas.

