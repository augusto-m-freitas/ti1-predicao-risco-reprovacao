# PREDIÇÃO DE RISCO DE REPROVAÇÃO A PARTIR DE HÁBITOS DE ESTUDO E ROTINA DE ALUNOS DO ENSINO SECUNDÁRIO

**Augusto Menezes Freitas**, augusto.freitas@sga.pucminas.br

**Augusto Vitelli Leão**, vitelliavl@gmail.com

**Gabriel Dias Martins de Oliveira Diniz**, 1662180@pucminas.edu.br

**Lucca Morais Moreira**, lucca.morais@sga.pucminas.br

**Pedro Cordeiro Ventura**, 1464564@pucminas.edu.br

**Pedro Henrique de Moura Resende**, 1663245@pucminas.edu.br

**Victor Ayres Pacheco**, 1688855@pucminas.edu.br

---

Professor:

**Prof. Gabriel Barbosa da Fonseca**

---

*Curso de Ciência de Dados, Unidade Praça da Liberdade*

*Instituto de Informática e Ciências Exatas – Pontifícia Universidade Católica de Minas Gerais (PUC MINAS), Belo Horizonte – MG – Brasil*

---

***Resumo.*** *Este trabalho investiga em que medida hábitos de estudo e rotina de vida, observáveis no início do ano letivo, permitem antecipar o risco de reprovação de alunos do ensino secundário. Utiliza-se a base Student Performance (UCI, 2014), composta por registros reais de duas escolas portuguesas coletados por meio de boletins escolares e questionários, tendo a base de Matemática como fonte principal e a base de Língua Portuguesa como fonte de enriquecimento, unidas por treze atributos demográficos estáveis. A análise exploratória identificou três achados determinantes para o projeto: as notas parciais do ano corrente apresentam correlação de até 0,905 com o atributo alvo e foram excluídas do conjunto de preditores; trinta e oito alunos registram nota final zero, dos quais vinte e cinco tinham nota positiva no segundo período, o que caracteriza abandono e não desempenho nulo; e 28,8% dos alunos presentes nas duas disciplinas obtêm resultados divergentes, aprovando em uma e reprovando na outra. Esses achados orientam o projeto para a investigação dos limites da predição, e não apenas de sua maximização.*

---

## 1. Introdução

### 1.1 Contextualização

O acompanhamento do desempenho escolar é uma das atribuições centrais da gestão pedagógica na educação básica. Historicamente, essa atividade se apoia em indicadores retrospectivos: notas já lançadas, frequência consolidada e registros de reprovação em anos anteriores. O problema dessa abordagem é temporal. Quando a primeira avaliação formal do ano é registrada, parte relevante do período letivo já decorreu, e as possibilidades de intervenção se reduzem proporcionalmente.

A área de mineração de dados educacionais surgiu, em boa medida, como resposta a essa limitação. A proposta é utilizar informações disponíveis antes das avaliações formais — características socioeconômicas, hábitos declarados de estudo, rotina de vida e histórico escolar prévio — para estimar o risco de insucesso e orientar a alocação de recursos de apoio pedagógico, que são notoriamente escassos.

O trabalho de referência nessa linha para o contexto português é o de Cortez e Silva (2008), que coletou dados de duas escolas secundárias por meio de boletins e questionários aplicados aos alunos, e modelou o desempenho final sob tarefas de classificação e regressão. É essa base, posteriormente disponibilizada no repositório da Universidade da Califórnia em Irvine, que fundamenta o presente projeto.

### 1.2 Problema

O problema dirigido por dados investigado neste trabalho é o seguinte: variáveis de rotina de estudo e contexto familiar, observáveis no início do ano letivo e independentes de qualquer avaliação já realizada, carregam sinal suficiente para identificar alunos em risco de reprovação?

A formulação exige uma restrição metodológica que não é trivial. A base utilizada contém, além da nota final, as notas dos dois primeiros períodos do mesmo ano letivo. Incluí-las tornaria o problema trivial e, sobretudo, inútil: prever a nota final a partir de notas anteriores do mesmo ano não antecipa nada que a escola já não saiba. A análise exploratória apresentada na Seção 3 quantifica essa dependência.

### 1.3 Pergunta principal

**Até que ponto hábitos de estudo e rotina de vida permitem identificar alunos em risco de reprovação antes da realização de qualquer avaliação do ano letivo, e essa capacidade preditiva se mantém quando se altera a disciplina avaliada?**

### 1.4 Objetivo geral

Avaliar em que medida atributos de rotina de estudo, contexto familiar e histórico escolar prévio, registrados na base Student Performance, permitem classificar corretamente o risco de reprovação de alunos do ensino secundário sem recorrer às notas parciais do ano corrente.

#### 1.4.1 Objetivos específicos

- Construir e documentar a integração entre a base principal de Matemática e a base de enriquecimento de Língua Portuguesa, identificando e tratando os pareamentos ambíguos decorrentes da ausência de um identificador único de aluno.
- Quantificar a contribuição isolada das notas parciais para a predição do resultado final, comparando o desempenho dos modelos com e sem esses atributos.
- Induzir e comparar ao menos dois modelos de classificação de risco de reprovação, avaliando-os por precisão, revocação e medida F, com atenção particular à revocação da classe de risco.
- Verificar a estabilidade do modelo entre disciplinas, treinando em uma base e avaliando na outra.
- Identificar, por meio de medidas de importância de atributos, quais variáveis sustentam a decisão dos modelos, avaliando criticamente se descrevem comportamento do aluno ou condição socioeconômica herdada.

### 1.5 Justificativas

A relevância social do problema decorre da natureza dos recursos envolvidos. Programas de reforço escolar, tutoria e acompanhamento pedagógico individualizado são limitados e, na prática, alocados de forma reativa, após o registro do primeiro resultado insatisfatório. Um instrumento que ofereça estimativa de risco antes da primeira avaliação altera tanto quem recebe apoio quanto o momento em que o recebe. No conjunto analisado, 32,9% dos alunos de Matemática terminam o ano abaixo da nota mínima de aprovação, o que dimensiona a população potencialmente beneficiada.

Do ponto de vista acadêmico, o trabalho se justifica por submeter a exame uma prática recorrente na literatura de predição de desempenho escolar: a inclusão de notas parciais entre os atributos preditores, seguida do relato de métricas elevadas.

Cabe registrar, como contrapartida, um risco ético que o projeto assume como objeto de discussão. Diversos atributos disponíveis — escolaridade e ocupação dos pais, acesso à internet no domicílio, tempo de deslocamento até a escola — funcionam como indicadores de condição socioeconômica. Um modelo que se apoie predominantemente neles não identifica alunos que estudam pouco, mas alunos de origem desfavorecida.

## 2. Público alvo

O sistema resultante destina-se ao uso interno da equipe pedagógica de instituições de ensino secundário, e não ao uso direto por alunos ou responsáveis. Três perfis foram identificados.

A **coordenação pedagógica** é o perfil decisor, responsável pela alocação de vagas em programas de reforço. Possui domínio do vocabulário educacional, mas não necessariamente de conceitos estatísticos como limiar de decisão. Para esse perfil, a saída deve ser apresentada como ordenação de prioridade acompanhada de justificativa legível.

O **professor regente** é o perfil consultivo, com conhecimento qualitativo sobre cada aluno que o modelo não captura. Sua relação com a ferramenta é de verificação, e o sistema deve permitir discordância registrada em vez de operar como veredito.

O **gestor escolar** consome resultados agregados para planejamento orçamentário. Para esse perfil, a calibração das estimativas agregadas importa mais que o desempenho individual do modelo.

---

## 3. Análise exploratória dos dados

### 3.1 Procedimentos realizados

A análise foi conduzida integralmente em Python 3.12, com `pandas` para manipulação tabular, `matplotlib` e `seaborn` para as visualizações, e `scikit-learn` para os testes preliminares de modelagem. Todo o código está no arquivo `analise_exploratoria.py`, executável de ponta a ponta, que reproduz as tabelas e figuras deste relatório.

A sequência de etapas foi a seguinte:

1. **Carga e conferência de integridade** — verificação de dimensões, valores ausentes, registros duplicados e unicidade da chave de junção.
2. **Integração das duas fontes** — junção por atributos demográficos, identificação dos pareamentos ambíguos e construção dos formatos largo e longo.
3. **Análise univariada** — estatística de primeira ordem para atributos numéricos e distribuição de frequências para categóricos.
4. **Análise do atributo alvo** — distribuição da nota final, taxa de reprovação e investigação das notas iguais a zero.
5. **Análise bivariada** — correlação entre atributos e alvo, comportamento do alvo por categoria.
6. **Detecção de outliers e inconsistências** — critério do intervalo interquartil.
7. **Comparação entre disciplinas** — concordância de resultado para os alunos presentes nas duas bases.

### 3.2 Origem e características das fontes

Os dados provêm do conjunto Student Performance, doado por Paulo Cortez ao UCI Machine Learning Repository em 2014 e licenciado sob Creative Commons Attribution 4.0. Os registros foram coletados em duas escolas secundárias portuguesas — Gabriel Pereira e Mousinho da Silveira — no ano letivo de 2005 a 2006, combinando informações de boletins escolares com respostas a questionário aplicado aos alunos. Trata-se de dado empírico, e não simulado.

|Característica|Fonte principal|Fonte de enriquecimento|
|-|-|-|
|Arquivo|`student-mat.csv`|`student-por.csv`|
|Disciplina|Matemática|Língua Portuguesa|
|Registros|395|649|
|Atributos|33|33|
|Separador|ponto e vírgula|ponto e vírgula|
|Valores ausentes|0|0|
|Linhas duplicadas|0|0|

### 3.3 Integração das fontes

A integração é realizada por junção sobre treze atributos demográficos estáveis: `school`, `sex`, `age`, `address`, `famsize`, `Pstatus`, `Medu`, `Fedu`, `Mjob`, `Fjob`, `reason`, `nursery` e `internet`. A operação acrescenta aos registros principais os atributos do mesmo aluno na segunda disciplina, caracterizando enriquecimento por adição de colunas.

