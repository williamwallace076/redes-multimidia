# Base para artigo SBC: Edge, Cloud e uma alternativa híbrida para vídeo em IoT

> **Finalidade:** servir de roteiro e base factual para redigir um artigo de 5–8 páginas no template SBC/Overleaf. Não é um artigo pronto nem substitui a revisão da equipe, a conferência dos CSVs ou a validação das referências no template escolhido.
>
> **Regra editorial:** os resultados experimentais do artigo são somente os da bateria Edge–Cloud documentada. A arquitetura híbrida será discutida teoricamente, com apoio bibliográfico, e não como resultado dos testes locais da demonstração. Não incluir telemetria, capturas de tela ou números de execuções híbridas locais: esses valores são exploratórios, variáveis e não fazem parte do conjunto experimental do artigo.

## 1. Fonte dos requisitos e escopo

O protocolo inicial foi definido em [`Trabalho Edge vs Cloud - revisao da equipe.pdf`](./Trabalho%20Edge%20vs%20Cloud%20-%20revisao%20da%20equipe.pdf), versão 2, de 12/12/2026, do Seminário de Redes Multimídia (EN05228), UFPA. O documento propõe comparar a detecção de movimento em Edge e Cloud, usando o mesmo algoritmo, três perfis de processamento, vídeos fixos e duas máquinas/redes.

Desde então, a implementação e a metodologia foram revisadas. Antes de escrever o artigo, conferir:

- [`DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md`](./DOCUMENTO_ATUALIZADO_EDGE_CLOUD.md): distinção entre o módulo experimental e a demonstração híbrida, parâmetros atuais, protocolo e limitações.
- [`Resultados/Ambiente_A/RELATORIO_AMBIENTE_A.md`](./Resultados/Ambiente_A/RELATORIO_AMBIENTE_A.md): resultados e limitações da bateria A.
- [`Resultados/Ambiente_A/manifesto_videos.csv`](./Resultados/Ambiente_A/manifesto_videos.csv): características dos vídeos usados.
- `Resultados/Ambiente_A/quadros_*.csv`, `execucoes_*.csv`, `estatisticas_*.csv` e `concordancia_edge_cloud.csv`: dados brutos e resumos.

O texto final deve descrever a versão realmente executada, e não repetir automaticamente todos os parâmetros originais do PDF. Em particular, o cenário 1 foi alterado de 640×480/área mínima 300 para 640×360/área mínima 225, para preservar a proporção 16:9 e manter aproximadamente a proporção de área mínima. Essa mudança deve ser registrada como decisão metodológica.

## 2. Título provisório

**Detecção de movimento em vídeo entre Edge e Cloud: uma avaliação exploratória de desempenho e uma discussão teórica de arquitetura híbrida em IoT multimídia**

O título deve ser ajustado ao espaço disponível e à eventual conclusão da bateria B. A abordagem híbrida é uma discussão teórica motivada pela literatura, não uma avaliação experimental da demonstração local.

## 3. Pergunta de pesquisa

### Pergunta ampla do protocolo original

> A partir de que carga de processamento e sob quais condições de rede processar na nuvem passa a compensar em relação a um computador comum, na detecção de movimento em vídeo? A conclusão se mantém em outro computador e outra rede?

### Pergunta que os dados atuais conseguem responder

> Nos três perfis de processamento implementados, como Edge local e Cloud na EC2 diferem em tempo de processamento, tempo de resposta por quadro, vazão e payload JPEG enviado, para os vídeos e ambientes efetivamente avaliados?

### Subpergunta de replicação

> A tendência observada no Ambiente A também aparece no Ambiente B?

**Limite importante:** os dados atuais não identificam um limiar universal de carga a partir do qual a Cloud “passa a compensar”. Os cenários são perfis compostos, a rede não foi variada de forma controlada e a bateria B está incompleta. Portanto, o artigo deve apresentar uma avaliação exploratória condicionada aos equipamentos, vídeos, instância e rotas utilizados.

## 4. Objetivos e contribuição

### Objetivo geral

Comparar, em condições experimentais documentadas, duas formas de executar detecção de movimento em vídeo: processamento local no Edge e envio sequencial de quadros para processamento na Cloud.

### Objetivos específicos

1. Medir o tempo do algoritmo em cada local de execução.
2. Medir o tempo de resposta por quadro do fluxo Cloud, incluindo codificação JPEG, comunicação com a EC2 e retorno da decisão.
3. Registrar o payload JPEG enviado na estratégia Cloud e o FPS efetivo de cada execução.
4. Verificar a concordância entre as decisões dos dois detectores.
5. Discutir, com base na literatura, como uma arquitetura híbrida poderia combinar triagem local e processamento remoto, sem apresentar testes da demonstração local como evidência.

