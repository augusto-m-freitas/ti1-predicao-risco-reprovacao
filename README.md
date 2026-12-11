# Predição de Risco de Reprovação a partir de Hábitos de Estudo e Rotina

Este projeto desenvolve um **sistema inteligente de apoio à decisão pedagógica** voltado à identificação preventiva de estudantes do ensino secundário em risco de reprovação escolar. O produto consiste em uma pipeline completa de ciência de dados e aprendizado de máquina que processa registros socioeconômicos, histórico escolar prévio e hábitos de rotina observáveis no início do ano letivo — sem recorrer a notas parciais do período corrente — para gerar estimativas probabilísticas de risco, ordenação de prioridade para alocação de vagas em reforço escolar e métricas auditáveis de importância de atributos.

Construído em Python a partir das bases empíricas *Student Performance* (UCI Machine Learning Repository), o sistema integra dados de duas disciplinas (Matemática e Língua Portuguesa), aplica tratamento automatizado de dados anômalos e variáveis categóricas, induz modelos supervisionados de classificação (Regressão Logística e Floresta Aleatória) sob validação cruzada aninhada e disponibiliza artefatos analíticos, tabelas e relatórios técnicos reprodutíveis para coordenação pedagógica, docentes e gestores escolares.

---

## Integrantes

- Augusto Menezes Freitas (`augusto.freitas@sga.pucminas.br`)
- Augusto Vitelli Leão (`vitelliavl@gmail.com`)
- Gabriel Dias Martins de Oliveira Diniz (`1662180@pucminas.edu.br`)
- Lucca Morais Moreira (`lucca.morais@sga.pucminas.br`)
- Pedro Cordeiro Ventura (`1464564@pucminas.edu.br`)
- Pedro Henrique de Moura Resende (`1663245@pucminas.edu.br`)
- Victor Ayres Pacheco (`1688855@pucminas.edu.br`)

## Professor

- Prof. Gabriel Barbosa da Fonseca — Curso de Ciência de Dados, PUC Minas (Unidade Praça da Liberdade)

---

## Pergunta Principal e Resultado Central

**Pergunta principal:** até que ponto hábitos de estudo e rotina de vida permitem identificar alunos em risco de reprovação antes de qualquer avaliação do ano letivo, e essa capacidade preditiva se mantém quando muda a disciplina?

Nenhum dos dois modelos induzidos supera, em acurácia, um classificador trivial que responde sempre "aprovado":

| Modelo | Acurácia | Revocação | Medida F | AUC |
|---|---:|---:|---:|---:|
| Linha de base (trivial) | 0,671 | 0,000 | 0,000 | 0,500 |
| Regressão Logística | 0,635 | 0,526 | 0,483 | 0,674 |
| Floresta Aleatória | 0,675 | 0,505 | 0,506 | 0,697 |

Os modelos identificam cerca de metade dos alunos em risco (revocação de 53,1% nas previsões fora da dobra) e ordenam acima do acaso (AUC de 0,674 a 0,697), mas a troca é clara: ganham revocação ao custo de acurácia. Além disso, o sinal preditivo provém sobretudo do **histórico escolar prévio** (`failures`), e não dos hábitos de estudo declarados (`studytime`), e a capacidade preditiva não se transfere entre disciplinas. O limite observado decorre da informação disponível antes das avaliações, e não da escolha do algoritmo.

---

## Estrutura do Repositório

```text
dados/
  brutos/                   student-mat.csv, student-por.csv (UCI 320, originais)
  processados/              bases de modelagem geradas por src/preprocessamento.py
src/
  analise_exploratoria.py   carga, integração das fontes, EDA          (Sprint 2)
  preprocessamento.py         tratamento, codificação, seleção            (Sprint 3)
  modelagem.py                indução e avaliação dos dois modelos        (Sprint 4)
  experimentos.py             sensibilidade e teste de enriquecimento     (Sprint 4)
  consolidacao.py             verificação empírica de codificação/faltas  (Sprint 5)
assets/
  figuras/                  gráficos (.png)
  tabelas/                  métricas, matrizes de confusão, importâncias (.csv)
docs/
  report.md                 relatório técnico consolidado (Sprints 1 a 5)
  report.pdf                mesma documentação em PDF
help/                       materiais de apoio do template da disciplina
CITATION.cff                metadados de citação do repositório
README.md                   documentação geral e guia de execução
requirements.txt            dependências Python do projeto
```

---

## Instruções de Utilização

### Requisitos