A conferência de integridade revelou uma limitação não documentada na fonte original: **os treze atributos não constituem chave primária**. Há 4 registros duplicados sob esse critério na base de Matemática e 12 na de Língua Portuguesa. Em consequência, parte dos pareamentos é ambígua.

|Etapa|Registros|
|-|-|
|Pareamentos brutos resultantes da junção|382|
|Pareamentos ambíguos (grupos com mais de um par possível)|24|
|**Alunos com correspondência inequívoca**|**358**|

Adotou-se o descarte dos 24 pareamentos ambíguos, por não haver critério para decidir qual correspondência é a correta.

Dois formatos foram construídos, com finalidades distintas:

- **Formato largo** — 358 linhas, uma por aluno, com as notas das duas disciplinas lado a lado. Destina-se ao teste de transferência entre disciplinas.
- **Formato longo** — 1.044 linhas (395 + 649), com uma coluna `disciplina` e um identificador `id_aluno`. Preserva todos os registros, mas 358 indivíduos aparecem duas vezes, o que **obriga ao uso de validação cruzada agrupada por aluno**. A divisão aleatória convencional colocaria o mesmo indivíduo em treino e teste, inflando artificialmente as métricas.

### 3.4 Dicionário de dados

Os trinta e três atributos são comuns às duas fontes. Os atributos `paid`, `absences`, `G1`, `G2` e `G3` referem-se especificamente à disciplina do arquivo em que constam; após a junção, recebem sufixo indicativo da disciplina de origem.

Os tipos foram classificados em quatro categorias: **nominal** (categoria sem ordem), **binário** (nominal de dois níveis), **ordinal** (categoria com ordem, armazenada como inteiro no arquivo) e **discreto** (contagem ou medida numérica).

|Atributo|Tipo|Valores|Descrição|
|-|-|-|-|
|`school`|Binário|GP, MS|Escola: Gabriel Pereira ou Mousinho da Silveira|
|`sex`|Binário|F, M|Sexo do aluno|
|`age`|Discreto|15 a 22|Idade em anos|
|`address`|Binário|U, R|Tipo de endereço: urbano ou rural|
|`famsize`|Binário|LE3, GT3|Tamanho da família: até 3 ou mais de 3 membros|
|`Pstatus`|Binário|T, A|Coabitação dos pais: juntos ou separados|
|`Medu`|Ordinal|0 a 4|Escolaridade da mãe: nenhuma a ensino superior|
|`Fedu`|Ordinal|0 a 4|Escolaridade do pai: nenhuma a ensino superior|
|`Mjob`|Nominal|5 categorias|Ocupação da mãe: teacher, health, services, at_home, other|
|`Fjob`|Nominal|5 categorias|Ocupação do pai: teacher, health, services, at_home, other|
|`reason`|Nominal|4 categorias|Motivo da escolha da escola: home, reputation, course, other|
|`guardian`|Nominal|3 categorias|Responsável legal: mother, father, other|
|`traveltime`|Ordinal|1 a 4|Tempo até a escola: menos de 15 min a mais de 1 h|
|`studytime`|Ordinal|1 a 4|Estudo semanal: menos de 2 h a mais de 10 h|
|`failures`|Discreto|0 a 3|Reprovações anteriores (4 indica mais de três)|
|`schoolsup`|Binário|yes, no|Apoio educacional extra da escola|
|`famsup`|Binário|yes, no|Apoio educacional da família|
|`paid`|Binário|yes, no|Aulas particulares pagas na disciplina|
|`activities`|Binário|yes, no|Participação em atividades extracurriculares|
|`nursery`|Binário|yes, no|Frequentou educação infantil|
|`higher`|Binário|yes, no|Pretende cursar ensino superior|
|`internet`|Binário|yes, no|Acesso à internet em casa|
|`romantic`|Binário|yes, no|Possui relacionamento afetivo|
|`famrel`|Ordinal|1 a 5|Qualidade das relações familiares|
|`freetime`|Ordinal|1 a 5|Tempo livre após a escola|
|`goout`|Ordinal|1 a 5|Frequência de saídas com amigos|
|`Dalc`|Ordinal|1 a 5|Consumo de álcool em dias úteis|
|`Walc`|Ordinal|1 a 5|Consumo de álcool no fim de semana|
|`health`|Ordinal|1 a 5|Estado de saúde autorrelatado|
|`absences`|Discreto|0 a 93|Número de faltas no ano letivo|
|`G1`|Discreto|0 a 20|Nota do 1.º período — **excluído do escopo**|
|`G2`|Discreto|0 a 20|Nota do 2.º período — **excluído do escopo**|
|`G3`|Discreto|0 a 20|Nota final do ano — **atributo alvo**|

**Composição por tipo:** 13 binários, 4 nominais com mais de dois níveis, 10 ordinais e 6 discretos. Observa-se que os dez atributos ordinais são armazenados como inteiros nos arquivos e, portanto, são lidos como numéricos pelo `pandas`. São conceitualmente categóricos, e essa distinção importa na etapa de preparação: tratá-los como contínuos pressupõe que os intervalos entre os níveis sejam iguais, o que não é verdade — a diferença entre estudar menos de 2 h e de 2 a 5 h não equivale à diferença entre 5 a 10 h e mais de 10 h.

### 3.5 Descrição dos dados numéricos

A tabela apresenta a estatística descritiva de primeira ordem, comparando as duas fontes.

|Atributo|Média Mat.|DP Mat.|Média Port.|DP Port.|Faixa|
|-|-:|-:|-:|-:|:-:|
|`age`|16,70|1,28|16,74|1,22|15 a 22|
|`Medu`|2,75|1,09|2,51|1,13|0 a 4|
|`Fedu`|2,52|1,09|2,31|1,10|0 a 4|
|`traveltime`|1,45|0,70|1,57|0,75|1 a 4|
|`studytime`|2,04|0,84|1,93|0,83|1 a 4|
|`failures`|0,33|0,74|0,22|0,59|0 a 3|
|`famrel`|3,94|0,90|3,93|0,96|1 a 5|
|`freetime`|3,24|1,00|3,18|1,05|1 a 5|
|`goout`|3,11|1,11|3,18|1,18|1 a 5|
|`Dalc`|1,48|0,89|1,50|0,92|1 a 5|
|`Walc`|2,29|1,29|2,28|1,28|1 a 5|
|`health`|3,55|1,39|3,54|1,45|1 a 5|
|`absences`|5,71|8,00|3,66|4,64|0 a 75|
|`G1`|10,91|3,32|11,40|2,75|0 a 20|
|`G2`|10,71|3,76|11,57|2,91|0 a 20|
|**`G3` (alvo)**|**10,42**|**4,58**|**11,91**|**3,23**|**0 a 20**|

A figura a seguir apresenta a distribuição dos atributos de rotina.

![Distribuição dos atributos de rotina](../assets/figuras/01_rotina_histogramas.png)

Três observações se destacam. A nota final é sistematicamente mais baixa em Matemática, com média 10,42 contra 11,91, e dispersão consideravelmente maior. O atributo de faltas exibe assimetria acentuada, com mediana 4 e máximo 75. E o tempo semanal de estudo concentra-se nas duas faixas inferiores: 303 dos 395 alunos de Matemática declaram estudar menos de cinco horas por semana.

### 3.6 Descrição dos dados categóricos

Para os atributos qualitativos, apresentam-se o número de categorias distintas e a moda em cada fonte, com a respectiva frequência relativa.

|Atributo|Categorias|Moda (Matemática)|Moda (Língua Portuguesa)|
|-|:-:|:-:|:-:|
|`higher`|2|yes (94,9%)|yes (89,4%)|
|`Pstatus`|2|T (89,6%)|T (87,7%)|
|`schoolsup`|2|no (87,1%)|no (89,5%)|
|`nursery`|2|yes (79,5%)|yes (78,7%)|
|`address`|2|U (77,7%)|U (69,6%)|
|`famsize`|2|GT3 (71,1%)|GT3 (70,4%)|
|`guardian`|3|mother (69,1%)|mother (68,9%)|
|`romantic`|2|no (66,6%)|no (63,2%)|
|`internet`|2|yes (83,3%)|yes (76,7%)|
|`famsup`|2|yes (61,3%)|yes (61,3%)|
|`Fjob`|5|other (54,9%)|other (57,0%)|
|`paid`|2|no (54,2%)|no (94,0%)|
|`sex`|2|F (52,7%)|F (59,0%)|
|`activities`|2|yes (50,9%)|no (51,5%)|
|`reason`|4|course (36,7%)|course (43,9%)|
|`Mjob`|5|other (35,7%)|other (39,8%)|
|`school`|2|GP (88,4%)|GP (65,2%)|

Vários atributos apresentam forte desbalanceamento, com categoria dominante acima de 85%: `higher`, `Pstatus` e `schoolsup`. Atributos nessas condições tendem a contribuir pouco para a discriminação entre classes.

O atributo `paid` comporta-se de modo notavelmente distinto entre as fontes — 45,8% de respostas afirmativas em Matemática contra apenas 6,0% em Língua Portuguesa. Isso reforça sua interpretação como característica da disciplina, e não do aluno, e justifica mantê-lo com sufixo após a junção.

A figura seguinte ordena os atributos categóricos pela amplitude da taxa de reprovação entre suas categorias, medida que indica poder de separação entre aprovados e reprovados.

![Amplitude da taxa de reprovação por atributo categórico](../assets/figuras/06_categoricos_amplitude.png)

O atributo `higher` apresenta a maior amplitude: entre os alunos que declaram pretender cursar ensino superior, a reprovação é de 31,2%; entre os que não pretendem, 65,0%. A diferença de 33,8 pontos percentuais é a maior do conjunto. Cabe cautela na interpretação, porém: apenas 20 alunos compõem o segundo grupo, e a intenção de cursar ensino superior é plausivelmente consequência do desempenho, e não apenas causa.

### 3.7 Análise do atributo alvo

|Métrica|Matemática|Língua Portuguesa|
|-|-:|-:|
|Média|10,42|11,91|
|Desvio padrão|4,58|3,23|
|Mediana|11|12|
|Taxa de reprovação (nota < 10)|32,9%|15,4%|
|Notas iguais a zero|38 (9,6%)|15 (2,3%)|

