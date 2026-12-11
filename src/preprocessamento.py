"""
Pré-processamento — Student Performance (UCI 320)
Sprint 3 do projeto de predição de risco de reprovação.

Depende de analise_exploratoria.py, que fornece a carga e a integração
das fontes. Este script aplica apenas as transformações decididas a
partir dos achados da análise exploratória.

Como executar:
    python preprocessamento.py

Saídas:
    saidas/base_modelagem_completa.csv     todos os registros
    saidas/base_modelagem_sem_abandono.csv registros com nota final > 0
    saidas/10_*.csv                        tabelas de documentação
    figuras/07_*.png, 08_*.png             antes e depois
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from analise_exploratoria import (
    carregar, integrar, secao, limpar, rodape,
    FIG, OUT, PROC, NOTA_MINIMA, AZUL, AREIA, VERMELHO, CINZA, FUNDO,
)

# --- decisões tomadas na Sprint 2 -------------------------------------------

# Notas dos períodos anteriores: correlação de 0,905 e 0,801 com o alvo.
# São avaliações do MESMO ano letivo, não informação prévia.
VAZAMENTO = ["G1", "G2"]

# Binários de dois níveis -> 0/1
BINARIOS = {
    "school": {"GP": 0, "MS": 1},
    "sex": {"F": 0, "M": 1},
    "address": {"R": 0, "U": 1},
    "famsize": {"LE3": 0, "GT3": 1},
    "Pstatus": {"A": 0, "T": 1},
    "schoolsup": {"no": 0, "yes": 1},
    "famsup": {"no": 0, "yes": 1},
    "paid": {"no": 0, "yes": 1},
    "activities": {"no": 0, "yes": 1},
    "nursery": {"no": 0, "yes": 1},
    "higher": {"no": 0, "yes": 1},
    "internet": {"no": 0, "yes": 1},
    "romantic": {"no": 0, "yes": 1},
}

# Nominais com mais de dois níveis -> one-hot
NOMINAIS = ["Mjob", "Fjob", "reason", "guardian"]

# Ordinais: mantidos como inteiro. São categóricos com ordem, e os
# modelos baseados em árvore fazem cortes por limiar, sem pressupor
# que os intervalos entre níveis sejam iguais.
ORDINAIS = ["Medu", "Fedu", "traveltime", "studytime",
            "famrel", "freetime", "goout", "Dalc", "Walc", "health"]


# ---------------------------------------------------------------------------
# 1. VALORES AUSENTES
# ---------------------------------------------------------------------------
def tratar_ausentes(df, nome):
    secao(f"1. VALORES AUSENTES — {nome}")
    total = df.isna().sum().sum()
    print(f"valores ausentes: {total}")
    if total == 0:
        print("Nenhum tratamento necessário. A base é completa em todos os")
        print("atributos, em ambas as fontes. Imputação seria injustificada.")
    return df


# ---------------------------------------------------------------------------
# 2. REGISTROS ANÔMALOS: NOTA FINAL ZERO
# ---------------------------------------------------------------------------
def marcar_abandono(df, nome):
    """
    A Sprint 2 identificou um pico isolado em zero, separado da
    distribuição. Dos 38 casos em Matemática, 25 tinham nota positiva no
    segundo período, o que caracteriza abandono e não desempenho nulo.

    Opção adotada: NÃO remover silenciosamente. Marca-se o registro com
    um indicador e produzem-se duas bases, para que o efeito da decisão
    sobre os resultados seja mensurável em vez de presumido.
    """
    secao(f"2. REGISTROS COM NOTA FINAL ZERO — {nome}")
    df = df.copy()
    df["provavel_abandono"] = (df.G3 == 0).astype(int)

    n = int(df.provavel_abandono.sum())
    com_g2 = int(((df.G3 == 0) & (df.G2 > 0)).sum())
    print(f"registros com nota final zero: {n} ({100 * n / len(df):.1f}%)")
    print(f"destes, com nota positiva no 2.º período: {com_g2}")
    print(f"\ntaxa de reprovação com todos os registros: "
          f"{100 * (df.G3 < NOTA_MINIMA).mean():.1f}%")
    sem = df[df.G3 > 0]
    print(f"taxa de reprovação excluindo os zeros:     "
          f"{100 * (sem.G3 < NOTA_MINIMA).mean():.1f}%  (n={len(sem)})")
    print("\nA diferença é grande o bastante para que a escolha precise ser")
    print("reportada como decisão, e não absorvida silenciosamente.")
    return df


# ---------------------------------------------------------------------------
# 3. OUTLIERS
# ---------------------------------------------------------------------------
def tratar_outliers(df, nome):
    """
    Os outliers concentram-se em `absences`. NÃO são erros de registro:
    um aluno com 75 faltas é plausível e informativo justamente por isso.
    Remover eliminaria os alunos de maior risco — exatamente a população
    que o projeto pretende identificar.

    Opção adotada: preservar o valor original e acrescentar duas
    transformações, deixando a escolha para a etapa de modelagem.
    """
    secao(f"3. OUTLIERS — {nome}")
    df = df.copy()

    q1, q3 = df.absences.quantile([0.25, 0.75])
    limite = q3 + 1.5 * (q3 - q1)
    n_out = int((df.absences > limite).sum())
    print(f"absences: Q3={q3:.0f}, limite IQR={limite:.1f}, "
          f"acima do limite={n_out} ({100 * n_out / len(df):.1f}%), "
          f"máximo={df.absences.max()}")

    # log1p comprime a cauda sem descartar informação
    df["absences_log"] = np.log1p(df.absences)
    # faixas, para modelos que lidam melhor com categorias
    df["absences_faixa"] = pd.cut(
        df.absences, bins=[-1, 0, 4, 10, np.inf], labels=[0, 1, 2, 3]
    ).astype(int)

    print(f"assimetria antes: {df.absences.skew():.2f} | "
          f"depois do log1p: {df.absences_log.skew():.2f}")
    print("Nenhum registro removido.")
    return df


# ---------------------------------------------------------------------------
# 4. CODIFICAÇÃO DE VARIÁVEIS CATEGÓRICAS
# ---------------------------------------------------------------------------
def codificar(df, nome):
    secao(f"4. CODIFICAÇÃO DE CATEGÓRICAS — {nome}")
    df = df.copy()
    antes = df.shape[1]

    for col, mapa in BINARIOS.items():
        if col in df.columns:
            df[col] = df[col].map(mapa)
    print(f"binários convertidos para 0/1: {len(BINARIOS)} atributos")

    df = pd.get_dummies(df, columns=NOMINAIS, prefix=NOMINAIS,
                        drop_first=False, dtype=int)
    novas = df.shape[1] - antes + len(NOMINAIS)
    print(f"nominais expandidos por one-hot: {len(NOMINAIS)} atributos "
          f"-> {novas} colunas")
    print(f"ordinais mantidos como inteiro: {len(ORDINAIS)} atributos")
    print("\nOs ordinais não foram expandidos: possuem ordem natural, e os")
    print("modelos de árvore cortam por limiar sem assumir intervalos iguais.")
    print(f"colunas: {antes} -> {df.shape[1]}")
    return df


# ---------------------------------------------------------------------------
# 5. SELEÇÃO DE ATRIBUTOS E CRIAÇÃO DO ALVO
# ---------------------------------------------------------------------------
def selecionar(df, nome):
    secao(f"5. SELEÇÃO DE ATRIBUTOS — {nome}")
    df = df.copy()

    # alvo binário: a decisão pedagógica que o sistema apoia é binária
    df["reprovado"] = (df.G3 < NOTA_MINIMA).astype(int)
    print(f"alvo criado: reprovado = G3 < {NOTA_MINIMA} "
          f"({100 * df.reprovado.mean():.1f}% positivos)")

    df = df.drop(columns=[c for c in VAZAMENTO if c in df.columns])
    print(f"removidos por vazamento: {VAZAMENTO}")

    # Verificação de atributos quase constantes. Não são removidos
    # automaticamente: `higher` é desbalanceado (94,9% em uma categoria)
    # e, ainda assim, o de maior poder de separação na Sprint 2.
    quase_const = []
    for col in df.columns:
        if df[col].nunique() <= 10:
            freq = df[col].value_counts(normalize=True).iloc[0]
            if freq > 0.95:
                quase_const.append((col, round(100 * freq, 1)))
    print(f"\natributos com categoria dominante acima de 95%: "
          f"{quase_const if quase_const else 'nenhum'}")
    print("Desbalanceamento não implica inutilidade: `higher` tem 94,9% de")
    print("uma categoria e é o atributo de maior amplitude de reprovação.")
    print("Nenhum atributo foi removido apenas por frequência.")

    # Redundância entre pares correlacionados
    pares = [("Dalc", "Walc"), ("Medu", "Fedu")]
    print("\nredundância entre pares:")
    for a, b in pares:
        if a in df.columns and b in df.columns:
            print(f"  {a} x {b}: r = {df[a].corr(df[b]):.3f}")
    print("Correlação moderada, abaixo de 0,7. Ambos mantidos; a seleção")
    print("final fica a cargo da importância de atributos na Sprint 4.")
    return df


# ---------------------------------------------------------------------------
# 6. NORMALIZAÇÃO
# ---------------------------------------------------------------------------
def nota_sobre_normalizacao():
    secao("6. NORMALIZAÇÃO E PADRONIZAÇÃO")
    print("Não aplicada na base persistida, por decisão deliberada.")
    print()
    print("Escalonamento é propriedade do MODELO, não do dado. Árvores e")
    print("ensembles de árvore são invariantes a escala. Regressão")
    print("logística, SVM e KNN não são.")
    print()
    print("Além disso, ajustar o escalonador sobre a base inteira vazaria")
    print("estatísticas do conjunto de teste para o de treino. O lugar")
    print("correto é dentro de um Pipeline, ajustado por dobra:")
    print()
    print("    Pipeline([('escala', StandardScaler()),")
    print("              ('modelo', LogisticRegression())])")
    print()
    print("Aplicado assim na Sprint 4, apenas para os modelos que exigem.")


# ---------------------------------------------------------------------------
# 7. FIGURAS DE ANTES E DEPOIS
# ---------------------------------------------------------------------------
def figuras(bruto, tratado):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].hist(bruto.absences, bins=30, color=AZUL, edgecolor=FUNDO)
    axes[0].set_title(f"Antes — assimetria {bruto.absences.skew():.2f}")
    axes[0].set_xlabel("Faltas no ano")
    axes[1].hist(tratado.absences_log, bins=30, color=AREIA, edgecolor=FUNDO)
    axes[1].set_title(f"Depois do log1p — assimetria "
                      f"{tratado.absences_log.skew():.2f}")
    axes[1].set_xlabel("log(1 + faltas)")
    for ax in axes:
        ax.set_ylabel("Alunos")
        limpar(ax)
    fig.suptitle("Transformação logarítmica comprime a cauda sem descartar alunos",
                 fontsize=12.5, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.925, "Nenhum registro foi removido no tratamento de outliers",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320) · base de Matemática")
    fig.savefig(f"{FIG}/07_outliers_antes_depois.png")
    plt.close(fig)

    # efeito da decisão sobre os zeros
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    cenarios = ["Base completa\n(395 alunos)", "Sem prováveis abandonos\n(357 alunos)"]
    valores = [100 * (bruto.G3 < NOTA_MINIMA).mean(),
               100 * (bruto[bruto.G3 > 0].G3 < NOTA_MINIMA).mean()]
    barras = ax.bar(cenarios, valores, color=[VERMELHO, AZUL], width=0.5)
    for b, v in zip(barras, valores):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.1f}%",
                ha="center", fontsize=11, fontweight="bold")
    ax.set_ylabel("Taxa de reprovação")
    ax.set_ylim(0, 40)
    limpar(ax)
    fig.suptitle("A decisão sobre os zeros muda a prevalência da classe positiva",
                 fontsize=12.5, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.915, "Diferença de 7,1 pontos percentuais entre os dois cenários",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.89])
    rodape(fig, "Fonte: Student Performance (UCI 320) · base de Matemática")
    fig.savefig(f"{FIG}/08_efeito_abandono.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
def main():
    mat, por = carregar()
    _, longo = integrar(mat, por)

    bruto = mat.copy()
    df = tratar_ausentes(mat, "Matemática")
    df = marcar_abandono(df, "Matemática")
    df = tratar_outliers(df, "Matemática")
    df = codificar(df, "Matemática")
    df = selecionar(df, "Matemática")
    nota_sobre_normalizacao()

    figuras(bruto, df)

    df.to_csv(f"{PROC}/base_modelagem_completa.csv", index=False)
    df[df.provavel_abandono == 0].to_csv(
        f"{PROC}/base_modelagem_sem_abandono.csv", index=False)

    # registro das transformações, para o relatório
    registro = pd.DataFrame([
        ["Valores ausentes", "Nenhum tratamento", "Base completa, 0 ausentes"],
        ["Nota final zero", "Marcação com indicador", "38 marcados, 0 removidos"],
        ["Outliers em absences", "log1p e faixas", "0 removidos, 2 colunas criadas"],
        ["Binários", "Mapeamento 0/1", "13 atributos"],
        ["Nominais", "One-hot", "4 atributos expandidos"],
        ["Ordinais", "Mantidos como inteiro", "10 atributos"],
        ["G1 e G2", "Removidos", "Vazamento quantificado na Sprint 2"],
        ["Normalização", "Adiada para o Pipeline", "Depende do modelo"],
    ], columns=["Etapa", "Técnica aplicada", "Resultado"])
    registro.to_csv(f"{OUT}/10_registro_preprocessamento.csv", index=False)

    secao("CONCLUÍDO")
    print(f"base completa:        {df.shape[0]} x {df.shape[1]}")
    print(f"base sem abandono:    {(df.provavel_abandono == 0).sum()} x {df.shape[1]}")
    print(f"arquivos em {OUT}/ e figuras em {FIG}/")


if __name__ == "__main__":
    main()