- Python 3.10 ou superior
- Gerenciador de pacotes `pip`

### Instalação e Execução

1. **Clone o repositório e acesse a pasta raiz do projeto:**

   ```bash
   git clone [https://github.com/augusto-m-freitas/ti1-predicao-risco-reprovacao.git](https://github.com/augusto-m-freitas/ti1-predicao-risco-reprovacao.git)
   cd ti1-predicao-risco-reprovacao
   ```

2. **Instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Execute a pipeline completa na ordem das etapas:**

   ```bash
   python src/analise_exploratoria.py   # Etapa 1: EDA e integração       (~10 s)
   python src/preprocessamento.py       # Etapa 2: preparação das bases   (~10 s)
   python src/modelagem.py              # Etapa 3: treino e avaliação     (~7 min)
   python src/experimentos.py           # Etapa 4: sensibilidade/fontes   (~15 min)
   python src/consolidacao.py           # Etapa 5: verificação empírica   (~10 min)
   ```

Os scripts resolvem os caminhos automaticamente a partir da raiz do repositório e podem ser executados de qualquer diretório. Todos utilizam semente fixa (`42`) para reprodutibilidade determinística, gravando os gráficos em `assets/figuras/` e as tabelas em `assets/tabelas/`.

---

## Fonte dos Dados

CORTEZ, Paulo. **Student Performance**. UCI Machine Learning Repository, 2008. https://doi.org/10.24432/C5TG7T — licença CC BY 4.0.

Duas fontes: `student-mat.csv` (principal, 395 registros, Matemática) e `student-por.csv` (enriquecimento, 649 registros, Língua Portuguesa), unidas por treze atributos demográficos (resultando em 358 pareamentos inequívocos após o descarte de 24 ambíguos).

## Decisões Metodológicas

1. **`G1` e `G2` são excluídos dos preditores.** São notas do mesmo ano letivo e correlacionam 0,801 e 0,905 com o alvo. Incluí-las eleva o $R^2$ de 0,137 para 0,864 sem antecipar informação útil antes das avaliações.
2. **`provavel_abandono` também é excluído.** É derivado de `G3 == 0` e serve apenas para documentar a decisão de pré-processamento e viabilizar a análise de sensibilidade (Experimento A).
3. **Nenhum registro foi removido** no tratamento de outliers e de notas zero. Em um sistema voltado a identificar alunos em risco, os casos atípicos constituem a população de interesse.
4. **A normalização fica dentro do `Pipeline`,** ajustada por dobra na validação cruzada aninhada. Ajustá-la sobre a base inteira vazaria estatísticas do teste para o treino.
5. **No formato longo, use `GroupKFold` agrupando por `id_aluno`.** São 1.044 registros e 662 indivíduos: 358 alunos aparecem duas vezes, uma por disciplina. Nas bases de modelagem (só Matemática) isso não se aplica, pois cada registro é um aluno distinto.
6. **Decisões de codificação e transformação verificadas empiricamente.** Testes de consolidação (`src/consolidacao.py`) confirmaram que manter os 10 ordinais como inteiros supera sua expansão em indicadores na Regressão Logística (43 vs. 81 preditores, onde a dimensionalidade degrada a AUC) e que as versões de faltas (bruta, logarítmica e em faixas) são equivalentes na Floresta Aleatória.

---

## Histórico de Versões

- **1.0.0**
  - ADD: Verificação empírica de pré-processamento (`src/consolidacao.py` e `17_consolidacao.csv`), resposta consolidada à pergunta orientada a dados e finalização do relatório técnico (`docs/report.md` e `docs/report.pdf`).
- **0.2.1**
  - CHANGE: Reorganização da estrutura de diretórios (`assets/`, `dados/`, `docs/`, `src/`), inclusão de `CITATION.cff` e atualização da documentação.
- **0.2.0**
  - ADD: Experimentos complementares de sensibilidade sobre provável abandono e enriquecimento com a segunda fonte (`src/experimentos.py`).
- **0.1.0**
  - ADD: Indução, ajuste de hiperparâmetros e avaliação comparativa dos modelos inteligentes — Regressão Logística e Floresta Aleatória (`src/modelagem.py`).
- **0.0.2**
  - ADD: Pipeline de pré-processamento, codificação de variáveis e geração das bases de modelagem (`src/preprocessamento.py`).
- **0.0.1**
  - ADD: Carga, integração das fontes e análise exploratória dos dados (`src/analise_exploratoria.py`).