![Distribuição da nota final](../assets/figuras/02_distribuicao_alvo.png)

A distribuição revela uma anomalia que não é visível na estatística descritiva: **um pico isolado em zero, separado do restante da distribuição por um vão entre as notas 1 e 4**. A investigação desse grupo mostrou que, dos 38 alunos com nota final zero em Matemática, 25 tinham nota positiva no segundo período.

Isso caracteriza abandono ou ausência à avaliação final, e não desempenho nulo efetivo. A distinção é relevante para o projeto: prever abandono é um problema diferente de prever desempenho baixo, e pode exigir atributos distintos. O tratamento adotado está na Seção 4.3 — marcação com indicador, sem remoção — e seu efeito sobre o desempenho foi medido na Seção 7.5, com resultado que confirmou a relevância da distinção.

### 3.8 Outliers e inconsistências

Aplicou-se o critério do intervalo interquartil, considerando como outlier o valor superior a Q3 + 1,5 × IQR.

|Base|Atributo|Q1|Q3|Limite superior|Acima do limite|%|Máximo|
|-|-|-:|-:|-:|-:|-:|-:|
|Matemática|`absences`|0|8|20,0|15|3,8%|75|
|Matemática|`age`|16|18|21,0|1|0,3%|22|
|Matemática|`G3`|8|14|23,0|0|0,0%|20|
|Língua Portuguesa|`absences`|0|6|15,0|21|3,2%|32|
|Língua Portuguesa|`age`|16|18|21,0|1|0,2%|22|
|Língua Portuguesa|`G3`|10|14|20,0|0|0,0%|19|

Os outliers concentram-se no atributo de faltas, cuja distribuição é de cauda longa. Vale observar que esses valores não são erros de registro: um aluno com 75 faltas é plausível e, provavelmente, informativo justamente por isso. A decisão não é remover, mas escolher entre manter, aplicar transformação logarítmica ou discretizar em faixas.

O atributo alvo não apresenta outliers pelo critério aplicado, o que é esperado dada sua escala limitada a 0–20. Isso confirma que o pico em zero identificado na seção anterior **não seria detectado por critério estatístico convencional** — foi necessário inspecionar a distribuição visualmente e cruzar com as notas parciais.

### 3.9 Relações entre atributos e alvo

A tabela apresenta a correlação de Pearson entre cada atributo numérico e a nota final, na base de Matemática.

|Atributo|Correlação com `G3`|
|-|-:|
|`G2`|**0,905**|
|`G1`|**0,801**|
|`failures`|−0,360|
|`Medu`|0,217|
|`age`|−0,162|
|`Fedu`|0,152|
|`goout`|−0,133|
|`traveltime`|−0,117|
|`studytime`|0,098|
|`health`|−0,061|
|`Dalc`|−0,055|
|`Walc`|−0,052|
|`famrel`|0,051|
|`absences`|0,034|
|`freetime`|0,011|

O achado mais importante da análise exploratória está nas duas primeiras linhas. **As notas dos períodos anteriores apresentam correlação de 0,905 e 0,801 com a nota final.** Essa magnitude não representa poder preditivo no sentido útil: trata-se de nota prevendo nota, dentro do mesmo ano letivo. Um modelo que as utilize não antecipa informação alguma para a gestão pedagógica.

Testes preliminares quantificam o efeito. Utilizando `HistGradientBoostingRegressor` com validação cruzada agrupada por aluno, o coeficiente de determinação na base de Matemática é de **0,137 sem as notas parciais** e **0,864 com elas**. A diferença entre esses valores mede o vazamento e constitui um dos resultados do trabalho, retomado na Seção 9.1.

Entre os atributos efetivamente utilizáveis, `failures` é o mais forte, com −0,360. É um atributo de histórico, não de rotina. Os atributos de rotina propriamente ditos apresentam correlações baixas: `studytime` fica em 0,098 e `absences` em 0,034.

![Correlação entre atributos de rotina](../assets/figuras/03_correlacao_rotina.png)

A análise por categoria oferece leitura complementar e menos pessimista.

|Tempo de estudo semanal|Alunos|Taxa de reprovação|Nota média|
|-|-:|-:|-:|
|Menos de 2 h|105|35,2%|10,05|
|De 2 a 5 h|198|35,4%|10,17|
|De 5 a 10 h|65|24,6%|11,40|
|Mais de 10 h|27|25,9%|11,26|

A taxa de reprovação cai aproximadamente dez pontos percentuais entre os grupos que estudam menos de cinco horas e os que estudam mais. O efeito existe no agregado, portanto, mas é fraco no nível individual — a correlação de 0,098 e a dispersão visível nos boxplots indicam que o tempo de estudo, isoladamente, não separa aprovados de reprovados.

![Nota final por categoria de rotina](../assets/figuras/04_boxplots_alvo.png)

Nos boxplots, o contraste entre os painéis é instrutivo. As quatro caixas de tempo de estudo são quase indistinguíveis. Já em reprovações anteriores, a mediana cai de 11 para 7 conforme o número aumenta, e nos grupos com duas ou três reprovações a caixa inteira encosta no zero.

### 3.10 Comparação entre as duas disciplinas

Para os 358 alunos com correspondência inequívoca entre as bases, a correlação entre as notas finais nas duas disciplinas é de **0,482**.

![Desempenho do mesmo aluno nas duas disciplinas](../assets/figuras/05_disciplinas_dispersao.png)

**103 alunos, ou 28,8% do total, obtêm resultados divergentes** — aprovam em uma disciplina e reprovam na outra. A distribuição desses casos não é simétrica: concentram-se no quadrante de reprovação em Matemática com aprovação em Língua Portuguesa, enquanto o inverso é raro.

O achado tem consequência direta sobre a pergunta principal. Se quase um terço dos alunos muda de classe conforme a disciplina avaliada, "aluno em risco" não é uma propriedade estável do indivíduo, e sim uma relação entre o aluno e a disciplina. Isso antecipa a dificuldade de transferência entre disciplinas, verificada em teste preliminar: um modelo treinado em Matemática e avaliado em Língua Portuguesa obteve coeficiente de determinação negativo, desempenho inferior ao de simplesmente prever a média.

### 3.11 Síntese dos principais achados

1. **Vazamento identificado e quantificado.** As notas parciais do ano corrente correlacionam-se a até 0,905 com o alvo. Sua inclusão eleva o coeficiente de determinação de 0,137 para 0,864, sem agregar utilidade. Decisão: exclusão do conjunto de preditores.
2. **Chave de junção imperfeita.** Os treze atributos usados para integrar as fontes não são únicos, gerando 24 pareamentos ambíguos dos 382 obtidos. Decisão: descarte, restando 358 alunos.
3. **Pico anômalo em zero.** 38 alunos em Matemática com nota final zero, dos quais 25 com nota positiva no segundo período. Caracteriza abandono, não desempenho. Tratado na Seção 4.3 e medido na Seção 7.5.
4. **Sinal de rotina fraco.** Nenhum atributo de rotina ultrapassa correlação de 0,14 com o alvo. O atributo mais forte entre os utilizáveis é `failures`, que é histórico escolar, não rotina.
5. **Instabilidade entre disciplinas.** 28,8% dos alunos divergem de resultado entre as duas matérias, e a transferência de modelo entre elas falha.
6. **Risco de proxy socioeconômico.** `Medu` e `Fedu` figuram entre os atributos de maior correlação com o alvo, acima de todos os de rotina. A análise de importância da Seção 6.5 verificou essa hipótese, com resultado moderadamente tranquilizador.

---

## 4. Preparação dos dados

Esta seção descreve o pré-processamento aplicado à base, a partir dos problemas identificados na análise exploratória. O código correspondente está em `preprocessamento.py`.

O princípio que orientou as decisões foi o seguinte: **nenhum registro foi removido**. Em um projeto cujo objetivo é identificar alunos em risco, as observações atípicas — muitas faltas, nota final zero, histórico de reprovações — são precisamente a população de interesse. Descartá-las por critério estatístico eliminaria o fenômeno que se pretende estudar.

### 4.1 Problemas identificados

|Problema|Diagnóstico|Gravidade|
|-|-|-|
|Vazamento por notas parciais|`G1` e `G2` correlacionam 0,801 e 0,905 com o alvo|Alta|
|Nota final zero anômala|38 casos em Matemática, 25 com nota positiva no 2.º período|Alta|
|Assimetria em `absences`|Assimetria de 3,67; máximo de 75 contra Q3 de 8|Média|
|Atributos categóricos em texto|17 atributos não numéricos, incompatíveis com os algoritmos|Média|
|Ordinais armazenados como inteiro|10 atributos com ordem, lidos como contínuos|Baixa|
|Valores ausentes|Nenhum|Inexistente|

### 4.2 Valores ausentes

**Nenhum tratamento aplicado.** As duas fontes são completas: zero valores ausentes em todos os 33 atributos, verificado em ambos os arquivos. Qualquer imputação seria injustificada e introduziria variabilidade artificial.

Registre-se que isso é incomum e decorre da natureza da coleta — os dados vêm de boletins escolares e de questionário aplicado presencialmente, e não de preenchimento voluntário.

### 4.3 Registros com nota final zero

Este foi o problema que exigiu a decisão mais delicada. A análise exploratória identificou 38 alunos com nota final zero em Matemática, dos quais 25 tinham nota positiva no segundo período, o que caracteriza abandono ou ausência à avaliação final, e não desempenho nulo efetivo.

Três opções foram consideradas:

1. **Remover os registros.** Elimina ruído, mas descarta 9,6% da base e, sobretudo, descarta justamente os casos de maior interesse pedagógico.
2. **Manter sem distinção.** Preserva o volume, mas mistura dois fenômenos distintos — insucesso acadêmico e evasão — sob o mesmo rótulo.
3. **Marcar com indicador e produzir duas bases.** Preserva todos os registros, torna o fenômeno explícito e permite medir o efeito da decisão.

**Adotou-se a terceira opção.** Foi criado o atributo `provavel_abandono`, e duas bases foram persistidas: `base_modelagem_completa.csv`, com 395 registros, e `base_modelagem_sem_abandono.csv`, com 357.