### Contribuições defensáveis

- Uma comparação pareada e reproduzível de Edge e Cloud para três perfis de processamento, nos limites dos vídeos e ambientes documentados.
- Uma caracterização empírica de uma configuração na qual a comunicação sequencial com a EC2 não trouxe vantagem de desempenho sobre o processamento local.
- Uma discussão teórica, fundamentada em literatura, sobre uma possível arquitetura híbrida Edge–Cloud e as condições e limitações que determinariam sua utilidade.

Não apresentar como contribuição resultados de desempenho, economia, acurácia, operação offline, anonimização ou superioridade da arquitetura híbrida: a abordagem híbrida não integra a bateria experimental deste artigo.

## 5. Fundamentação teórica e bibliografia inicial

As cinco referências abaixo cobrem Edge, Cloud, arquiteturas intermediárias Edge/Fog, IoT multimídia e o algoritmo de fundo adaptativo utilizado nos cenários MOG2. São referências acadêmicas com DOI e publicação em periódicos ou conferência reconhecidos. Acesso ao texto integral pode depender da assinatura institucional; o DOI identifica a publicação, não garante que o PDF seja aberto.

### 5.1 Edge computing

Shi et al. discutem a motivação e os desafios do processamento próximo à fonte dos dados, incluindo latência, largura de banda e distribuição de recursos. É base para contextualizar por que o Edge pode ser útil, não evidência de que o Edge sempre vence.

