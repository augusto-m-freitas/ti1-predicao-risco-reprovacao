"""
Experimentos complementares — Sprint 4.

Duas perguntas que a comparação principal entre modelos não responde:

  A. A decisão da Sprint 3 sobre os registros com nota final zero altera
     o desempenho? (análise de sensibilidade)

  B. O enriquecimento com a segunda fonte melhora a predição?

A pergunta B é a que justifica a arquitetura de duas fontes adotada no
projeto. Se a resposta for negativa, isso é um resultado a reportar, não
um defeito a esconder.

Como executar:
    python experimentos.py        (rodar modelagem.py antes)
"""

import numpy as np
import pandas as pd

from analise_exploratoria import carregar, integrar, secao, OUT, PROC
from preprocessamento import BINARIOS, NOMINAIS
from modelagem import (
    EXCLUIR, SEMENTE, avaliar_aninhado, definir_modelos,
    figura_experimentos, preparar,
)

NOTA_MINIMA = 10

# Atributos que a segunda fonte acrescenta ao registro do aluno.
# As notas de Língua Portuguesa ficam de fora: são avaliações do mesmo ano
# letivo e reintroduziriam vazamento por outra via.
ENRIQUECIMENTO = [
    "traveltime", "studytime", "failures", "schoolsup", "famsup", "paid",
    "activities", "higher", "romantic", "famrel", "freetime", "goout",
    "Dalc", "Walc", "health", "absences",
]


def construir_enriquecida():
    """
    Monta a base pareada em duas versões, a partir dos 358 alunos com
    correspondência inequívoca entre as duas fontes:

      `principal`   apenas os atributos de Matemática
      `enriquecida` os mesmos atributos, mais os de Língua Portuguesa

    A versão `principal` é o controle do experimento. Sem ela, qualquer
    diferença observada poderia decorrer apenas da mudança de amostra —
    de 395 para 358 registros — e não do enriquecimento.
    """
    mat, por = carregar()
    largo, _ = integrar(mat, por)

    base = pd.DataFrame(index=largo.index)

    # atributos presentes na chave de junção: sem sufixo
    for col in ["school", "sex", "age", "address", "famsize", "Pstatus",
                "Medu", "Fedu", "nursery", "internet"]:
        base[col] = largo[col]
    for col in ["Mjob", "Fjob", "reason"]:
        base[col] = largo[col]

    # atributos específicos da disciplina principal
    for col in ENRIQUECIMENTO + ["guardian"]:
        base[col] = largo[f"{col}_mat"]

    base["reprovado"] = (largo["G3_mat"] < NOTA_MINIMA).astype(int)

    enriquecida = base.copy()
    for col in ENRIQUECIMENTO:
        enriquecida[f"{col}_por"] = largo[f"{col}_por"]

    def codificar(df):
        df = df.copy()
        for col, mapa in BINARIOS.items():
            for alvo in [col, f"{col}_por"]:
                if alvo in df.columns:
                    df[alvo] = df[alvo].map(mapa)
        df = pd.get_dummies(df, columns=NOMINAIS, dtype=int)
        for col in [c for c in df.columns if c.startswith("absences")]:
            df[col] = np.log1p(df[col])
        return df

    return codificar(base), codificar(enriquecida)


def rodar(nome, X, y, estimador, grade):
    print(f"\n--- {nome}  ({len(X)} registros, {X.shape[1]} preditores, "
          f"{100 * y.mean():.1f}% positivos)")
    r = avaliar_aninhado(nome, estimador, grade, X, y)
    return {
        "configuracao": nome,
        "n": len(X),
        "preditores": X.shape[1],
        "positivos_%": round(100 * y.mean(), 1),
        **{m: round(r[m].mean(), 4) for m in r.columns},
        **{f"{m}_dp": round(r[m].std(), 4) for m in r.columns},
    }


def main():
    # A floresta aleatória é usada em todos os experimentos: foi o modelo
    # de melhor medida F na comparação principal, e manter o algoritmo
    # fixo isola o efeito da base.
    _, floresta, grade = definir_modelos()[1]

    secao("A. SENSIBILIDADE À DECISÃO SOBRE OS REGISTROS COM NOTA ZERO")
    linhas = []
    X, y = preparar(f"{PROC}/base_modelagem_completa.csv")
    linhas.append(rodar("Base completa (395)", X, y, floresta, grade))
    X, y = preparar(f"{PROC}/base_modelagem_sem_abandono.csv")
    linhas.append(rodar("Sem abandono (357)", X, y, floresta, grade))

    secao("B. O ENRIQUECIMENTO COM A SEGUNDA FONTE AJUDA?")
    principal, enriquecida = construir_enriquecida()
    yp = principal.pop("reprovado")
    ye = enriquecida.pop("reprovado")
    linhas.append(rodar("Pareada, só Matemática (358)", principal, yp,
                        floresta, grade))
    linhas.append(rodar("Pareada + Português (358)", enriquecida, ye,
                        floresta, grade))

    exp = pd.DataFrame(linhas).set_index("configuracao")
    exp.to_csv(f"{OUT}/16_experimentos.csv")
    figura_experimentos(exp)

    secao("RESUMO DOS EXPERIMENTOS")
    print(exp[["n", "preditores", "positivos_%", "revocacao", "f1", "auc"]]
          .to_string())

    delta_f1 = exp.loc["Pareada + Português (358)", "f1"] - \
        exp.loc["Pareada, só Matemática (358)", "f1"]
    dp = exp.loc["Pareada + Português (358)", "f1_dp"]
    print(f"\nefeito do enriquecimento na medida F: {delta_f1:+.4f}")
    print(f"desvio padrão entre dobras:            {dp:.4f}")
    if abs(delta_f1) < dp:
        print("A diferença é MENOR que a variação entre dobras: o")
        print("enriquecimento não produz ganho distinguível de ruído amostral.")
    else:
        print("A diferença excede a variação entre dobras: há efeito")
        print("mensurável do enriquecimento, a ser discutido no relatório.")


if __name__ == "__main__":
    main()