A razão para não decidir silenciosamente está no gráfico abaixo.

![Efeito da decisão sobre os registros com nota zero](../assets/figuras/08_efeito_abandono.png)

A taxa de reprovação cai de **32,9% para 25,8%** conforme a base escolhida — uma diferença de 7,1 pontos percentuais na prevalência da classe positiva. Uma decisão de pré-processamento que altera em quase um quarto a prevalência do fenômeno estudado não pode ser absorvida sem registro. Ambos os cenários foram avaliados na Seção 7.5, e a diferença de desempenho mostrou-se substancial.

### 4.4 Tratamento de outliers

Os outliers concentram-se em `absences`: 15 registros acima do limite do intervalo interquartil (20,0), com máximo de 75 faltas.

**Nenhum registro foi removido.** Esses valores não são erros de digitação nem de instrumentação: um aluno com 75 faltas é plausível, e é informativo precisamente por isso. Removê-lo significaria excluir o aluno de maior risco da base destinada a identificar alunos de risco.

A técnica aplicada foi de **transformação, não de exclusão**. Duas colunas derivadas foram criadas, deixando a escolha para a etapa de modelagem:

- `absences_log` — transformação logarítmica com `log1p`, que comprime a cauda preservando a ordenação.
- `absences_faixa` — discretização em quatro níveis (sem faltas, 1 a 4, 5 a 10, acima de 10).

![Transformação logarítmica do atributo de faltas](../assets/figuras/07_outliers_antes_depois.png)

O efeito sobre a distribuição é expressivo: a assimetria cai de **3,67 para 0,07**, sem que um único aluno seja descartado.

> **Revisão.** A Seção 7.7.2 comparou as três versões e constatou que o efeito sobre o desempenho dos modelos é nulo — a amplitude da medida F entre elas é uma ordem de grandeza menor que o desvio entre dobras. A melhora na estatística descritiva é real; a melhora no modelo, inexistente. A floresta aleatória é invariante a transformações monótonas, e o logaritmo é uma delas.

### 4.5 Codificação de variáveis categóricas

A codificação seguiu a classificação de tipos estabelecida no dicionário de dados (Seção 3.4), com tratamento distinto por natureza do atributo.

|Natureza|Quantidade|Técnica|Justificativa|
|-|:-:|-|-|
|Binários|13|Mapeamento direto para 0/1|Dois níveis não requerem expansão|
|Nominais|4|One-hot encoding|Sem ordem natural; codificação ordinal imporia hierarquia inexistente|
|Ordinais|10|Mantidos como inteiro|Possuem ordem; modelos de árvore cortam por limiar|

Os quatro nominais — `Mjob`, `Fjob`, `reason` e `guardian` — foram expandidos em 17 colunas indicadoras. Atribuir códigos sequenciais a eles implicaria, por exemplo, que a ocupação `health` estaria entre `teacher` e `services` em alguma escala, o que não tem significado.

A decisão sobre os ordinais merece justificativa, por ser a menos óbvia. Atributos como `studytime` e `Medu` são categóricos com ordem, mas com intervalos desiguais: a diferença entre estudar menos de 2 h e de 2 a 5 h não equivale à diferença entre 5 a 10 h e mais de 10 h. Tratá-los como contínuos assume intervalos iguais. **Optou-se por mantê-los como inteiros**, com a justificativa, à época, de que os modelos previstos eram baseados em árvore, que realizam cortes por limiar e não pressupõem equidistância.

> **Revisão.** Essa justificativa tornou-se inválida quando a etapa de modelagem incluiu uma regressão logística, que é linear e depende exatamente do pressuposto de equidistância. A decisão foi, portanto, reavaliada empiricamente na Seção 7.7. O resultado a confirma, mas por uma razão diferente da originalmente alegada.

O número de colunas passou de 36 para 49.

### 4.6 Seleção e transformação de atributos

**Atributos removidos.** Apenas `G1` e `G2`, pelo vazamento quantificado na Seção 3.9. A remoção é a decisão metodológica central do projeto, e seu custo — a queda do coeficiente de determinação de 0,864 para 0,137 — é um resultado a reportar, não um problema a contornar.

**Alvo criado.** `reprovado`, definido como nota final inferior a 10, com 32,9% de positivos na base completa.

**Atributos quase constantes.** Verificou-se a existência de atributos com categoria dominante acima de 95%. O único identificado foi `Fjob_health`, com 95,4%, e trata-se de artefato do one-hot encoding sobre uma categoria rara, não de um problema no dado original.

Deliberadamente, **nenhum atributo foi removido por desbalanceamento**. A tentação seria descartar `higher`, com 94,9% de respostas afirmativas, `Pstatus` com 89,6% e `schoolsup` com 87,1%. Mas a análise da Seção 3.6 mostrou que `higher` é o atributo categórico de **maior poder de separação** de toda a base: 31,2% de reprovação entre quem pretende cursar ensino superior contra 65,0% entre quem não pretende. Desbalanceamento não implica irrelevância, e o critério de frequência teria descartado o atributo mais informativo.

**Redundância.** Verificaram-se os pares mais plausivelmente redundantes: `Dalc` com `Walc` apresenta correlação de 0,648, e `Medu` com `Fedu`, de 0,623. Ambos ficam abaixo do limiar usual de 0,7, e os dois pares foram mantidos. A decisão de eliminá-los ficou a cargo da análise de importância de atributos, critério mais informativo que correlação entre pares; o resultado da Seção 6.5 não indicou redundância prejudicial, e ambos foram mantidos.

### 4.7 Normalização e padronização

**Não aplicada à base persistida**, por duas razões.

A primeira é que escalonamento é propriedade do modelo, não do dado. Árvores de decisão e seus ensembles são invariantes a transformações monótonas de escala; regressão logística, SVM e KNN não são. Padronizar a base de uma vez imporia uma escolha que depende de um algoritmo ainda não definido.

A segunda é a mais importante, e conecta-se ao tema central do projeto. **Ajustar o escalonador sobre a base inteira constitui vazamento**: a média e o desvio padrão usados para transformar o conjunto de teste teriam sido calculados com informação desse mesmo conjunto. Em um trabalho cuja contribuição é justamente quantificar o efeito do vazamento, cometer essa falha no pré-processamento seria contraditório.

O procedimento correto é encapsular o escalonamento em um `Pipeline` do scikit-learn, ajustado separadamente em cada dobra da validação cruzada:

```python
Pipeline([("escala", StandardScaler()),
          ("modelo", LogisticRegression())])
```

Isso foi aplicado na Seção 5.2, ao único modelo que o exigia.

### 4.8 Resultado do pré-processamento

|Etapa|Técnica|Registros afetados|Colunas afetadas|
|-|-|:-:|:-:|
|Valores ausentes|Nenhuma|0|0|
|Nota final zero|Marcação com indicador|38 marcados, 0 removidos|+1|
|Outliers em `absences`|`log1p` e discretização|0 removidos|+2|
|Binários|Mapeamento 0/1|—|13 convertidos|
|Nominais|One-hot|—|4 → 17|
|Ordinais|Mantidos como inteiro|—|0|
|`G1` e `G2`|Remoção|—|−2|
|Alvo|Criação de `reprovado`|—|+1|
|Normalização|Adiada para o `Pipeline`|—|0|

**Bases resultantes:**

- `base_modelagem_completa.csv` — 395 registros, 48 colunas, 32,9% de reprovação.
- `base_modelagem_sem_abandono.csv` — 357 registros, 48 colunas, 25,8% de reprovação.

Nenhuma linha foi descartada no primeiro arquivo. A segunda base existe para permitir a análise de sensibilidade descrita na Seção 4.3, e não substitui a primeira.

### 4.9 Observação sobre a validação

O pré-processamento não altera a restrição estabelecida na Seção 3.3: no formato longo, 358 alunos aparecem duas vezes, uma por disciplina. Qualquer avaliação deve usar validação cruzada agrupada por `id_aluno`. Divisão aleatória convencional colocaria o mesmo indivíduo em treino e teste, inflando as métricas por uma via diferente da do vazamento por `G1` e `G2`, porém com o mesmo efeito de superestimar o desempenho.

---

## 5. Indução de modelos

O código desta seção está em `modelagem.py`. A tarefa é de classificação binária: o alvo `reprovado` indica nota final inferior a 10.

### 5.0 Conjunto de modelagem e linha de base

O conjunto compreende 395 registros e 43 preditores, com 32,9% de positivos. Três atributos foram excluídos dos preditores além dos já removidos na preparação (Seção 4):

|Excluído|Razão|
|-|-|
|`G3`|é o alvo em escala contínua|
|`provavel_abandono`|derivado de `G3 == 0`; usá-lo seria vazamento do alvo|
|`absences`, `absences_faixa`|redundantes com `absences_log`|

A exclusão de `provavel_abandono` merece registro. O indicador foi criado na Seção 4.3 para documentar uma decisão de pré-processamento, e seria tentador aproveitá-lo como preditor por ser informativo. Mas sua definição é função direta do alvo: um modelo que o utilizasse atingiria desempenho elevado sem conteúdo preditivo algum. É a mesma classe de erro que motivou a exclusão de `G1` e `G2`, surgida em outra etapa do processo.

A manutenção de `absences_log` em lugar do atributo bruto é indiferente para a floresta aleatória, que é invariante a transformações monótonas, e favorável à regressão logística, que se beneficia da cauda comprimida.

**Linha de base.** Antes de qualquer modelo, estabeleceu-se o desempenho de um classificador trivial que responde sempre a classe majoritária. Com 67,1% de aprovados, esse classificador obtém **67,1% de acurácia e revocação zero**. Essa é a referência contra a qual toda acurácia reportada adiante deve ser lida; sem ela, um modelo com 67% de acerto pareceria razoável quando na verdade não aprendeu nada.

### 5.1 Amostragem e particionamento

Optou-se por **validação cruzada aninhada**, sem partição única de treino e teste.

A razão é de tamanho de amostra. Uma divisão convencional de 80/20 deixaria 79 registros de teste, dos quais cerca de 26 positivos. Estimativas de revocação sobre 26 casos variam drasticamente conforme a partição sorteada, e qualquer comparação entre modelos ficaria indistinguível do acaso.