**Referência:** Shi, W. et al. “Edge Computing: Vision and Challenges”. *IEEE Internet of Things Journal*, 3(5), 637–646, 2016. [DOI: 10.1109/JIOT.2016.2579198](https://doi.org/10.1109/JIOT.2016.2579198).

### 5.2 Cloud computing

Armbrust et al. apresentam a visão e os benefícios potenciais da computação em nuvem, além de desafios como disponibilidade e transferência de dados. Usar essa fonte para explicar elasticidade e centralização como possibilidades arquiteturais, sem afirmar que elas foram demonstradas pelo protótipo.

**Referência:** Armbrust, M. et al. “A View of Cloud Computing”. *Communications of the ACM*, 53(4), 50–58, 2010. [DOI: 10.1145/1721654.1721672](https://doi.org/10.1145/1721654.1721672).

### 5.3 Arquiteturas híbridas Edge/Fog/Cloud

Yousefpour et al. fazem uma revisão abrangente dos paradigmas Fog e Edge e de suas relações com a Cloud. Serve para discutir, em termos conceituais, a distribuição de funções entre dispositivos próximos à fonte e a nuvem. A referência fundamenta a discussão arquitetural, não comprova o desempenho da implementação deste projeto.

**Referência:** Yousefpour, A. et al. “All One Needs to Know about Fog Computing and Related Edge Computing Paradigms: A Complete Survey”. *Journal of Systems Architecture*, 98, 289–330, 2019. [DOI: 10.1016/j.sysarc.2019.02.009](https://doi.org/10.1016/j.sysarc.2019.02.009).

### 5.4 Detecção de movimento / subtração de fundo

Zivkovic propõe uma melhoria do modelo adaptativo de mistura de Gaussianas para subtração de fundo. É pertinente aos cenários que usam MOG2. O cenário 1 usa diferença entre quadros, que deve ser descrita separadamente; não atribuir todos os cenários ao MOG2.

**Referência:** Zivkovic, Z. “Improved Adaptive Gaussian Mixture Model for Background Subtraction”. In: *Proceedings of the 17th International Conference on Pattern Recognition (ICPR)*, v. 2, p. 28–31, 2004. [DOI: 10.1109/ICPR.2004.1333992](https://doi.org/10.1109/ICPR.2004.1333992).

### 5.5 IoT multimídia e comunicação

Nauman et al. revisam a Internet of Multimedia Things, incluindo fontes multimídia, arquitetura e desafios de comunicação. Usar para contextualizar o fluxo câmera–gateway Edge–serviço Cloud. Não tratar a referência como validação do desempenho específico deste sistema.

**Referência:** Nauman, A. et al. “Multimedia Internet of Things: A Comprehensive Survey”. *IEEE Access*, 8, 8202–8250, 2020. [DOI: 10.1109/ACCESS.2020.2964280](https://doi.org/10.1109/ACCESS.2020.2964280).

### BibTeX inicial

Conferir a formatação exigida pelo template SBC do evento no Overleaf. As entradas abaixo são um ponto de partida para `referencias.bib`.

```bibtex
@article{shi2016edge,
  author  = {Shi, Weisong and Cao, Jie and Zhang, Quan and Li, Youhuizi and Xu, Lanyu},
  title   = {Edge Computing: Vision and Challenges},
  journal = {IEEE Internet of Things Journal},
  volume  = {3},
  number  = {5},
  pages   = {637--646},
  year    = {2016},
  doi     = {10.1109/JIOT.2016.2579198}
}

@article{armbrust2010view,
  author  = {Armbrust, Michael and Fox, Armando and Griffith, Rean and Joseph, Anthony D. and Katz, Randy and Konwinski, Andy and Lee, Gunho and Patterson, David and Rabkin, Ariel and Stoica, Ion and Zaharia, Matei},
  title   = {A View of Cloud Computing},
  journal = {Communications of the ACM},
  volume  = {53},
  number  = {4},
  pages   = {50--58},
  year    = {2010},
  doi     = {10.1145/1721654.1721672}
}

@article{yousefpour2019fog,
  author  = {Yousefpour, Ashkan and Fung, Caleb and Nguyen, Tam and Kadiyala, Krishna and Jalali, Fatemeh and Niakanlahiji, Amirreza and Kong, Jian and Jue, Jason P.},
  title   = {All One Needs to Know about Fog Computing and Related Edge Computing Paradigms: A Complete Survey},
  journal = {Journal of Systems Architecture},
  volume  = {98},
  pages   = {289--330},
  year    = {2019},
  doi     = {10.1016/j.sysarc.2019.02.009}
}

@inproceedings{zivkovic2004adaptive,
  author    = {Zivkovic, Z.},
  title     = {Improved Adaptive Gaussian Mixture Model for Background Subtraction},
  booktitle = {Proceedings of the 17th International Conference on Pattern Recognition},
  volume    = {2},
  pages     = {28--31},
  year      = {2004},
  doi       = {10.1109/ICPR.2004.1333992}
}

@article{nauman2020multimedia,
  author  = {Nauman, Ali and Qadri, Yazdan Ahmad and Amjad, Muhammad and Zikria, Yousaf Bin and Afzal, Muhammad Khalil and Kim, Sung Won},
  title   = {Multimedia Internet of Things: A Comprehensive Survey},
  journal = {IEEE Access},
  volume  = {8},
  pages   = {8202--8250},
  year    = {2020},
  doi     = {10.1109/ACCESS.2020.2964280}
}
```

## 6. Arquitetura e decisões de projeto

### 6.1 Módulo experimental: Edge versus Cloud

- **Edge:** o PC lê e redimensiona cada quadro e executa `pipeline.py` localmente.
- **Cloud:** o PC lê e redimensiona o quadro, codifica-o como JPEG, envia uma requisição HTTP à EC2, que executa o mesmo `pipeline.py`, e recebe a decisão.
- **Envio sequencial:** o cliente espera a resposta antes de enviar o quadro seguinte. Isso aproxima o teste do tempo de resposta observado por quadro, mas limita o FPS da Cloud pela latência do ciclo de requisição.
- **Algoritmo compartilhado:** reduz diferenças de implementação entre os locais, embora a Cloud receba imagem comprimida e utilize equipamento distinto.
- **Vídeos gravados:** os mesmos arquivos são usados entre estratégias, permitindo repetir as condições e parear as execuções.

### 6.2 Três perfis de processamento implementados

Os cenários são pacotes de configurações para representar cargas distintas, e não uma intervenção que isola o efeito de um único parâmetro.

| Perfil | Configuração efetivamente executada | Interpretação |
|---|---|---|
| 1 — leve | 640×360; diferença entre quadros; limiar 25; dilatação; área mínima 225; JPEG Cloud qualidade 70. | Menor resolução e processamento relativamente simples. A resolução e a área mínima diferem do PDF original, conforme revisão metodológica. |
| 2 — intermediário | 1280×720; MOG2; filtros morfológicos; área mínima 900; JPEG Cloud qualidade 85. | Maior resolução e modelo adaptativo de fundo. |
| 3 — pesado | 1920×1080; filtro bilateral, CLAHE e MOG2; extração mais detalhada de contornos; área mínima 2025; JPEG Cloud qualidade 92. | Maior carga computacional e maior imagem transmitida. |

Nos cenários MOG2, o código usa histórico de 300 quadros, `varThreshold=16` e detecção de sombras habilitada. O primeiro quadro não gera detecção. Conferir os parâmetros diretamente em [`pipeline.py`](./pipeline.py) antes de congelar a tabela do artigo.

**Decisão e ressalva:** manter vários parâmetros agrupados facilita construir perfis de carga progressiva e responder à pergunta exploratória do projeto. Em contrapartida, como resolução, filtros, morfologia, método e qualidade JPEG variam juntos, não é possível concluir que uma diferença foi causada isoladamente por “mais resolução”, “MOG2” ou “JPEG”.

### 6.3 Alternativa híbrida: fundamentação teórica

Uma arquitetura híbrida pode distribuir tarefas entre um nó Edge próximo à fonte de vídeo e serviços Cloud. A literatura sobre Edge/Fog discute essa distribuição como uma forma de aproximar parte do processamento dos dispositivos e reduzir dependência de enviar continuamente dados brutos a um serviço remoto [shi2016edge; yousefpour2019fog]. A computação Cloud, por sua vez, oferece recursos centralizados e potencialmente elásticos, mas o acesso a eles depende da comunicação entre o dispositivo e o serviço [armbrust2010view]. Em IoT multimídia, o volume dos dados de mídia e as condições de comunicação são aspectos relevantes da arquitetura [nauman2020multimedia].

Como **modelo conceitual**, uma câmera pode fornecer quadros a um gateway Edge; o gateway pode executar uma triagem de baixo custo e encaminhar à Cloud somente os dados associados a eventos candidatos; a Cloud poderia executar análises adicionais se essas funções fossem implementadas. Esse modelo permite discutir uma divisão de responsabilidades sem afirmar que o projeto mediu ganhos da arquitetura.

O benefício de tráfego é **condicional**, não garantido: ele depende da frequência e duração dos eventos, do tamanho dos dados enviados e da capacidade da triagem local de selecionar eventos relevantes. Se quase todos os quadros forem considerados relevantes, o encaminhamento seletivo pode se aproximar do envio contínuo. A triagem também introduz um risco conceitual: um evento descartado localmente não poderá ser recuperado pela Cloud. Disponibilidade offline, armazenamento local, anonimização e classificação avançada exigiriam mecanismos próprios e não devem ser presumidos.

**Escopo neste artigo:** a integração híbrida local é uma demonstração sujeita a estados variáveis durante a apresentação. Não será fonte de resultados, observações de desempenho ou validação empírica. Não incluir métricas, capturas de tela ou valores de testes locais híbridos. As afirmações sobre a abordagem híbrida nesta seção e na discussão devem permanecer teóricas e apoiadas pelas referências bibliográficas.

## 7. Metodologia

### 7.1 Desenho experimental

- Estratégias: Edge local e Cloud na EC2.
- Perfis: cenários 1, 2 e 3 descritos acima.
- Vídeos: três arquivos MP4 H.264, usados sem cortes na bateria reportada.
- Repetições planejadas: cinco por vídeo, cenário e estratégia.
- Unidade experimental e pareamento: uma execução de um vídeo/cenário/repetição; parear Edge e Cloud pela mesma combinação.
- Detector: estado reinicializado por execução.
- Ordem, horário, configuração de rede e software: registrar conforme os metadados disponíveis e a ficha do ambiente.
- A e B: comparar Edge versus Cloud dentro de cada ambiente; comparar ambientes depois, sem misturar os CSVs brutos.

### 7.2 Ambientes

**Ambiente A:** Windows 11; Intel Pentium G4560, 2 núcleos físicos/4 threads; 16 GB RAM; Python 3.12.10; OpenCV 4.10.0; NumPy 1.26.4.

**EC2 usada pelos testes:** região `us-east-2` (Ohio); 2 vCPUs e 1,86 GiB de RAM reportados pela API; Python 3.12.3; OpenCV 4.10.0; NumPy 1.26.4.

O processo coletor mede CPU e RAM **no PC cliente**. Esses dados não são medições de CPU/RAM da EC2. A bateria foi realizada em um computador e uma rota de rede no Ambiente A; o Ambiente B está incompleto conforme o estado informado pela equipe.

### 7.3 Métricas e interpretação

| Métrica | O que mede | O que não mede |
|---|---|---|
| `proc_ms` | Duração do algoritmo no Edge ou dentro do servidor Cloud. | Não inclui, por si só, toda a captura, preparação e comunicação. |
| `rtt_or_e2e_ms` | No modo Cloud, tempo por quadro desde o quadro redimensionado em memória, incluindo JPEG, requisição, processamento remoto e resposta. No Edge, duração do processamento local a partir desse ponto. | Não é latência desde o início físico do evento até um alerta final. |
| `payload_bytes` | Bytes do JPEG enviados como corpo da requisição; zero no Edge. | Não inclui cabeçalhos, encapsulamento de rede, retransmissões ou todo o tráfego do sistema. |
| FPS efetivo | Quadros divididos pelo tempo total da execução, incluindo leitura e redimensionamento. | Não é necessariamente o FPS de uma câmera IoT em operação contínua. |
| Concordância | Percentual de quadros em que as decisões Edge e Cloud coincidem. | Não é acurácia, precisão, recall ou F1; não há verdade-terreno quadro a quadro. |
| CPU/RAM | Recursos do processo cliente, amostrados durante a execução. | Não caracteriza consumo da EC2. |

Foram calculadas estatísticas descritivas por cenário e estratégia: média, mediana, desvio padrão e P95. O alvo de 30 FPS (33,33 ms/quadro) é uma referência, não uma garantia de qualidade da detecção.

**Recomendação para análise estatística:** usar execuções pareadas como unidade de análise. Quadros consecutivos de um mesmo vídeo e execução não devem ser tratados como milhares de amostras independentes. Com apenas 15 execuções por cenário/estratégia em A (três vídeos × cinco repetições), apresentar os dados por execução, diferenças pareadas e incerteza; não alegar significância sem teste apropriado e pressupostos declarados.

### 7.4 Conformidade dos vídeos

O protocolo original previa vídeos de 15–30 s, com 5 s sem movimento no começo e no fim e 10–20 s de movimento. Na bateria A, os vídeos tiveram aproximadamente 30,992 s, 31,761 s e 22,977 s. O V2 teve 24 s de movimento e menos de 2 s de repouso final; os demais também não coincidem integralmente com o roteiro temporal.

As comparações pareadas continuam descrevendo a execução sobre os mesmos arquivos, mas a aderência incompleta ao protocolo reduz o alcance das conclusões. Declarar isso como limitação, não alterar retrospectivamente o critério para dizer que todos os vídeos cumpriram o protocolo.

## 8. Resultados alcançados

### 8.1 Integridade da bateria A

- 45 execuções Edge e 45 Cloud: 3 vídeos × 3 cenários × 5 repetições × 2 estratégias.
- 38.505 registros de quadro por estratégia.
- 15 execuções por combinação estratégia/cenário.
- O relatório de validação não encontrou combinações ausentes ou duplicadas na bateria final.

### 8.2 Resumo numérico da bateria A

| Cenário | Edge FPS médio (mediana) | Cloud FPS médio (mediana) | Edge `proc_ms` mediana | EC2 `proc_ms` mediana | Cloud tempo por quadro mediano | Concordância |
|---|---:|---:|---:|---:|---:|---:|
| 1 — leve | 68,40 (65,36) | 5,80 (5,73) | 2,23 ms | 2,36 ms | 139,5 ms | 99,9% |
| 2 — intermediário | 28,34 (28,83) | 4,25 (4,23) | 19,83 ms | 27,07 ms | 179,6 ms | 99,5% |
| 3 — pesado | 8,76 (8,77) | 2,30 (2,40) | 107,30 ms | 175,00 ms | 360,1 ms | 99,8% |

Em 0 de 45 comparações pareadas por vídeo/cenário/repetição, a Cloud apresentou FPS superior ao Edge. A mediana do processamento na EC2 também não foi menor que a mediana Edge nos três cenários. Esses resultados caracterizam a configuração avaliada; não demonstram uma lei geral sobre Edge e Cloud.

O cenário 1 Edge ultrapassou a referência de 30 FPS em média; os cenários 2 e 3 não. A Cloud ficou abaixo de 30 FPS nos três perfis. Como o cliente envia cada quadro e aguarda a resposta antes do próximo, a latência do ciclo HTTP limita a vazão. A EC2 também não processou o algoritmo mais rapidamente nas configurações observadas, especialmente nos cenários 2 e 3.

### 8.3 Abordagem híbrida

Não são reportados resultados experimentais da integração híbrida local. Os testes interativos da demonstração são exploratórios, podem variar entre execuções e não pertencem ao conjunto de dados da bateria. A abordagem híbrida aparece somente como discussão teórica nas seções 6.3 e 9.4.

### 8.4 Ambiente B: resultado parcial

Conforme informado pela equipe, o Ambiente B concluiu **2 das 5 repetições planejadas**. Antes de incluir números, conferir nos arquivos brutos quais combinações vídeo × cenário × estratégia foram concluídas e se há pareamento Edge/Cloud completo.

Tratamento recomendado:

- manter os dados e reportá-los separadamente como **exploratórios/parciais**;
- indicar o número de repetições de cada célula e as razões conhecidas para a incompletude;
- não mesclar B com A nem usar duas repetições como confirmação estatística;
- se possível, completar a bateria com os mesmos arquivos, código, parâmetros e instância;
- se a bateria não puder ser completada, não escrever que a tendência “se repetiu em B”; dizer que os dados parciais são insuficientes para confirmar a replicação.

Falhas de execução também devem ser documentadas. Caso tenham ocorrido por limitações do equipamento, conexão ou instância, isso pode informar a viabilidade operacional, mas não substitui as métricas ausentes.

## 9. Argumentação e discussão

### 9.1 Por que o Edge venceu nesta bateria?

O fluxo Edge evita codificar e transmitir cada quadro, além de não esperar uma resposta HTTP por quadro. Na estratégia Cloud, cada quadro passa por codificação JPEG, rede, decodificação no servidor, inferência e retorno. Esse custo é parte legítima da experiência avaliada.

Os resultados são compatíveis com o Edge ser mais rápido para este cliente, esta EC2, estes vídeos e esta rota. A diferença não pode ser atribuída exclusivamente à rede: o hardware é diferente, os cenários agrupam várias mudanças e o uso de recursos da EC2 não foi amostrado. A formulação correta é **“não observamos vantagem da Cloud nas condições testadas”**, e não “a Cloud é sempre pior”.

### 9.2 A hipótese original e o resultado negativo

O protocolo já previa que a Cloud poderia não vencer nenhum cenário. Portanto, a ausência de um ponto de inversão não contradiz a hipótese; é um resultado a relatar. O dado também mostra que aumentar a carga no cliente não garantiu que a EC2 compensasse o processamento remoto. Na configuração medida, o cenário pesado continuou mais lento na Cloud tanto no processamento da EC2 quanto no tempo por quadro.

Como a pergunta original menciona “sob quais condições de rede”, mas a rede não foi controlada em múltiplos níveis, o artigo não deve afirmar que encontrou o limiar de rede ou de carga em que Cloud passa a compensar. Isso exigiria novos níveis de latência, largura de banda e perda controlados.

### 9.3 Vantagens e custos relativos de cada abordagem

| Abordagem | Vantagens ou motivação | Custos e limites |
|---|---|---|
| Edge | Processar próximo à fonte pode evitar a comunicação remota por quadro e reduzir dependência da Cloud. Na bateria A, o Edge teve maior FPS que a Cloud nos três perfis. | Capacidade limitada pelo dispositivo; no cenário 3 não alcançou 30 FPS. Energia e autonomia não foram medidas. |
| Cloud | Oferece processamento centralizado e potencial de elasticidade, se recursos e serviços adequados forem disponibilizados. | Depende da rede para receber os dados e devolver resultados. Na bateria A, a execução remota não superou o Edge; escalabilidade não foi testada. |
| Híbrida | Teoricamente, pode combinar triagem próxima à fonte com recursos remotos e reduzir envio contínuo quando somente uma fração dos dados precisa ser encaminhada [shi2016edge; yousefpour2019fog]. | O benefício depende do padrão de atividade e da política de seleção; encaminhamento frequente pode reduzir ou eliminar a economia potencial. Pode haver descarte de eventos pela triagem local. Não foi avaliada experimentalmente neste artigo. |

### 9.4 Como posicionar a abordagem híbrida sem contradição

O benchmark pergunta: **“O envio de todos os quadros à Cloud melhora o desempenho frente ao processamento local?”** A resposta do Ambiente A é não, nas condições observadas.

A arquitetura híbrida responde a uma questão conceitual diferente: **“Como distribuir a triagem e o processamento remoto quando se deseja evitar enviar continuamente todos os dados de vídeo?”** A literatura motiva essa divisão entre processamento próximo à fonte e serviços remotos [shi2016edge; yousefpour2019fog; nauman2020multimedia]. O artigo pode explicar o fluxo conceitual e suas condições, mas não alegar que a demonstração local comprovou redução de tráfego, latência ou custo.

Assim, a conclusão coesa é:

> Para o detector e os ambientes avaliados, o processamento local apresentou melhor desempenho que o envio contínuo de quadros à EC2. A literatura sobre Edge/Fog e IoT multimídia oferece fundamento para investigar uma arquitetura híbrida que distribua triagem local e processamento remoto. Este artigo não avalia experimentalmente essa alternativa, portanto seus possíveis efeitos sobre tráfego, latência e qualidade de detecção permanecem como hipóteses para trabalho futuro.

Não afirmar que a EC2 faz classificação avançada de pessoas/animais, reconhecimento facial, armazenamento de longo prazo ou agregação de alertas. Essas funções não fazem parte do pipeline implementado.

## 10. Webcam USB e enquadramento como IoT

Uma webcam USB, isoladamente, normalmente é um **sensor periférico**, não um dispositivo IoT autônomo: ela não executa processamento ou comunicação IP independente. Porém, o sistema pode ser estudado como uma arquitetura de IoT multimídia quando a webcam atua como fonte de vídeo conectada a um PC que funciona como **gateway/nó Edge**, e esse nó se comunica com um serviço Cloud.

Para este projeto, a webcam USB é suficiente para a demonstração, desde que o artigo descreva com precisão a composição **câmera/sensor → PC gateway Edge → EC2 Cloud** e não chame a webcam de câmera IoT autônoma. A bateria científica atual usa vídeos gravados, não captura direta da webcam; deixar essa diferença explícita.

Não recomendamos substituir a fonte experimental pela câmera do celular via Microsoft “Vincular ao Celular” nesta etapa. Esse caminho adiciona uma aplicação intermediária, enlace sem fio, possível compressão e latência não controladas, confundindo a comparação principal. Poderia ser uma extensão futura, com protocolo separado, caracterização da rede e repetição da coleta. Usar o celular não torna automaticamente o estudo mais IoT.

## 11. Limitações e ameaças à validade

1. **Generalização:** três vídeos, um cliente A, uma EC2 e uma rota principal não representam toda a variedade de dispositivos ou redes.
2. **Ambiente B incompleto:** duas de cinco repetições, conforme informado; a replicação ainda não é confirmatória.
3. **Estímulos:** os vídeos não cumprem integralmente as durações/intervalos previstos no PDF.
4. **Cenários compostos:** resolução, algoritmo, filtros, morfologia e qualidade JPEG variam em conjunto.
5. **Imagem Cloud comprimida:** pode alterar a máscara e as decisões; concordância não equivale a verdade-terreno.
6. **Sem ground truth quadro a quadro:** não há métricas de precisão, recall, F1 ou taxa de falsos alarmes.
7. **Escopo de tráfego:** `payload_bytes` mede o corpo JPEG da aplicação, não os bytes totais do enlace.
8. **Escopo temporal:** `rtt_or_e2e_ms` mede o ciclo por quadro após redimensionamento; não mede latência entre início do movimento e decisão/alerta de evento.
9. **Recursos Cloud:** CPU e RAM registrados pertencem ao cliente; não há amostragem de utilização da EC2.
10. **Híbrida não avaliada:** a arquitetura híbrida é discutida teoricamente; a demonstração local não compõe a análise de resultados deste artigo.

## 12. Trabalhos futuros

Priorizar extensões que respondam a lacunas claramente identificadas:

1. Completar Ambiente B e repetir a comparação pareada com protocolo idêntico.
2. Anotar os vídeos quadro a quadro, com protocolo e, se possível, mais de um anotador; comparar as decisões com verdade-terreno e calcular métricas de detecção.
3. Avaliar o híbrido em experimento próprio, com replay dos mesmos vídeos e comparação entre envio contínuo e envio seletivo.
4. Medir bytes no enlace ou contabilizar explicitamente todas as camadas de tráfego; não usar payload JPEG como sinônimo de tráfego total.
5. Medir o intervalo entre início anotado do evento e decisão final em uma captura temporal instrumentada.
6. Variar latência, largura de banda e perda de pacotes de forma controlada antes de concluir sob quais condições a Cloud passa a compensar.
7. Medir recursos do servidor Cloud e, se relevante, energia no dispositivo Edge.
8. Avaliar uma câmera IP ou dispositivo IoT com capacidade de processamento própria apenas se a equipe puder manter fonte, codificação, rede e condições experimentais comparáveis.

## 13. Estrutura sugerida para o artigo SBC (5–8 páginas)

### Resumo e Abstract

Incluir problema, objetivo, desenho (Edge/Cloud, três perfis, vídeos e repetições), principais resultados do Ambiente A e a conclusão delimitada. Mencionar que B é parcial se ainda estiver assim no momento da submissão. Se a abordagem híbrida for citada, identificá-la somente como motivação teórica, nunca como resultado do benchmark.

### 1. Introdução

- IoT multimídia gera dados de vídeo e exige decisões sobre onde processá-los.
- Edge e Cloud envolvem compromissos diferentes entre processamento local e comunicação.
- Apresentar a pergunta de pesquisa e os objetivos.
- Declarar a contribuição como avaliação exploratória e, se couber, discussão teórica de uma alternativa híbrida.

### 2. Fundamentação teórica e trabalhos relacionados

- IoT multimídia e tráfego de vídeo: Nauman et al.
- Computação Edge: Shi et al.
- Cloud: Armbrust et al.
- Fog/Edge/Cloud e distribuição: Yousefpour et al.
- Subtração de fundo/MOG2: Zivkovic.
- Relacionar cada fonte à pergunta do projeto, evitando uma lista de citações desconectada.

### 3. Arquitetura e estratégias avaliadas

- Descrever os caminhos de quadro Edge e Cloud.
- Explicar detector compartilhado, JPEG, requisição sequencial e retorno.
- Se houver espaço, introduzir a arquitetura híbrida como alternativa conceitual baseada na literatura, deixando explícito que não foi avaliada experimentalmente.

### 4. Metodologia

- Equipamentos, software, região/instância e redes.
- Vídeos, critérios de seleção e limitações de conformidade.
- Perfis de processamento e alteração do cenário 1.
- Repetições, pareamento, métricas e definições.
- Plano de análise estatística e tratamento do Ambiente B parcial.

### 5. Resultados

- Integridade e número de execuções.
- Tabela de FPS e latência por perfil.
- Tempo interno do algoritmo separado do ciclo ponta a ponta.
- Payload e concordância com nomes precisos.
- B em tabela ou parágrafo separado, com `n` explícito, se houver valores verificáveis.

### 6. Discussão

- Por que Edge foi mais rápido na configuração observada.
- Por que isso não prova inferioridade universal da Cloud.
- Relação entre envio sequencial, RTT, payload e vazão.
- Interpretação da concordância sem chamá-la de acurácia.
- Híbrido como alternativa teórica motivada pela literatura, sem resultados de execução local.
- Vantagens e limites de cada abordagem.

### 7. Limitações e ameaças à validade

Usar os itens da seção 11, com prioridade às limitações que afetam diretamente as conclusões.

### 8. Conclusão e trabalhos futuros

Responder à pergunta no escopo medido, dizer claramente que não foi observado ponto de inversão favorável à Cloud no Ambiente A e apresentar o híbrido como alternativa teórica para investigação futura, não como resultado experimental ou prova de eficácia.

## 14. Rascunho de conclusão para revisão

> Este estudo comparou a execução local e a execução remota de um detector de movimento em três perfis de processamento, usando os mesmos vídeos e o mesmo código de detecção. No Ambiente A, a estratégia Edge apresentou maior FPS em todas as comparações pareadas, enquanto a estratégia Cloud adicionou o custo de codificação e comunicação a cada quadro. A concordância elevada entre as estratégias indica consistência das decisões para os estímulos utilizados, mas não permite inferir acurácia por ausência de verdade-terreno anotada. Os resultados delimitam-se aos vídeos, equipamentos e rota avaliados e não demonstram que a Cloud seja inferior em geral. A literatura motiva arquiteturas híbridas que distribuem funções entre Edge e Cloud, mas este estudo não avalia experimentalmente essa alternativa nem seus possíveis efeitos sobre tráfego, latência ou qualidade de detecção.

## 15. Lista de conferência antes de submeter

- [ ] Confirmar a versão final do código e registrar commit/identificador da coleta.
- [ ] Confirmar parâmetros executados versus PDF original, especialmente cenário 1.
- [ ] Conferir cada célula e pareamento Edge/Cloud no Ambiente B.
- [ ] Não misturar CSVs A/B; não apresentar B com duas repetições como confirmação.
- [ ] Conferir unidades e definições de todas as métricas nas tabelas/figuras.
- [ ] Não chamar concordância de acurácia.
- [ ] Não chamar payload JPEG medido na bateria de tráfego total no enlace.
- [ ] Não chamar latência por quadro de latência até decisão do evento.
- [ ] Não atribuir à EC2 classificação de objetos ou tarefas não implementadas.
- [ ] Não incluir números, gráficos, capturas de tela ou observações de testes exploratórios da integração híbrida local.
- [ ] Apresentar a arquitetura híbrida somente como discussão teórica apoiada pelas referências, sem alegar benefícios medidos neste projeto.
- [ ] Declarar que os cenários alteram vários fatores simultaneamente.
- [ ] Verificar títulos, autores, páginas, DOI e estilo das referências no template SBC.
- [ ] Conferir limite de páginas, resumo/abstract e comandos de citação no template oficial do evento.
