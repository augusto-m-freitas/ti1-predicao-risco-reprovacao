"""
Consolidação — Sprint 5.

A revisão final do relatório localizou duas decisões de pré-processamento
que foram justificadas por suposição e nunca verificadas empiricamente.
Em vez de corrigir apenas a redação, este script as testa.

  PONTA SOLTA 1 — codificação dos ordinais
    A Seção 4.5 manteve os dez atributos ordinais como inteiros,
    justificando que "os modelos previstos são baseados em árvore, que
    cortam por limiar". A justificativa ficou incorreta quando a Sprint 4
    incluiu uma regressão logística, que é linear e pressupõe intervalos
    iguais entre os níveis. O texto previa reavaliação nesse caso; ela não
    havia sido feita.

  PONTA SOLTA 2 — versões do atributo de faltas
    A Seção 4.4 criou três versões de `absences` — bruta, logarítmica e
    discretizada — afirmando que a Sprint 4 compararia as três. A
    modelagem usou apenas a logarítmica, sem comparação.

Ambas são testadas abaixo. Resultados negativos são reportados como tais.

Como executar:
    python src/consolidacao.py
"""

import numpy as np
import pandas as pd

from analise_exploratoria import secao, OUT, PROC
from modelagem import (
    EXCLUIR, SEMENTE, avaliar_aninhado, definir_modelos, preparar,
)

ORDINAIS = ["Medu", "Fedu", "traveltime", "studytime",
            "famrel", "freetime", "goout", "Dalc", "Walc", "health"]


def resumo(nome, r, X, y):
    return {
        "configuracao": nome,
        "preditores": X.shape[1],
        **{m: round(r[m].mean(), 4) for m in ["revocacao", "f1", "auc"]},
        **{f"{m}_dp": round(r[m].std(), 4) for m in ["revocacao", "f1", "auc"]},
    }


# ---------------------------------------------------------------------------
# PONTA SOLTA 1 — ordinais como inteiro ou como indicadores
# ---------------------------------------------------------------------------
def testar_ordinais():
    secao("PONTA SOLTA 1 — CODIFICAÇÃO DOS ORDINAIS NA REGRESSÃO LOGÍSTICA")
    print("A Seção 4.5 manteve os ordinais como inteiro, justificando pela")
    print("natureza dos modelos de árvore. A regressão logística é linear e")
    print("pressupõe intervalos iguais entre os níveis — pressuposto que a")
    print("própria Seção 4.5 registrou ser falso. Teste abaixo.\n")

    nome_lr, logistica, grade = definir_modelos()[0]
    X, y = preparar(f"{PROC}/base_modelagem_completa.csv")

    linhas = []
    r = avaliar_aninhado("Ordinais como inteiro", logistica, grade, X, y)
    linhas.append(resumo("Ordinais como inteiro", r, X, y))

    # mesma base, com os ordinais expandidos em indicadores: cada nível
    # ganha seu próprio coeficiente, sem supor equidistância
    Xd = pd.get_dummies(X, columns=[c for c in ORDINAIS if c in X.columns],
                        dtype=int)
    r = avaliar_aninhado("Ordinais como indicadores", logistica, grade, Xd, y)
    linhas.append(resumo("Ordinais como indicadores", r, Xd, y))

    return pd.DataFrame(linhas)


# ---------------------------------------------------------------------------
# PONTA SOLTA 2 — três versões do atributo de faltas
# ---------------------------------------------------------------------------
def testar_absences():
    secao("PONTA SOLTA 2 — VERSÕES DO ATRIBUTO DE FALTAS")
    print("A Seção 4.4 criou três versões de `absences` e afirmou que a")
    print("modelagem compararia as três. Isso não foi feito. Teste abaixo,")
    print("com a floresta aleatória — o modelo de melhor medida F.\n")

    _, floresta, grade = definir_modelos()[1]
    base = pd.read_csv(f"{PROC}/base_modelagem_completa.csv")
    y = base["reprovado"]

    # tudo exceto o alvo, o vazamento e as três versões de faltas
    comuns = [c for c in base.columns
              if c not in EXCLUIR + ["absences", "absences_log",
                                     "absences_faixa"]]

    linhas = []
    for rotulo, col in [("Faltas brutas", "absences"),
                        ("Faltas em log", "absences_log"),
                        ("Faltas em faixas", "absences_faixa")]:
        X = base[comuns + [col]]
        r = avaliar_aninhado(rotulo, floresta, grade, X, y)
        linhas.append(resumo(rotulo, r, X, y))

    return pd.DataFrame(linhas)


def main():
    ordinais = testar_ordinais()
    faltas = testar_absences()

    secao("RESUMO DA CONSOLIDAÇÃO")
    print("Regressão logística — codificação dos ordinais:")
    print(ordinais.set_index("configuracao")[
        ["preditores", "revocacao", "f1", "auc"]].to_string())
    d = (ordinais.iloc[1]["f1"] - ordinais.iloc[0]["f1"])
    print(f"\n  efeito de expandir os ordinais na medida F: {d:+.4f}")
    print(f"  desvio padrão entre dobras:                 "
          f"{ordinais.iloc[1]['f1_dp']:.4f}")

    print("\nFloresta aleatória — versões do atributo de faltas:")
    print(faltas.set_index("configuracao")[
        ["revocacao", "f1", "auc"]].to_string())
    amplitude = faltas["f1"].max() - faltas["f1"].min()
    print(f"\n  amplitude da medida F entre as três versões: {amplitude:.4f}")
    print(f"  desvio padrão típico entre dobras:           "
          f"{faltas['f1_dp'].mean():.4f}")

    tudo = pd.concat([
        ordinais.assign(experimento="codificação dos ordinais"),
        faltas.assign(experimento="versões do atributo de faltas"),
    ])
    tudo.to_csv(f"{OUT}/17_consolidacao.csv", index=False)
    print(f"\ntabela em {OUT}/17_consolidacao.csv")


if __name__ == "__main__":
    main()