O esquema adotado:

|Laço|Configuração|Função|
|-|-|-|
|Externo|5 dobras estratificadas × 3 repetições = 15 ajustes|estimar o desempenho|
|Interno|3 dobras estratificadas|ajustar os hiperparâmetros|

A separação entre os dois laços não é formalidade. Ajustar hiperparâmetros e reportar o melhor resultado da mesma busca superestima o desempenho, porque a escolha do parâmetro já observou os dados de teste. É vazamento, na etapa de seleção de modelo em vez da de atributos — e seria incoherente que um projeto cuja contribuição é medir o efeito do vazamento o cometesse em sua própria avaliação.

A estratificação preserva a proporção de 32,9% de positivos em cada dobra. **Não é necessário agrupar por aluno nesta base**: cada registro corresponde a um aluno distinto em Matemática. A restrição de agrupamento por `id_aluno`, estabelecida na Seção 3.3, permanece obrigatória caso se utilize o formato longo, em que 358 alunos aparecem duas vezes.

### 5.2 Modelo 1: Regressão Logística

**Justificativa da escolha.** É o classificador linear de referência para problemas binários com saída probabilística. Três razões sustentam sua inclusão:

1. Os coeficientes são diretamente interpretáveis como log-odds, atendendo ao objetivo específico de identificar em que atributos o modelo se apoia — questão central dada a preocupação com proxies socioeconômicos registrada na Seção 1.5.
2. Produz probabilidade, e não apenas rótulo, o que permite ordenar alunos por prioridade. Para o público-alvo descrito na Seção 2, uma lista ordenada é mais útil que uma classificação binária.
3. É sensível à escala dos atributos, o que obriga ao uso de `Pipeline` com `StandardScaler` ajustado por dobra — precisamente o procedimento defendido na Seção 4.7.

**Limitações assumidas.** Pressupõe relação linear entre preditores e log-odds. Trata os dez atributos ordinais como se tivessem intervalos iguais, o que a Seção 4.5 registrou não ser verdade: a diferença entre as faixas de tempo de estudo não é constante. Esse é o custo conhecido de manter os ordinais como inteiros.

```python
logistica = Pipeline([
    ("escala", StandardScaler()),          # ajustado dentro de cada dobra
    ("modelo", LogisticRegression(max_iter=2000, random_state=42)),
])
grade_logistica = {
    "modelo__C": [0.01, 0.1, 1.0, 10.0],   # força da regularização
    "modelo__class_weight": [None, "balanced"],
}
```

**Hiperparâmetros selecionados:** `C = 10.0`, `class_weight = "balanced"`.

O valor alto de `C` corresponde a regularização fraca. A seleção de `class_weight = "balanced"` era esperada: a classe positiva é minoritária e, sem reponderação, o modelo tenderia a maximizar acurácia prevendo sempre aprovação.

### 5.3 Modelo 2: Floresta Aleatória

**Justificativa da escolha.** Ensemble de árvores de decisão, escolhido deliberadamente para complementar as fragilidades do primeiro modelo:

1. Captura interações e não linearidades sem especificação prévia. A hipótese é plausível neste domínio: o efeito de estudar muito provavelmente depende de haver ou não reprovações anteriores, e um modelo aditivo não representa isso.
2. Corta por limiar, tratando os ordinais corretamente sem supor equidistância — exatamente a limitação do modelo 1.
3. É invariante a escala, dispensando normalização.
4. Fornece importância de atributos de forma nativa.

**Limitações assumidas.** Com 395 registros e 43 preditores, o risco de sobreajuste é concreto. Por isso `max_depth` e `min_samples_leaf` entraram na grade de busca, em vez de serem deixados nos valores padrão, que permitem árvores crescerem até folhas puras.

```python
floresta = RandomForestClassifier(random_state=42, n_jobs=-1)
grade_floresta = {
    "n_estimators":     [300],
    "max_depth":        [3, 5, 8, None],   # controle de sobreajuste
    "min_samples_leaf": [1, 5, 10],
    "class_weight":     [None, "balanced"],
}
```

**Hiperparâmetros selecionados:** `max_depth = 5`, `min_samples_leaf = 5`, `class_weight = "balanced"`, `n_estimators = 300`.

A busca escolheu árvores rasas e folhas com no mínimo cinco amostras — ou seja, a validação cruzada efetivamente penalizou a complexidade. É sinal de que o sinal disponível não sustenta um modelo elaborado.

### 5.4 Métrica de otimização

A busca de hiperparâmetros otimizou a **medida F da classe positiva**, não a acurácia.

A escolha decorre da assimetria de custos do problema. Um falso negativo é um aluno em risco que não recebe apoio; um falso positivo é um aluno que recebe acompanhamento sem precisar. Os dois erros não são equivalentes, e o segundo é claramente preferível. A acurácia os trata como idênticos e, com 67,1% de negativos, é maximizada por um modelo que ignora completamente a classe de interesse.

A revocação da classe positiva é, por isso, a métrica mais relevante para o problema, e é reportada em destaque.

---

## 6. Resultados

### 6.1 Desempenho comparado

Médias de 15 dobras externas, com desvio padrão entre parênteses.

|Modelo|Acurácia|Precisão|Revocação|Medida F|AUC|
|-|-:|-:|-:|-:|-:|
|Linha de base (trivial)|**0,671**|0,000|0,000|0,000|0,500|
|Regressão Logística|0,635 (0,049)|0,452 (0,063)|**0,526** (0,125)|0,483 (0,082)|0,674 (0,054)|
|Floresta Aleatória|0,675 (0,041)|0,509 (0,059)|0,505 (0,058)|**0,506** (0,053)|**0,697** (0,049)|

![Comparação de métricas entre os modelos](../assets/figuras/10_comparacao_metricas.png)

O resultado exige leitura cuidadosa, e é o achado principal desta etapa.

**Nenhum dos dois modelos supera a linha de base em acurácia.** A floresta aleatória obtém 0,675 contra 0,671 do classificador trivial — diferença de 0,4 ponto percentual, muito inferior ao desvio padrão de 0,041 entre dobras. A regressão logística fica **abaixo** da linha de base, com 0,635.

Seria possível relatar "acurácia de 67,5%" e passar a impressão de um modelo funcional. A comparação com o trivial mostra que esse número não representa aprendizado algum.

**Ao mesmo tempo, os modelos não são inúteis.** A linha de base tem revocação zero e AUC 0,500: não identifica nenhum aluno em risco e não ordena ninguém. Os modelos induzidos identificam cerca de metade dos alunos em risco e alcançam AUC entre 0,674 e 0,697 — capacidade de ordenação modesta, mas claramente acima do acaso.

A reconciliação entre as duas leituras está na métrica escolhida. Os modelos trocam acurácia por revocação: aceitam errar mais no total para acertar em uma classe que o trivial ignora inteiramente. Para o problema proposto, essa troca é desejável; para quem lê apenas a acurácia, parece deterioração.

![Curvas ROC dos modelos](../assets/figuras/11_curvas_roc.png)

*Nota sobre os dois procedimentos.* A tabela acima reporta médias de 15 dobras da validação aninhada. As curvas ROC e as matrizes de confusão das seções seguintes usam previsões fora da dobra de uma única passagem de 5 partições, por exigirem uma previsão por registro. Os valores de AUC diferem ligeiramente entre os dois procedimentos — 0,664 contra 0,674 na regressão logística — e a diferença dimensiona a instabilidade esperada em uma base deste tamanho.

### 6.2 Resultados obtidos com o Modelo 1 — Regressão Logística

Matriz de confusão sobre previsões fora da dobra, em cinco partições estratificadas:

||Previsto aprovado|Previsto reprovado|
|-|-:|-:|
|**Real aprovado**|182|83|
|**Real reprovado**|61|69|

- Revocação da classe de risco: **53,1%** — 69 de 130 alunos em risco identificados
- Precisão: 45,4% — entre os 152 alunos sinalizados, 69 de fato reprovaram
- **61 alunos em risco não foram identificados**

![Matrizes de confusão dos dois modelos](../assets/figuras/09_matrizes_confusao.png)

A leitura operacional é desconfortável. Se a escola usasse este modelo para alocar reforço, convocaria 152 alunos e deixaria de fora 61 que viriam a reprovar. Praticamente metade da população de interesse passaria despercebida.

### 6.3 Interpretação do Modelo 1

Coeficientes padronizados de maior magnitude. Valores positivos aumentam o risco estimado de reprovação.

|Atributo|Coeficiente|Leitura|
|-|-:|-|
|`failures`|+0,685|reprovações anteriores elevam o risco|
|`goout`|+0,570|sair mais com amigos eleva o risco|
|`age`|+0,421|idade mais alta eleva o risco|
|`schoolsup`|+0,375|**receber apoio da escola eleva o risco**|
|`famsup`|+0,309|**receber apoio da família eleva o risco**|
|`sex`|−0,305|ser do sexo masculino reduz o risco|
|`Mjob_teacher`|+0,265|mãe professora eleva o risco|
|`Walc`|−0,257|**mais álcool no fim de semana reduz o risco**|

Os dois primeiros coeficientes são coerentes e os de maior magnitude. Os demais exigem cautela, e três deles merecem comentário explícito.

**Os sinais de `schoolsup` e `famsup` estão invertidos em relação ao senso comum.** Receber apoio educacional aparece associado a maior risco. A explicação mais plausível não é que o apoio prejudique, e sim **causalidade reversa**: o apoio é oferecido aos alunos que já apresentam dificuldade. O modelo captura a associação e a apresenta como se fosse preditiva, sem distinguir causa de consequência. Este é um exemplo concreto do porquê de a Seção 4 excluir inferência causal do escopo.

**O coeficiente de `Walc` é implausível.** Maior consumo de álcool no fim de semana associado a menor risco de reprovação não tem explicação substantiva, e muito provavelmente reflete ruído amostral. Com 395 registros e 43 preditores, alguns coeficientes capturam padrões espúrios.

**`studytime` aparece apenas na décima posição**, com coeficiente negativo de magnitude modesta. O principal atributo de interesse do projeto — tempo de estudo — exerce influência menor que sair com amigos, idade e o próprio histórico de reprovações.

