"""
Indução e avaliação de modelos — Student Performance (UCI 320)
Sprint 4 do projeto de predição de risco de reprovação.

Tarefa: classificação binária. `reprovado` = nota final < 10.

Dois algoritmos são induzidos e comparados, mais uma linha de base
trivial. A linha de base não é decorativa: com 32,9% de positivos, um
classificador que responde sempre "aprovado" acerta 67,1%. Qualquer
acurácia reportada precisa ser lida contra esse número.

Como executar:
    python modelagem.py

Depende de preprocessamento.py, que gera as bases em saidas/.

Saídas:
    saidas/11_*.csv ... 15_*.csv    métricas, matrizes, importâncias
    figuras/09_*.png ... 13_*.png   matrizes de confusão, ROC, importâncias
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, precision_score,
    recall_score, roc_auc_score, roc_curve,
)
from sklearn.model_selection import (
    GridSearchCV, RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from analise_exploratoria import (
    carregar, secao, limpar, rodape,
    FIG, OUT, PROC, NOTA_MINIMA, AZUL, AREIA, VERMELHO, CINZA, FUNDO,
)
SEMENTE = 42

# Nomes de arquivo sem acento: acentuação em nome de arquivo causa problemas
# ao transferir o repositório entre sistemas operacionais.
SLUG = {
    "Regressão Logística": "logistica",
    "Floresta Aleatória": "aleatoria",
}

# Colunas que NÃO podem entrar como preditores -------------------------------
#
# G3            : é o alvo, em escala contínua.
# reprovado     : é o alvo, binarizado.
# provavel_abandono : derivado de (G3 == 0). Usá-lo seria vazamento —
#                 o indicador foi criado na Sprint 3 para documentar uma
#                 decisão de pré-processamento, não para alimentar o modelo.
# absences,
# absences_faixa: versões redundantes de `absences_log`. Mantém-se apenas a
#                 transformada: a regressão logística se beneficia da cauda
#                 comprimida, e a floresta aleatória é invariante a
#                 transformações monótonas, de modo que a escolha não a afeta.
EXCLUIR = ["G3", "reprovado", "provavel_abandono", "absences", "absences_faixa"]


# ---------------------------------------------------------------------------
# DEFINIÇÃO DOS MODELOS
# ---------------------------------------------------------------------------
def definir_modelos():
    """
    Retorna (nome, estimador, grade de hiperparâmetros) para cada modelo.

    MODELO 1 — Regressão Logística
    Justificativa: é o classificador linear de referência para problemas
    binários com saída probabilística. Três razões para incluí-lo aqui:
      (a) os coeficientes são diretamente interpretáveis como log-odds, o
          que atende ao objetivo específico de identificar em que atributos
          o modelo se apoia;
      (b) produz probabilidade calibrável, útil para ordenar alunos por
          prioridade em vez de apenas rotulá-los;
      (c) é sensível à escala dos atributos, o que obriga ao uso de
          Pipeline com StandardScaler ajustado por dobra — exatamente o
          procedimento defendido na Sprint 3 para evitar vazamento.
    Limitação assumida: pressupõe relação linear entre os preditores e o
    log-odds, e trata os dez atributos ordinais como se tivessem intervalos
    iguais, o que a Sprint 3 registrou não ser verdade.

    MODELO 2 — Floresta Aleatória
    Justificativa: ensemble de árvores, escolhido por complementar as
    fragilidades do primeiro:
      (a) captura interações e não linearidades sem especificação prévia —
          plausível aqui, já que o efeito de estudar muito provavelmente
          depende de haver ou não reprovações anteriores;
      (b) corta por limiar, o que trata os ordinais corretamente sem supor
          equidistância;
      (c) é invariante a escala, dispensando normalização;
      (d) fornece importância de atributos nativa.
    Limitação assumida: com 395 registros e 42 preditores, há risco de
    sobreajuste; daí a profundidade máxima e o mínimo de amostras por folha
    entrarem na grade de busca.

    Em ambos, `class_weight` entra na grade porque a classe positiva
    (reprovado) é minoritária e é a de maior custo de erro.
    """
    logistica = Pipeline([
        ("escala", StandardScaler()),
        ("modelo", LogisticRegression(max_iter=2000, random_state=SEMENTE)),
    ])
    grade_logistica = {
        "modelo__C": [0.01, 0.1, 1.0, 10.0],
        "modelo__class_weight": [None, "balanced"],
    }

    floresta = RandomForestClassifier(random_state=SEMENTE, n_jobs=-1)
    grade_floresta = {
        "n_estimators": [300],
        "max_depth": [3, 5, 8, None],
        "min_samples_leaf": [1, 5, 10],
        "class_weight": [None, "balanced"],
    }

    return [
        ("Regressão Logística", logistica, grade_logistica),
        ("Floresta Aleatória", floresta, grade_floresta),
    ]


# ---------------------------------------------------------------------------
# AVALIAÇÃO POR VALIDAÇÃO CRUZADA ANINHADA
# ---------------------------------------------------------------------------
def avaliar_aninhado(nome, estimador, grade, X, y, repeticoes=3):
    """
    Validação cruzada aninhada.

    O laço externo estima o desempenho; o interno ajusta os
    hiperparâmetros. A separação importa: ajustar hiperparâmetros e
    reportar o melhor resultado da mesma busca superestima o desempenho,
    porque a escolha do parâmetro já viu os dados de teste. É a mesma
    classe de erro do vazamento por G1 e G2, em outra etapa do processo.

    Externo: 5 dobras estratificadas, repetidas 3 vezes (15 ajustes).
    A repetição existe porque, com 395 registros, uma única partição
    produz estimativas instáveis.
    """
    externo = RepeatedStratifiedKFold(
        n_splits=5, n_repeats=repeticoes, random_state=SEMENTE)
    interno = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEMENTE)

    linhas = []
    for treino, teste in externo.split(X, y):
        busca = GridSearchCV(estimador, grade, scoring="f1",
                             cv=interno, n_jobs=-1)
        busca.fit(X.iloc[treino], y.iloc[treino])
        pred = busca.predict(X.iloc[teste])
        prob = busca.predict_proba(X.iloc[teste])[:, 1]
        linhas.append({
            "acuracia": accuracy_score(y.iloc[teste], pred),
            "precisao": precision_score(y.iloc[teste], pred, zero_division=0),
            "revocacao": recall_score(y.iloc[teste], pred, zero_division=0),
            "f1": f1_score(y.iloc[teste], pred, zero_division=0),
            "auc": roc_auc_score(y.iloc[teste], prob),
        })

    r = pd.DataFrame(linhas)
    print(f"\n{nome}")
    for col in r.columns:
        print(f"  {col:10s} {r[col].mean():.3f} (± {r[col].std():.3f})")
    return r


def avaliar_baseline(X, y):
    """Classificador trivial: responde sempre a classe majoritária."""
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEMENTE)
    linhas = []
    for treino, teste in cv.split(X, y):
        d = DummyClassifier(strategy="most_frequent").fit(
            X.iloc[treino], y.iloc[treino])
        pred = d.predict(X.iloc[teste])
        linhas.append({
            "acuracia": accuracy_score(y.iloc[teste], pred),
            "precisao": precision_score(y.iloc[teste], pred, zero_division=0),
            "revocacao": recall_score(y.iloc[teste], pred, zero_division=0),
            "f1": f1_score(y.iloc[teste], pred, zero_division=0),
            "auc": 0.5,
        })
    r = pd.DataFrame(linhas)
    print("\nLinha de base (classe majoritária)")
    for col in r.columns:
        print(f"  {col:10s} {r[col].mean():.3f}")
    return r


# ---------------------------------------------------------------------------
# PREDIÇÕES FORA DA DOBRA, PARA A MATRIZ DE CONFUSÃO
# ---------------------------------------------------------------------------
def predicoes_fora_dobra(estimador, grade, X, y):
    """Ajusta os hiperparâmetros por dobra e devolve previsões e melhores
    parâmetros do ajuste sobre o conjunto completo (para documentação)."""
    interno = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEMENTE)
    busca = GridSearchCV(estimador, grade, scoring="f1", cv=interno, n_jobs=-1)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMENTE)
    pred = cross_val_predict(busca, X, y, cv=cv)
    prob = cross_val_predict(busca, X, y, cv=cv, method="predict_proba")[:, 1]
    busca.fit(X, y)
    return pred, prob, busca.best_params_, busca.best_estimator_


# ---------------------------------------------------------------------------
# FIGURAS
# ---------------------------------------------------------------------------
def figura_matrizes(resultados, y):
    fig, axes = plt.subplots(1, len(resultados), figsize=(5 * len(resultados), 4.4))
    for ax, (nome, pred, _) in zip(np.atleast_1d(axes), resultados):
        mc = confusion_matrix(y, pred)
        ax.imshow(mc, cmap="Blues", alpha=0.75)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, mc[i, j], ha="center", va="center",
                        fontsize=16, fontweight="bold",
                        color="white" if mc[i, j] > mc.max() / 2 else "#1A1A1A")
        rev = mc[1, 1] / (mc[1, 0] + mc[1, 1])
        ax.set_title(f"{nome}\nrevocação da classe de risco: {rev:.0%}")
        ax.set_xticks([0, 1], ["prev. aprovado", "prev. reprovado"])
        ax.set_yticks([0, 1], ["real aprovado", "real reprovado"])
        ax.grid(False)
        for lado in ax.spines.values():
            lado.set_visible(False)
    fig.suptitle("Os dois modelos deixam passar a maioria dos alunos em risco",
                 fontsize=13, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.925, "Previsões fora da dobra, 5 partições estratificadas · "
                           "base de Matemática, 395 alunos",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/09_matrizes_confusao.png")
    plt.close(fig)


def figura_metricas(tabela):
    metricas = ["acuracia", "precisao", "revocacao", "f1"]
    rotulos = ["Acurácia", "Precisão", "Revocação", "Medida F"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    largura = 0.26
    pos = np.arange(len(metricas))
    cores = [CINZA, AREIA, AZUL]
    for i, (nome, linha) in enumerate(tabela.iterrows()):
        vals = [linha[m] for m in metricas]
        erros = [linha[f"{m}_dp"] for m in metricas]
        ax.bar(pos + i * largura, vals, largura, label=nome, color=cores[i],
               yerr=erros, capsize=3, error_kw={"lw": 1, "ecolor": "#555"})
    ax.set_xticks(pos + largura, rotulos)
    ax.set_ylabel("Valor médio")
    ax.set_ylim(0, 1)
    ax.legend(fontsize=9, loc="upper right")
    limpar(ax)
    fig.suptitle("A acurácia esconde o que importa: os modelos mal superam o trivial",
                 fontsize=12.5, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.915, "Médias de 15 dobras externas, com desvio padrão · "
                           "a linha de base responde sempre \"aprovado\"",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.89])
    rodape(fig, "Fonte: Student Performance (UCI 320) · validação cruzada aninhada")
    fig.savefig(f"{FIG}/10_comparacao_metricas.png")
    plt.close(fig)


def figura_roc(resultados, y):
    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    cores = [AREIA, AZUL]
    for (nome, _, prob), cor in zip(resultados, cores):
        fpr, tpr, _ = roc_curve(y, prob)
        ax.plot(fpr, tpr, color=cor, lw=2,
                label=f"{nome} (AUC = {roc_auc_score(y, prob):.3f})")
    ax.plot([0, 1], [0, 1], color=CINZA, ls=(0, (4, 3)), lw=1.2,
            label="Classificação aleatória (AUC = 0,500)")
    ax.set_xlabel("Taxa de falsos positivos")
    ax.set_ylabel("Taxa de verdadeiros positivos")
    ax.legend(fontsize=8.5, loc="lower right")
    limpar(ax)
    ax.xaxis.grid(True)
    fig.suptitle("Capacidade de ordenação modesta, porém acima do acaso",
                 fontsize=12.5, fontweight="bold", x=0.012, ha="left", y=0.98)
    fig.text(0.012, 0.925, "Curva ROC sobre previsões fora da dobra",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/11_curvas_roc.png")
    plt.close(fig)


def figura_importancias(imp_rf, coef_lr):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))

    d = imp_rf.head(12).sort_values("importancia")
    axes[0].barh(d.atributo, d.importancia, color=AZUL, height=0.65)
    axes[0].set_title("Floresta Aleatória — importância por permutação")
    axes[0].set_xlabel("Queda média na medida F ao embaralhar o atributo")

    c = coef_lr.head(12).sort_values("coeficiente")
    cores = [VERMELHO if v > 0 else AZUL for v in c.coeficiente]
    axes[1].barh(c.atributo, c.coeficiente, color=cores, height=0.65)
    axes[1].axvline(0, color="#1A1A1A", lw=1)
    axes[1].set_title("Regressão Logística — coeficientes padronizados")
    axes[1].set_xlabel("Vermelho: aumenta o risco · Azul: reduz o risco")

    for ax in axes:
        ax.set_ylabel("")
        limpar(ax, eixo_y=False)
        ax.xaxis.grid(True)
    fig.suptitle("Os dois modelos concordam: histórico pesa mais que rotina",
                 fontsize=13, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.93, "Doze atributos mais relevantes em cada modelo, "
                          "ajustados sobre a base completa",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.91])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/12_importancia_atributos.png")
    plt.close(fig)


def figura_experimentos(exp):
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    pos = np.arange(len(exp))
    ax.bar(pos - 0.2, exp["f1"], 0.38, label="Medida F", color=AZUL,
           yerr=exp["f1_dp"], capsize=3, error_kw={"lw": 1, "ecolor": "#555"})
    ax.bar(pos + 0.2, exp["revocacao"], 0.38, label="Revocação", color=AREIA,
           yerr=exp["revocacao_dp"], capsize=3, error_kw={"lw": 1, "ecolor": "#555"})
    ax.set_xticks(pos, exp.index, fontsize=8.5)
    ax.set_ylabel("Valor médio")
    ax.set_ylim(0, 0.85)
    ax.legend(fontsize=9)
    limpar(ax)
    fig.suptitle("O enriquecimento com a segunda fonte não melhora a predição",
                 fontsize=12.5, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.915, "Floresta Aleatória em quatro configurações de base · "
                           "barras de erro: desvio padrão entre as 15 dobras",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.89])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/13_experimentos.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
def preparar(caminho):
    df = pd.read_csv(caminho)
    X = df.drop(columns=[c for c in EXCLUIR if c in df.columns])
    y = df["reprovado"]
    return X, y


def main():
    secao("1. CONJUNTO DE MODELAGEM")
    X, y = preparar(f"{PROC}/base_modelagem_completa.csv")
    print(f"registros: {len(X)} | preditores: {X.shape[1]}")
    print(f"classe positiva (reprovado): {100 * y.mean():.1f}%")
    print(f"excluídos dos preditores: {EXCLUIR}")
    print("\n`provavel_abandono` é excluído por ser derivado de (G3 == 0):")
    print("usá-lo como preditor seria vazamento do alvo.")

    secao("2. PARTICIONAMENTO")
    print("Validação cruzada aninhada, sem partição única de treino e teste.")
    print("Com 395 registros, uma divisão 80/20 deixaria 79 casos de teste e")
    print("cerca de 26 positivos — insuficiente para estimativa estável.")
    print()
    print("  externo: 5 dobras estratificadas x 3 repetições = 15 ajustes")
    print("  interno: 3 dobras estratificadas, para os hiperparâmetros")
    print()
    print("Não é necessário agrupar por aluno nesta base: cada registro")
    print("corresponde a um aluno distinto em Matemática. O agrupamento por")
    print("`id_aluno` continua obrigatório caso se use o formato longo.")

    secao("3. DESEMPENHO")
    base = avaliar_baseline(X, y)
    modelos = definir_modelos()
    scores = {"Linha de base": base}
    for nome, est, grade in modelos:
        scores[nome] = avaliar_aninhado(nome, est, grade, X, y)

    tabela = pd.DataFrame({
        nome: {
            **{m: r[m].mean() for m in r.columns},
            **{f"{m}_dp": r[m].std() for m in r.columns},
        } for nome, r in scores.items()
    }).T
    tabela.round(4).to_csv(f"{OUT}/11_metricas_modelos.csv")

    secao("4. MATRIZES DE CONFUSÃO E INTERPRETAÇÃO")
    resultados, parametros = [], {}
    ajustados = {}
    for nome, est, grade in modelos:
        pred, prob, melhores, ajustado = predicoes_fora_dobra(est, grade, X, y)
        resultados.append((nome, pred, prob))
        parametros[nome] = melhores
        ajustados[nome] = ajustado
        mc = confusion_matrix(y, pred)
        vn, fp, fn, vp = mc.ravel()
        print(f"\n{nome}  —  melhores parâmetros: {melhores}")
        print(f"  verdadeiros negativos {vn:3d} | falsos positivos    {fp:3d}")
        print(f"  falsos negativos      {fn:3d} | verdadeiros positivos {vp:3d}")
        print(f"  revocação da classe de risco: {vp / (vp + fn):.1%}  "
              f"({fn} alunos em risco não identificados)")
        pd.DataFrame(mc, index=["real_aprovado", "real_reprovado"],
                     columns=["prev_aprovado", "prev_reprovado"]).to_csv(
            f"{OUT}/12_matriz_{SLUG[nome]}.csv")

    pd.Series({k: str(v) for k, v in parametros.items()}).to_csv(
        f"{OUT}/13_hiperparametros.csv", header=["melhores_parametros"])

    # importância por permutação (floresta) e coeficientes (logística)
    rf = ajustados["Floresta Aleatória"]
    perm = permutation_importance(rf, X, y, n_repeats=20,
                                  random_state=SEMENTE, scoring="f1", n_jobs=-1)
    imp_rf = (pd.DataFrame({"atributo": X.columns,
                            "importancia": perm.importances_mean})
              .sort_values("importancia", ascending=False)
              .reset_index(drop=True))
    imp_rf.round(5).to_csv(f"{OUT}/14_importancia_floresta.csv", index=False)
    print("\nFloresta — 8 atributos mais importantes (permutação):")
    print(imp_rf.head(8).to_string(index=False))

    lr = ajustados["Regressão Logística"]
    coef_lr = (pd.DataFrame({"atributo": X.columns,
                             "coeficiente": lr.named_steps["modelo"].coef_[0]})
               .assign(abs=lambda d: d.coeficiente.abs())
               .sort_values("abs", ascending=False)
               .drop(columns="abs").reset_index(drop=True))
    coef_lr.round(4).to_csv(f"{OUT}/15_coeficientes_logistica.csv", index=False)
    print("\nLogística — 8 coeficientes de maior magnitude:")
    print(coef_lr.head(8).to_string(index=False))

    figura_matrizes(resultados, y)
    figura_metricas(tabela)
    figura_roc(resultados, y)
    figura_importancias(imp_rf, coef_lr)

    secao("CONCLUÍDO — modelagem principal")
    print(tabela[["acuracia", "precisao", "revocacao", "f1", "auc"]]
          .round(3).to_string())
    return tabela


if __name__ == "__main__":
    main()