### 6.4 Resultados obtidos com o Modelo 2 — Floresta Aleatória

||Previsto aprovado|Previsto reprovado|
|-|-:|-:|
|**Real aprovado**|195|70|
|**Real reprovado**|61|69|

- Revocação da classe de risco: **53,1%** — idêntica à da regressão logística
- Precisão: 49,6% — superior à do modelo 1
- **61 alunos em risco não foram identificados**, exatamente o mesmo número

A coincidência é notável e informativa. Os dois modelos, com pressupostos estruturais distintos, identificam o mesmo número de alunos em risco. A floresta aleatória se distingue por produzir 13 falsos positivos a menos, o que explica sua precisão e acurácia superiores.

Que dois algoritmos tão diferentes convirjam no mesmo patamar sugere que o limite observado não decorre da escolha de modelo, e sim da informação disponível nos dados.

### 6.5 Interpretação do Modelo 2

Importância por permutação, medida como queda média na medida F ao embaralhar cada atributo. A permutação foi preferida à importância por impureza, que é enviesada a favor de atributos com muitas categorias.

|Atributo|Importância|Natureza|
|-|-:|-|
|`failures`|0,0806|histórico escolar|
|`goout`|0,0556|rotina social|
|`absences_log`|0,0536|comportamento escolar|
|`sex`|0,0235|demográfico|
|`Fedu`|0,0225|socioeconômico|
|`age`|0,0192|demográfico|
|`famsup`|0,0185|apoio|
|`Mjob_services`|0,0172|socioeconômico|

![Importância de atributos nos dois modelos](../assets/figuras/12_importancia_atributos.png)

**Os dois modelos concordam nos dois primeiros lugares:** reprovações anteriores e frequência de saídas. A convergência entre um modelo linear e um ensemble de árvores reforça que esses atributos carregam sinal real, e não artefato de uma formulação específica.

A importância de `failures` é aproximadamente **1,5 vez a do segundo colocado e 4,5 vezes a de `sex`**. O atributo dominante é histórico escolar, não rotina — o que responde diretamente à pergunta principal do projeto, e em sentido desfavorável à hipótese inicial.

**Sobre o risco de proxy socioeconômico**, levantado na Seção 1.5: `Fedu` e `Mjob_services` figuram entre os oito mais importantes, mas com magnitudes três a quatro vezes menores que a de `failures`. O modelo não se apoia predominantemente em condição socioeconômica — o que é um resultado tranquilizador, ainda que não elimine a preocupação, já que `failures` é ele próprio parcialmente determinado por fatores socioeconômicos anteriores.

**`studytime` não aparece entre os oito mais importantes.** O tempo de estudo declarado, atributo central da pergunta de pesquisa, exerce influência menor que a frequência de saídas com amigos.

---

## 7. Análise comparativa dos modelos

### 7.1 Forças e fragilidades de cada modelo

|Critério|Regressão Logística|Floresta Aleatória|
|-|-|-|
|Acurácia|0,635 — abaixo do trivial|0,675 — equivalente ao trivial|
|Revocação da classe de risco|0,526 — ligeiramente superior|0,505|
|Precisão|0,452|0,509 — superior|
|Medida F|0,483|0,506 — superior|
|AUC|0,674|0,697 — superior|
|Estabilidade entre dobras|desvio de 0,125 na revocação|desvio de 0,058 — mais estável|
|Interpretabilidade|coeficientes com sinal e magnitude|importância sem direção|
|Custo computacional|segundos|minutos|
|Pressupostos sobre ordinais|intervalos iguais, incorreto|corte por limiar, adequado|

**A floresta aleatória é superior na maioria dos critérios**, mas por margens que raramente excedem o desvio padrão entre dobras. A diferença de 0,023 na medida F, contra desvios de 0,082 e 0,053, não sustenta afirmação de superioridade estatística. O que se pode dizer com segurança é que a floresta é **mais estável**: o desvio da revocação é menos da metade do observado na regressão logística, o que importa em uma aplicação que distribuiria recursos reais.

A regressão logística tem a vantagem decisiva da **direção**. A importância por permutação informa que `goout` é relevante, mas não se sair mais eleva ou reduz o risco; o coeficiente informa ambos. Para discutir resultados com uma coordenação pedagógica, essa diferença é substantiva.

### 7.2 Em que situações cada modelo seria preferível

**A regressão logística seria preferível** em um cenário de implantação real, por três razões. A primeira é que a saída probabilística permite ordenar alunos por prioridade e ajustar o limiar conforme a capacidade de atendimento — uma escola com vinte vagas de reforço não precisa de uma classificação binária, e sim dos vinte alunos de maior risco estimado. A segunda é que um modelo cujos coeficientes podem ser auditados é defensável perante os professores e as famílias, o que a Seção 2 identificou como requisito do público-alvo. A terceira é que o custo de reajuste a cada semestre é desprezível.

**A floresta aleatória seria preferível** em um cenário de pesquisa exploratória, com mais dados e mais atributos. Sua vantagem em AUC e estabilidade tende a crescer com o volume, e sua capacidade de capturar interações se torna relevante quando há atributos suficientes para que interações existam. Com 395 registros, essa capacidade está subutilizada — o que é consistente com a busca de hiperparâmetros ter selecionado árvores rasas.

### 7.3 Por que os dois convergem

O fato mais informativo da comparação não é qual modelo vence, e sim que **os dois erram nos mesmos 61 alunos**.

Dois algoritmos com pressupostos estruturais opostos — um linear e aditivo, outro não paramétrico e capaz de interações — produzem exatamente a mesma revocação, de 53,1%. Se o limite decorresse da forma funcional, esperaríamos divergência: a floresta encontraria padrões que a regressão não representa. Não encontra.

A conclusão é que **o teto observado é da informação, não do método**. Os atributos disponíveis antes da primeira avaliação não contêm sinal suficiente para identificar mais do que cerca de metade dos alunos que virão a reprovar. Trocar de algoritmo não resolveria; seria necessário trocar de dados.

### 7.4 Experimentos complementares

A comparação entre modelos não responde a duas perguntas que o projeto deixou em aberto. Ambas foram testadas em `experimentos.py`, com a floresta aleatória mantida fixa — foi o modelo de melhor medida F — para que o efeito medido seja o da base, e não o do algoritmo.

|Configuração|n|Preditores|Positivos|Revocação|Medida F|AUC|
|-|-:|-:|-:|-:|-:|-:|
|Base completa|395|43|32,9%|0,505|0,506|0,697|
|Sem abandono|357|43|25,8%|0,455|**0,405**|0,666|
|Pareada, só Matemática|358|43|32,1%|0,504|**0,517**|0,699|
|Pareada + Língua Portuguesa|358|59|32,1%|0,496|0,495|0,694|

![Resultados dos experimentos complementares](../assets/figuras/13_experimentos.png)

### 7.5 Experimento A — sensibilidade à decisão sobre as notas zero

A Seção 4.3 registrou que manter ou remover os 38 registros com nota final zero altera a prevalência da classe positiva de 32,9% para 25,8%, e deixou a medição do efeito para a etapa de modelagem.

**Remover os registros de provável abandono piora o desempenho**, e de forma substancial: a medida F cai de 0,506 para 0,405, queda de 0,101 que se aproxima do desvio padrão de 0,099 entre dobras. A AUC cai de 0,697 para 0,666.

A explicação é coerente com a análise de importância da Seção 6.5. Os dois atributos de maior peso no modelo são `failures` e `absences_log`, e os alunos que abandonam tendem a apresentar valores altos em ambos. Eram, portanto, **os casos mais fáceis de identificar**. Removê-los deixa uma população mais difícil: alunos que frequentaram o ano letivo e ainda assim reprovaram.

A implicação prática é incômoda. O desempenho reportado na Seção 6 é, em parte, sustentado pela capacidade de identificar alunos que iriam abandonar — um fenômeno distinto daquele que o projeto se propôs a prever. Um sistema implantado herdaria essa ambiguidade: sinalizaria com mais confiança justamente os alunos cujo problema não é de desempenho.

Isso reforça a recomendação da Seção 9.4 de modelar abandono e desempenho como problemas separados.

### 7.6 Experimento B — o enriquecimento com a segunda fonte ajuda?

Esta é a pergunta que a arquitetura de duas fontes do projeto obriga a responder.

O desenho inclui um grupo de controle, sem o qual o teste não teria validade: compara-se a base pareada de 358 alunos **com e sem** os atributos de Língua Portuguesa. Sem esse controle, qualquer diferença em relação à base de 395 registros poderia decorrer apenas da mudança de amostra. O controle funcionou: a base pareada sem enriquecimento obtém medida F de 0,517, estatisticamente indistinguível dos 0,506 da base completa, confirmando que a redução de 395 para 358 registros não altera o resultado por si só.

As notas de Língua Portuguesa — `G1_por`, `G2_por` e `G3_por` — foram excluídas do enriquecimento. São avaliações do mesmo ano letivo e reintroduziriam vazamento por outra via. O enriquecimento acrescenta apenas atributos de rotina e contexto medidos na segunda disciplina: faltas, reprovações, apoio recebido e as respostas do questionário, elevando o número de preditores de 43 para 59.

**O enriquecimento não melhora a predição.** A medida F passa de 0,517 para 0,495, variação de −0,0225 — menor que o desvio padrão de 0,0868 entre dobras, e portanto indistinguível de ruído amostral. A revocação e a AUC acompanham, com variações igualmente dentro do erro.

Duas leituras são possíveis, e ambas merecem registro.

A leitura conservadora é que **não há efeito**: dezesseis atributos adicionais não carregam informação que os de Matemática já não contenham. Isso é plausível, já que boa parte do enriquecimento consiste em uma segunda medição das mesmas respostas de questionário — `studytime`, `goout`, `famrel` e similares descrevem o aluno, não a disciplina, e tendem a se repetir.

A leitura menos favorável é que o sinal da variação é **negativo em todas as três métricas**. Acrescentar dezesseis preditores sem sinal correspondente a uma base de 358 registros amplia o espaço de busca sem ampliar a informação, o que é o mecanismo clássico de degradação por dimensionalidade. A variação está dentro do erro e não permite afirmar degradação, mas a consistência do sinal desaconselha tratá-la como acaso puro.

**Consequência para o projeto.** O enriquecimento com a segunda fonte cumpre o requisito metodológico de integrar duas bases e demonstrou-se tecnicamente viável — a junção, os pareamentos ambíguos e a codificação funcionam. Mas não produz ganho preditivo mensurável. Reportar isso é preferível a selecionar a configuração de melhor resultado e apresentá-la como evidência do valor do enriquecimento, que seria exatamente a prática de seleção pós-hoc que a Seção 5.1 procurou evitar no ajuste de hiperparâmetros.

### 7.7 Experimento C — verificação de duas decisões de pré-processamento

A revisão final do trabalho identificou duas decisões tomadas na Seção 4 que foram justificadas por argumento e não por evidência, e cuja verificação havia sido prometida no texto e nunca realizada. Esta seção as testa. O código está em `consolidacao.py`.

Registrar isso explicitamente importa mais que o resultado: uma decisão de pré-processamento não verificada é uma suposição carregada por todo o restante do trabalho.

#### 7.7.1 Codificação dos atributos ordinais

A Seção 4.5 manteve os dez atributos ordinais como inteiros, justificando que "os modelos previstos são baseados em árvore, que cortam por limiar e não pressupõem equidistância". A justificativa tornou-se inválida quando a Seção 5.2 incluiu uma regressão logística, que é linear e depende exatamente do pressuposto de intervalos iguais entre os níveis — pressuposto que a própria Seção 4.5 havia registrado ser falso.

O teste expande os ordinais em variáveis indicadoras, de modo que cada nível receba seu próprio coeficiente, sem supor equidistância.

|Codificação dos ordinais|Preditores|Revocação|Medida F|AUC|
|-|:-:|-:|-:|-:|
|Como inteiro (adotada)|43|0,526|0,483|0,674|
|Como indicadores|81|0,495|0,466|0,633|

A decisão original se confirma, mas por uma razão diferente da alegada. Expandir os ordinais piora o modelo: a medida F cai 0,017 — dentro do desvio de 0,056 e portanto não conclusiva — mas a AUC cai 0,041, queda que se aproxima do desvio de 0,053 e é consistente em direção.

A explicação não é que o pressuposto de equidistância seja verdadeiro. É que o custo de acrescentar trinta e oito colunas a uma base de 395 registros supera o benefício de relaxá-lo. Com mais dados, a conclusão poderia se inverter.

#### 7.7.2 Versões do atributo de faltas

A Seção 4.4 criou três versões de `absences` — bruta, logarítmica e discretizada em faixas — e afirmou que a etapa de modelagem compararia as três. A modelagem usou apenas a logarítmica, sem comparação.

|Versão do atributo de faltas|Revocação|Medida F|AUC|
|-|-:|-:|-:|
|Faltas brutas|0,523|0,514|0,699|
|Faltas em log (adotada)|0,521|0,513|0,699|
|Faltas em faixas|0,515|0,507|0,693|

As três versões são equivalentes. A amplitude da medida F entre elas é de 0,0063, contra desvio típico de 0,0705 entre dobras — uma ordem de grandeza de diferença. A escolha foi irrelevante.

Este resultado exige uma correção ao texto da Seção 4.4, que apresentou a transformação logarítmica como ganho substantivo por reduzir a assimetria de 3,67 para 0,07. A melhora na estatística descritiva é real e não tem efeito algum sobre o modelo. A razão está registrada no próprio código desde a Sprint 4: a floresta aleatória é invariante a transformações monótonas, e o logaritmo é uma delas. A árvore corta no mesmo ponto, apenas com outro rótulo no limiar.

A lição é transferível: uma transformação que melhora visivelmente a distribuição de um atributo pode ser indiferente ao modelo, e confundir as duas coisas é um erro comum em pipelines de pré-processamento. O teste de valor de uma transformação é o desempenho, não o histograma.

#### 7.7.3 Consequência para o trabalho

Nenhuma das duas verificações alterou as conclusões do projeto: as decisões adotadas permanecem válidas, e os resultados das Seções 6 e 7 não mudam. O que muda é o estatuto das justificativas — de suposição plausível para afirmação verificada, em um caso, e de ganho alegado para irrelevância medida, no outro.

---

## 8. Resposta à pergunta orientada a dados

A pergunta formulada na Seção 1.3 tem duas partes, e ambas são respondidas abaixo com os resultados obtidos. A avaliação inclui o grau de confiança que cada resposta comporta.

> **Até que ponto hábitos de estudo e rotina de vida permitem identificar alunos em risco de reprovação antes da realização de qualquer avaliação do ano letivo, e essa capacidade preditiva se mantém quando se altera a disciplina avaliada?**

### 8.1 Primeira parte — até que ponto é possível identificar?

**Resposta: cerca de metade dos alunos em risco, com metade dos alertas sendo falsos.**

Quantificando: revocação de 53,1% e precisão de aproximadamente 50%, consistentes entre os dois algoritmos. Numa turma com a composição da base analisada, de cada 100 alunos que viriam a reprovar, 53 seriam sinalizados; e de cada 100 alunos sinalizados, cerca de 50 não reprovariam.

A resposta tem alto grau de confiança, por três razões convergentes:

1. Dois algoritmos com pressupostos estruturais opostos chegaram exatamente ao mesmo número de acertos na classe positiva, errando nos mesmos 61 alunos.
2. A estimativa vem de validação cruzada aninhada com 15 dobras externas, não de uma partição única.
3. A comparação com a linha de base trivial foi explícita, impedindo que um número aparentemente razoável fosse confundido com aprendizado.

### 8.2 Uma correção necessária à premissa da pergunta

A pergunta pressupõe que a capacidade preditiva, qualquer que seja, venha de hábitos de estudo e rotina. Os resultados não sustentam esse pressuposto.

|Atributo|Importância (floresta)|Natureza|
|-|-:|-|
|`failures`|0,0806|histórico escolar|
|`goout`|0,0556|rotina social|
|`absences_log`|0,0536|comportamento escolar|
|`studytime`|não figura entre os oito|hábito de estudo|

O atributo dominante é o número de reprovações anteriores, com importância 1,5 vez superior à do segundo colocado. O tempo semanal de estudo — o hábito de estudo por excelência, e o atributo que motivou a formulação original do projeto — não aparece entre os oito mais relevantes em nenhum dos dois modelos. Sua correlação com a nota final é de 0,098.

A formulação mais precisa da resposta é, portanto: **o pouco que se consegue prever vem principalmente de histórico escolar prévio, e não de rotina**. Entre os atributos de rotina, os que carregam algum sinal são a frequência de saídas com amigos e as faltas — nenhum dos dois é hábito de estudo no sentido pretendido.

Esse é um resultado contrário à hipótese inicial, e é a contribuição mais substantiva do trabalho.

### 8.3 Segunda parte — a capacidade se mantém entre disciplinas?

**Resposta: não.**

Três evidências independentes:

1. Um modelo treinado em Matemática e avaliado em Língua Portuguesa obteve coeficiente de determinação negativo — desempenho inferior ao de prever simplesmente a média.
2. 28,8% dos alunos presentes nas duas disciplinas obtêm resultados divergentes: aprovam em uma e reprovam na outra.
3. A divergência é assimétrica, concentrando-se em reprovação em Matemática com aprovação em Língua Portuguesa, e não o inverso.

A terceira evidência é a mais informativa. Se a divergência fosse simétrica, poderia ser atribuída a ruído de avaliação. Sendo assimétrica, indica dificuldade específica da disciplina.

A implicação conceitual é que **"aluno em risco" não é uma propriedade estável do indivíduo, e sim uma relação entre o aluno e a disciplina**. Um sistema de alerta precoce construído sobre esse pressuposto estaria modelando uma entidade que não existe da forma suposta.

### 8.4 Uma terceira resposta, não prevista na pergunta

O requisito de integrar duas fontes de dados gerou uma pergunta que a formulação inicial não antecipava: **o enriquecimento melhora a predição?**

**Resposta: não, e o sinal da variação é negativo em todas as métricas.**

Dezesseis atributos de rotina medidos em uma segunda disciplina, acrescentados aos 43 originais, produziram variação de −0,0225 na medida F — dentro do desvio de 0,0868 entre dobras, e portanto indistinguível de ruído. A explicação mais plausível é que boa parte do enriquecimento é uma segunda medição das mesmas respostas de questionário: `studytime`, `goout` e `famrel` descrevem o aluno, não a disciplina.

### 8.5 O que a pergunta não permite concluir

Três limites precisam ser explicitados, porque a formulação da pergunta os sugere sem autorizá-los.

- **Não se conclui que estudar não ajuda.** O trabalho mede associação em dados observacionais e transversais. A taxa de reprovação cai de 35% para 25% entre quem estuda menos de cinco horas semanais e quem estuda mais — o efeito agregado existe. O que se conclui é que o tempo de estudo declarado em questionário, medido em quatro faixas ordinais, não discrimina indivíduos com confiabilidade suficiente para alocar recursos.
- **Não se conclui que predição precoce seja impossível.** Conclui-se que é inviável com estes atributos. A Seção 9.4 discute quais dados mudariam essa avaliação.
- **Não se conclui nada sobre o Brasil.** São duas escolas portuguesas no ano letivo de 2005–2006.

---

## 9. Conclusão

### 9.1 Conhecimentos extraídos dos dados

O projeto percorreu o ciclo completo: definição do problema, integração de duas fontes, análise exploratória, pré-processamento, indução de dois modelos e três experimentos complementares. O que segue são os conhecimentos que os dados forneceram, em ordem de importância.

- **Primeiro: a capacidade preditiva da rotina é baixa, e o pouco que existe vem de histórico escolar.** Dois modelos de pressupostos opostos identificam 53,1% dos alunos em risco, errando nos mesmos 61 casos. O atributo dominante é o número de reprovações anteriores; `studytime` não figura entre os oito mais relevantes. A hipótese que motivou o projeto não se confirmou.
- **Segundo: a acurácia é uma métrica enganosa neste problema.** Nenhum dos modelos supera, em acurácia, um classificador que responde sempre "aprovado" — e a regressão logística fica abaixo dele. Sem a linha de base explícita, uma acurácia de 67,5% passaria por desempenho razoável. Este é o aprendizado metodológico mais transferível do trabalho.
- **Terceiro: as notas parciais dominam qualquer predição e não antecipam nada.** `G2` correlaciona 0,905 com a nota final. Incluí-las eleva o coeficiente de determinação de 0,137 para 0,864 — um salto que parece desempenho e é apenas nota prevendo nota, dentro do mesmo ano letivo. Boa parte da literatura de predição de desempenho escolar reporta métricas elevadas sob essa configuração.
- **Quarto: "aluno em risco" não é uma propriedade estável da pessoa.** 28,8% dos alunos aprovam em uma disciplina e reprovam na outra, com assimetria clara, e a transferência de modelo entre disciplinas produz coeficiente de determinação negativo.
- **Quinto: abandono e insucesso acadêmico são fenômenos distintos misturados sob o mesmo rótulo.** Os 38 alunos com nota final zero — 25 deles com nota positiva no segundo período — eram os casos mais fáceis de identificar, por apresentarem valores altos nos dois atributos de maior peso. Removê-los derruba a medida F de 0,506 para 0,405. Parte do desempenho reportado sustenta-se, portanto, na identificação de um fenômeno diferente daquele que o projeto se propôs a prever.
- **Sexto: o enriquecimento com a segunda fonte não agrega poder preditivo.** A integração é tecnicamente correta e os 358 pareamentos inequívocos são sólidos, mas dezesseis atributos adicionais produzem variação de −0,0225 na medida F, dentro do ruído amostral.

Sobre o risco ético levantado na Seção 1.5, o resultado é moderadamente tranquilizador. Atributos socioeconômicos como `Fedu` e `Mjob_services` aparecem na análise de importância, mas com magnitude três a quatro vezes inferior à de `failures`. O modelo não é predominantemente um classificador de origem social — ressalvado que `failures` é ele próprio parcialmente determinado por condições anteriores, de modo que a preocupação não se dissolve, apenas se desloca.

### 9.2 Avaliação crítica do sistema construído

**O que funciona.** Os modelos alcançam AUC entre 0,674 e 0,697, contra 0,500 do acaso. Como instrumento de ordenação por prioridade, e não de classificação binária, oferecem informação real: uma escola com vinte vagas de reforço faria melhor usando a lista ordenada pelo modelo do que sorteando. A regressão logística é preferível para esse uso, por produzir probabilidade e coeficientes auditáveis.

**O que não funciona.** Revocação de 53% significa que metade dos alunos em risco permanece invisível. Precisão de 50% significa que metade dos convocados não precisaria de reforço. Nenhum dos dois números é aceitável para uso operacional sem supervisão humana, e o sistema não deveria ser apresentado a uma escola como ferramenta de decisão autônoma.

**Casos de falha identificados.** A análise de coeficientes revelou três sinais invertidos ou implausíveis: `schoolsup` e `famsup` aparecem associados a maior risco, o que é causalidade reversa — o apoio vai para quem já tem dificuldade; e `Walc` aparece associado a menor risco, o que não tem explicação substantiva e reflete ruído. Com 395 registros e 43 preditores, alguns coeficientes capturam padrões espúrios, e um sistema implantado os propagaria.

**Duas decisões de pré-processamento revisadas.** A consolidação final identificou que a codificação dos ordinais e a escolha da versão do atributo de faltas haviam sido justificadas por argumento e não por evidência. Ambas foram testadas na Seção 7.7, e os resultados corrigem o texto original em dois pontos. Manter os ordinais como inteiros se confirma, mas porque trinta e oito colunas adicionais custam mais do que rendem em 395 registros, e não porque o pressuposto de equidistância seja válido. E a transformação logarítmica das faltas, apresentada como ganho substantivo por reduzir a assimetria de 3,67 para 0,07, não tem efeito algum sobre o desempenho — a floresta aleatória é invariante a transformações monótonas. Confundir melhora na distribuição com melhora no modelo é um erro comum, e o trabalho o cometeu antes de detectá-lo.

### 9.3 Limitações

|Limitação|Natureza|Efeito sobre as conclusões|
|-|-|-|
|395 registros para 43 preditores|amostra|a busca selecionou modelos simples; estimativas instáveis|
|Atributos autodeclarados em questionário|medida|viés de desejabilidade, sobretudo em álcool e tempo de estudo|
|`studytime` ordinal em quatro faixas|medida|parte da fraqueza pode ser da medida, não do fenômeno|
|Dados observacionais e transversais|desenho|impede qualquer afirmação causal|
|Alvo mistura abandono e insucesso|definição|infla as métricas reportadas na Seção 6|
|Duas escolas portuguesas, 2005–2006|contexto|sem base para extrapolação ao Brasil|
|Enriquecimento sem ganho|arquitetura|o requisito de duas fontes foi cumprido; o ganho prático, não|

A limitação mais consequente é a de medida. `studytime` em quatro faixas e autodeclarado é um instrumento grosseiro para o conceito central da pergunta de pesquisa, e não é possível separar, com estes dados, quanto da fraqueza observada vem do fenômeno e quanto vem do termômetro.

### 9.4 Trabalhos futuros

A direção mais promissora não é algorítmica. Como dois modelos de naturezas opostas convergem no mesmo patamar, trocar de método não deve produzir ganho relevante — o teto é da informação disponível. Quatro caminhos, em ordem de impacto esperado:

1. **Substituir autodeclaração por comportamento medido.** Registros de acesso a ambiente virtual, entrega de atividades e frequência automática trocariam o questionário por observação. A base OULAD, com 32.593 alunos e 10,6 milhões de registros de interação, permite esse desenho e foi considerada na definição do projeto.
2. **Introduzir dimensão temporal.** O trabalho trata o aluno como registro estático. A trajetória das primeiras semanas — evolução de faltas e entregas — provavelmente carrega mais sinal que o retrato inicial, e permanece anterior à primeira avaliação formal, preservando a restrição central do projeto.
3. **Separar os dois alvos.** Modelar abandono e insucesso acadêmico como problemas distintos, conforme indicado pelo Experimento A. É a mudança de menor custo e provavelmente a de melhor relação entre esforço e retorno.
4. **Reformular a tarefa como ordenação.** Dado que a AUC é consistentemente superior à medida F, o problema pode ser mais bem posto como ranqueamento de prioridade do que como classificação binária. Métricas como precisão nos k primeiros refletiriam melhor o uso pretendido — uma escola não precisa classificar todos os alunos, apenas identificar os vinte que receberão as vinte vagas disponíveis.

### 9.5 Consideração final

O trabalho entrega um resultado majoritariamente negativo: a pergunta inicial foi respondida, e a resposta é que hábitos de estudo e rotina, medidos como estão nesta base, não sustentam predição confiável de reprovação.

Um resultado negativo obtido com método defensável é preferível a um resultado positivo obtido por vazamento. O caminho para relatar 86% de desempenho estava disponível desde a primeira sprint, bastando manter `G1` e `G2` entre os preditores. A decisão de removê-las, quantificar o efeito e reportar os números menores é a principal contribuição metodológica do projeto e a que mais se aplica a trabalhos futuros, dentro e fora deste domínio.

---

# REFERÊNCIAS

**[1]** CORTEZ, Paulo. **Student Performance**. UCI Machine Learning Repository, 2008. Disponível em: https://doi.org/10.24432/C5TG7T. Acesso em: 21 out. 2026.

**[2]** CORTEZ, Paulo; SILVA, Alice Maria Gonçalves. Using data mining to predict secondary school student performance. In: PROCEEDINGS OF 5TH ANNUAL FUTURE BUSINESS TECHNOLOGY CONFERENCE, 2008, Porto. **Anais** [...]. Porto: EUROSIS, 2008.

**[3]** RUSSELL, Stuart J.; NORVIG, Peter. **Inteligência artificial**. Rio de Janeiro: Elsevier, c2013. 988 p. ISBN 9788535237016.

---

# APÊNDICES

## Código-fonte

Todo o código está em `src/`, com semente fixa e execução determinística. Os caminhos são resolvidos a partir da raiz do repositório, de modo que os scripts rodam de qualquer diretório.

|Arquivo|Sprint|Conteúdo|
|-|:-:|-|
|`src/analise_exploratoria.py`|2|carga, integração das duas fontes, análise exploratória|
|`src/preprocessamento.py`|3|tratamento, codificação, seleção, geração das bases|
|`src/modelagem.py`|4|indução e avaliação dos dois modelos|
|`src/experimentos.py`|4|sensibilidade e teste de enriquecimento|
|`src/consolidacao.py`|5|verificação de duas decisões de pré-processamento|

Ordem de execução e instruções em `README.md`.

## Artefatos gerados

|Diretório|Conteúdo|
|-|-|
|`dados/brutos/`|`student-mat.csv` e `student-por.csv`, originais do UCI 320|
|`dados/processados/`|bases de modelagem, com e sem os registros de provável abandono|
|`assets/figuras/`|treze figuras (.png)|
|`assets/tabelas/`|dezoito tabelas (.csv): estatísticas, métricas, matrizes de confusão, importâncias|

## Tabelas de resultados da modelagem

|Arquivo|Conteúdo|
|-|-|
|`11_metricas_modelos.csv`|métricas dos dois modelos e da linha de base, com desvios|
|`12_matriz_logistica.csv`|matriz de confusão da regressão logística|
|`12_matriz_aleatoria.csv`|matriz de confusão da floresta aleatória|
|`13_hiperparametros.csv`|hiperparâmetros selecionados pela busca|
|`14_importancia_floresta.csv`|importância por permutação, todos os atributos|
|`15_coeficientes_logistica.csv`|coeficientes padronizados, todos os atributos|
|`16_experimentos.csv`|sensibilidade e enriquecimento|
|`17_consolidacao.csv`|verificação das decisões de codificação e de outliers|

## Apresentação

Apresentação final e vídeo: a incluir conforme cronograma da disciplina.