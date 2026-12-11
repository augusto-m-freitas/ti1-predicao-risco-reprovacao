"""
Análise Exploratória de Dados — Student Performance (UCI 320)
Projeto: predição de risco de reprovação a partir de rotina e hábitos de estudo

Como executar:
    pip install pandas numpy matplotlib seaborn
    python analise_exploratoria.py

Entradas esperadas no mesmo diretório:
    student-mat.csv   (fonte principal — Matemática)
    student-por.csv   (fonte de enriquecimento — Língua Portuguesa)

Saídas:
    figuras/*.png          gráficos
    saidas/*.csv           tabelas para colar no relatório
"""

import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # permite rodar sem interface gráfica
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")

# --- identidade visual das figuras ------------------------------------------
AZUL = "#2E5C8A"      # cor primária
AREIA = "#C9A227"     # destaque secundário
VERMELHO = "#B3412C"  # alertas e linhas de corte
CINZA = "#6B6B6B"
FUNDO = "#FBFAF7"

sns.set_theme(style="white")
plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "figure.facecolor": FUNDO,
    "axes.facecolor": FUNDO,
    "savefig.facecolor": FUNDO,
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": "#1A1A1A",
    "axes.titlelocation": "left",
    "axes.titlepad": 10,
    "axes.labelsize": 9,
    "axes.labelcolor": CINZA,
    "axes.edgecolor": "#D8D4CC",
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#E6E2DA",
    "grid.linewidth": 0.7,
    "xtick.color": CINZA,
    "ytick.color": CINZA,
    "legend.frameon": False,
})


def limpar(ax, eixo_y=True):
    """Remove bordas supérfluas e a grade vertical."""
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)
    ax.xaxis.grid(False)
    if eixo_y:
        ax.yaxis.grid(True)


def rodape(fig, texto):
    fig.text(0.01, 0.01, texto, fontsize=7.5, color=CINZA, ha="left")

# Caminhos resolvidos a partir da raiz do repositório, e não do diretório
# de trabalho: os scripts rodam de qualquer lugar.
RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados" / "brutos"
PROC = RAIZ / "dados" / "processados"
FIG = RAIZ / "resultados" / "figuras"
OUT = RAIZ / "resultados" / "tabelas"
for _p in (PROC, FIG, OUT):
    _p.mkdir(parents=True, exist_ok=True)

# Atributos usados para unir as duas fontes. Não são chave primária:
# a verificação de unicidade abaixo mostra que há colisões.
CHAVE = ["school", "sex", "age", "address", "famsize", "Pstatus", "Medu",
         "Fedu", "Mjob", "Fjob", "reason", "nursery", "internet"]

NOTA_MINIMA = 10  # escala portuguesa 0–20; abaixo disso é reprovação

NUMERICOS = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures",
             "famrel", "freetime", "goout", "Dalc", "Walc", "health",
             "absences", "G1", "G2", "G3"]

ROTINA = ["studytime", "absences", "failures", "traveltime", "freetime",
          "goout", "Dalc", "Walc", "health"]


def secao(titulo):
    print(f"\n{'=' * 70}\n{titulo}\n{'=' * 70}")


# ---------------------------------------------------------------------------
# 1. CARGA E CONFERÊNCIA DE INTEGRIDADE
# ---------------------------------------------------------------------------
def carregar():
    """Lê as duas fontes. O separador é ponto e vírgula, não vírgula."""
    mat = pd.read_csv(DADOS / "student-mat.csv", sep=";")
    por = pd.read_csv(DADOS / "student-por.csv", sep=";")
    return mat, por


def conferir_integridade(mat, por):
    secao("1. INTEGRIDADE DOS DADOS")
    for nome, df in [("Matemática", mat), ("Português", por)]:
        print(f"\n{nome}: {df.shape[0]} registros, {df.shape[1]} atributos")
        print(f"  valores ausentes: {df.isna().sum().sum()}")
        print(f"  linhas duplicadas: {df.duplicated().sum()}")
        print(f"  duplicatas sob a chave de junção: {df.duplicated(CHAVE).sum()}")

    # Tipos de dado, para o dicionário de dados do relatório
    tipos = pd.DataFrame({
        "tipo_pandas": mat.dtypes.astype(str),
        "valores_distintos": mat.nunique(),
        "exemplo": mat.iloc[0],
    })
    tipos.to_csv(f"{OUT}/01_tipos_atributos.csv")
    print(f"\n-> {OUT}/01_tipos_atributos.csv")


# ---------------------------------------------------------------------------
# 2. INTEGRAÇÃO DAS DUAS FONTES
# ---------------------------------------------------------------------------
def integrar(mat, por):
    """
    Junção por 13 atributos demográficos. Como a chave não é única,
    alguns alunos de uma base casam com mais de um da outra. Esses
    pareamentos são incertos e aqui são descartados.
    """
    secao("2. INTEGRAÇÃO DAS FONTES")

    largo = mat.merge(por, on=CHAVE, suffixes=("_mat", "_por"))
    tamanho_grupo = largo.groupby(CHAVE)[CHAVE[0]].transform("size")
    ambiguos = (tamanho_grupo > 1).sum()
    largo_limpo = largo[tamanho_grupo == 1].reset_index(drop=True)

    print(f"pareamentos brutos:      {len(largo)}")
    print(f"pareamentos ambíguos:    {ambiguos}  (descartados)")
    print(f"alunos com correspondência inequívoca: {len(largo_limpo)}")

    # Formato longo: empilha as duas bases, com id para agrupar na validação
    mat_l, por_l = mat.copy(), por.copy()
    mat_l["disciplina"] = "matematica"
    por_l["disciplina"] = "portugues"
    longo = pd.concat([mat_l, por_l], ignore_index=True)
    longo["id_aluno"] = longo.groupby(CHAVE).ngroup()

    print(f"\nformato longo: {len(longo)} linhas, "
          f"{longo.id_aluno.nunique()} indivíduos únicos")
    print("ATENÇÃO: o mesmo aluno aparece duas vezes no formato longo.")
    print("Use GroupKFold(id_aluno) na validação, ou haverá vazamento.")

    return largo_limpo, longo


# ---------------------------------------------------------------------------
# 3. ANÁLISE UNIVARIADA
# ---------------------------------------------------------------------------
def univariada(mat, por):
    secao("3. ANÁLISE UNIVARIADA")

    # --- numéricos: estatística de primeira ordem
    desc = pd.concat(
        [mat[NUMERICOS].describe().T.add_suffix("_mat"),
         por[NUMERICOS].describe().T.add_suffix("_por")],
        axis=1,
    ).round(2)
    desc.to_csv(f"{OUT}/02_descritiva_numericos.csv")
    print(desc[["mean_mat", "std_mat", "mean_por", "std_por"]].to_string())

    # --- categóricos: moda, frequência e número de categorias
    categoricos = [c for c in mat.columns
                   if not pd.api.types.is_numeric_dtype(mat[c])]
    linhas = []
    for c in categoricos:
        vc = mat[c].value_counts(normalize=True)
        linhas.append({
            "atributo": c,
            "n_categorias": mat[c].nunique(),
            "moda": vc.index[0],
            "freq_moda_%": round(100 * vc.iloc[0], 1),
        })
    cat = pd.DataFrame(linhas).sort_values("freq_moda_%", ascending=False)
    cat.to_csv(f"{OUT}/03_descritiva_categoricos.csv", index=False)
    print("\n" + cat.to_string(index=False))
    print("\nAtributos com moda acima de 85% têm pouco poder de discriminação.")

    # --- histogramas dos atributos de rotina
    rotulos = {
        "studytime": "Tempo de estudo semanal", "absences": "Faltas no ano",
        "failures": "Reprovações anteriores", "traveltime": "Tempo até a escola",
        "freetime": "Tempo livre", "goout": "Saídas com amigos",
        "Dalc": "Álcool em dias úteis", "Walc": "Álcool no fim de semana",
        "health": "Estado de saúde",
    }
    fig, axes = plt.subplots(3, 3, figsize=(10.5, 8))
    for ax, col in zip(axes.ravel(), ROTINA):
        valores = mat[col]
        bins = (np.arange(valores.min() - 0.5, valores.max() + 1.5)
                if valores.nunique() <= 10 else 25)
        ax.hist(valores, bins=bins, color=AZUL, edgecolor=FUNDO, linewidth=1.2)
        ax.set_title(rotulos[col])
        ax.set_ylabel("")
        limpar(ax)
    fig.suptitle("Como se distribuem os atributos de rotina",
                 fontsize=13, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.945, "Base de Matemática, 395 alunos",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.93])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/01_rotina_histogramas.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 4. ANÁLISE DO ATRIBUTO ALVO
# ---------------------------------------------------------------------------
def analisar_alvo(mat, por):
    secao("4. ATRIBUTO ALVO (G3)")

    for nome, df in [("Matemática", mat), ("Português", por)]:
        zeros = (df.G3 == 0).sum()
        reprov = (df.G3 < NOTA_MINIMA).mean()
        print(f"\n{nome}")
        print(f"  média {df.G3.mean():.2f} | desvio {df.G3.std():.2f} "
              f"| mediana {df.G3.median():.0f}")
        print(f"  reprovação (G3 < {NOTA_MINIMA}): {100 * reprov:.1f}%")
        print(f"  notas iguais a zero: {zeros} ({100 * zeros / len(df):.1f}%)")

    # Os zeros merecem investigação: nota zero final com notas parciais
    # positivas sugere abandono ou falta à avaliação, não desempenho nulo.
    z = mat[mat.G3 == 0]
    print(f"\nEntre os {len(z)} zeros em Matemática, "
          f"{(z.G2 > 0).sum()} tinham G2 maior que zero.")
    print("Isso indica abandono, não desempenho nulo. Decidir o tratamento.")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=False)
    for ax, (nome, df) in zip(axes, [("Matemática", mat), ("Português", por)]):
        contagem, bordas = np.histogram(df.G3, bins=21, range=(0, 21))
        centros = bordas[:-1]
        # zero destacado: provável abandono, não desempenho
        cores = [VERMELHO if c == 0 else (AREIA if c < NOTA_MINIMA else AZUL)
                 for c in centros]
        ax.bar(centros, contagem, width=0.9, color=cores,
               edgecolor=FUNDO, linewidth=0.8, align="edge")
        ax.axvline(NOTA_MINIMA, color="#1A1A1A", ls=(0, (4, 3)), lw=1.2)
        ax.text(NOTA_MINIMA + 0.25, ax.get_ylim()[1] * 0.93, "nota mínima",
                fontsize=8, color="#1A1A1A")
        reprov = 100 * (df.G3 < NOTA_MINIMA).mean()
        ax.set_title(f"{nome}   ·   {reprov:.1f}% abaixo da nota mínima")
        ax.set_xlabel("Nota final (0 a 20)")
        ax.set_ylabel("Alunos")
        ax.set_xticks(range(0, 21, 5))
        limpar(ax)
    # anotação do pico em zero, só no painel de Matemática
    axes[0].annotate(
        "38 alunos com zero,\n25 deles com nota\npositiva no 2º período",
        xy=(0.9, 36), xytext=(2.3, 22), fontsize=7.5, color=VERMELHO,
        linespacing=1.5,
        arrowprops=dict(arrowstyle="->", color=VERMELHO, lw=1.1,
                        connectionstyle="arc3,rad=0.3"),
    )
    fig.suptitle("A nota final tem um pico isolado em zero",
                 fontsize=13, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.925,
             "Vermelho: nota zero. Areia: reprovação. Azul: aprovação.",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/02_distribuicao_alvo.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 5. ANÁLISE BIVARIADA E VAZAMENTO
# ---------------------------------------------------------------------------
def bivariada(mat):
    secao("5. RELAÇÃO ENTRE ATRIBUTOS E ALVO")

    corr = mat[NUMERICOS].corr()["G3"].drop("G3").sort_values(key=abs, ascending=False)
    corr.round(3).to_csv(f"{OUT}/04_correlacao_alvo.csv")
    print(corr.round(3).to_string())

    print("\nG1 e G2 são notas do MESMO ano letivo. A correlação alta não é")
    print("poder preditivo: é a nota prevendo a nota. Excluir do modelo.")
    print("Entre os atributos de rotina, o sinal é fraco — nenhum passa de 0,4.")

    matriz = mat[ROTINA + ["G3"]].corr()
    mascara = np.triu(np.ones_like(matriz, dtype=bool))
    fig, ax = plt.subplots(figsize=(8, 6.5))
    sns.heatmap(matriz, mask=mascara, annot=True, fmt=".2f", annot_kws={"size": 8},
                cmap=sns.diverging_palette(15, 230, s=70, l=45, as_cmap=True),
                center=0, vmin=-0.5, vmax=0.5, ax=ax, square=True,
                linewidths=1.4, linecolor=FUNDO,
                cbar_kws={"shrink": 0.6, "label": "correlação"})
    ax.set_title("")
    ax.tick_params(length=0)
    fig.suptitle("Nenhum atributo de rotina se correlaciona fortemente com a nota",
                 fontsize=12, fontweight="bold", x=0.012, ha="left", y=0.97)
    fig.text(0.012, 0.915, "Correlação de Pearson · base de Matemática",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/03_correlacao_rotina.png")
    plt.close(fig)

    # Boxplots: como a nota varia dentro de cada categoria
    painel = [
        ("studytime", "Tempo de estudo semanal", ["<2h", "2–5h", "5–10h", ">10h"]),
        ("failures", "Reprovações anteriores", ["0", "1", "2", "3"]),
        ("goout", "Frequência de saídas", ["1", "2", "3", "4", "5"]),
        ("higher", "Pretende cursar superior", None),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.5))
    for ax, (col, titulo, rotulos_x) in zip(axes.ravel(), painel):
        sns.boxplot(data=mat, x=col, y="G3", ax=ax, color=AZUL,
                    width=0.55, fliersize=2.5, linewidth=1.1,
                    boxprops=dict(alpha=0.75),
                    medianprops=dict(color=AREIA, lw=2))
        ax.axhline(NOTA_MINIMA, color=VERMELHO, ls=(0, (4, 3)), lw=1.1)
        ax.set_title(titulo)
        ax.set_xlabel("")
        ax.set_ylabel("Nota final")
        if rotulos_x and len(rotulos_x) == len(ax.get_xticks()):
            ax.set_xticklabels(rotulos_x)
        limpar(ax)
    fig.suptitle("Nota final por categoria de rotina",
                 fontsize=13, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.935,
             "Linha vermelha: nota mínima de aprovação. Traço dourado: mediana.",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.92])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/04_boxplots_alvo.png")
    plt.close(fig)

    # Taxa de reprovação por categoria — leitura mais direta para o relatório
    print("\nTaxa de reprovação por tempo semanal de estudo:")
    taxa = mat.groupby("studytime").apply(
        lambda g: pd.Series({
            "n": len(g),
            "reprovacao_%": round(100 * (g.G3 < NOTA_MINIMA).mean(), 1),
            "nota_media": round(g.G3.mean(), 2),
        })
    )
    print(taxa.to_string())
    taxa.to_csv(f"{OUT}/05_reprovacao_por_estudo.csv")


# ---------------------------------------------------------------------------
# 5b. OUTLIERS E INCONSISTÊNCIAS
# ---------------------------------------------------------------------------
def outliers(mat, por):
    secao("5b. OUTLIERS E INCONSISTÊNCIAS")

    linhas = []
    for nome, df in [("matematica", mat), ("portugues", por)]:
        for col in ["absences", "age", "G3"]:
            q1, q3 = df[col].quantile([0.25, 0.75])
            iqr = q3 - q1
            limite = q3 + 1.5 * iqr
            fora = (df[col] > limite).sum()
            linhas.append({
                "base": nome, "atributo": col,
                "q1": q1, "q3": q3, "limite_superior": round(limite, 1),
                "acima_do_limite": fora,
                "percentual": round(100 * fora / len(df), 1),
                "maximo": df[col].max(),
            })
    out = pd.DataFrame(linhas)
    out.to_csv(f"{OUT}/06_outliers.csv", index=False)
    print(out.to_string(index=False))
    print("\nO atributo de faltas concentra os outliers: distribuição de cauda")
    print("longa, com máximo muito acima do terceiro quartil. Tratar na Sprint 3.")


# ---------------------------------------------------------------------------
# 5c. ATRIBUTOS CATEGÓRICOS CONTRA O ALVO
# ---------------------------------------------------------------------------
def categoricos_vs_alvo(mat):
    secao("5c. CATEGÓRICOS CONTRA O ALVO")

    categoricos = [c for c in mat.columns
                   if not pd.api.types.is_numeric_dtype(mat[c])]
    linhas = []
    for col in categoricos:
        for cat, grupo in mat.groupby(col):
            linhas.append({
                "atributo": col, "categoria": cat, "n": len(grupo),
                "reprovacao_%": round(100 * (grupo.G3 < NOTA_MINIMA).mean(), 1),
                "nota_media": round(grupo.G3.mean(), 2),
            })
    tab = pd.DataFrame(linhas)
    tab.to_csv(f"{OUT}/07_categoricos_vs_alvo.csv", index=False)

    # Amplitude: diferença de reprovação entre a melhor e a pior categoria
    amplitude = (tab.groupby("atributo")["reprovacao_%"]
                 .agg(["min", "max"])
                 .assign(amplitude=lambda d: d["max"] - d["min"])
                 .sort_values("amplitude", ascending=False))
    print(amplitude.to_string())
    print("\nAmplitude alta indica atributo que separa bem as classes.")

    fig, ax = plt.subplots(figsize=(8, 5.5))
    dados = amplitude.head(10).sort_values("amplitude")
    ax.barh(dados.index, dados["amplitude"], color=AZUL, height=0.65)
    ax.set_xlabel("Diferença na taxa de reprovação entre categorias (p.p.)")
    ax.set_ylabel("")
    limpar(ax, eixo_y=False)
    ax.xaxis.grid(True)
    fig.suptitle("Quais atributos categóricos mais separam aprovados de reprovados",
                 fontsize=12, fontweight="bold", x=0.012, ha="left", y=0.97)
    fig.text(0.012, 0.915, "Base de Matemática · amplitude entre a categoria "
                           "de menor e maior reprovação",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320), Cortez & Silva, 2008")
    fig.savefig(f"{FIG}/06_categoricos_amplitude.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 6. COMPARAÇÃO ENTRE AS DUAS DISCIPLINAS
# ---------------------------------------------------------------------------
def comparar_disciplinas(largo):
    secao("6. MESMO ALUNO NAS DUAS DISCIPLINAS")

    r = largo.G3_mat.corr(largo.G3_por)
    print(f"correlação entre G3 em Matemática e em Português: {r:.3f}")
    print("Valor moderado: o desempenho do aluno NÃO é o mesmo nas duas")
    print("disciplinas, o que torna o teste de transferência informativo.")

    discordantes = ((largo.G3_mat < NOTA_MINIMA) != (largo.G3_por < NOTA_MINIMA))
    print(f"\nAlunos aprovados em uma disciplina e reprovados na outra: "
          f"{discordantes.sum()} de {len(largo)} "
          f"({100 * discordantes.mean():.1f}%)")

    fig, ax = plt.subplots(figsize=(7, 6.4))
    # quadrantes de discordância, sombreados
    ax.axhspan(NOTA_MINIMA, 21, xmin=0, xmax=NOTA_MINIMA / 21,
               color=AREIA, alpha=0.10)
    ax.axhspan(0, NOTA_MINIMA, xmin=NOTA_MINIMA / 21, xmax=1,
               color=AREIA, alpha=0.10)
    concorda = ((largo.G3_mat < NOTA_MINIMA) == (largo.G3_por < NOTA_MINIMA))
    ruido = np.random.default_rng(0).normal(0, 0.14, (len(largo), 2))
    ax.scatter(largo.G3_mat[concorda] + ruido[concorda.values, 0],
               largo.G3_por[concorda] + ruido[concorda.values, 1],
               s=26, alpha=0.55, color=AZUL, edgecolor="none", label="mesmo resultado")
    ax.scatter(largo.G3_mat[~concorda] + ruido[~concorda.values, 0],
               largo.G3_por[~concorda] + ruido[~concorda.values, 1],
               s=30, alpha=0.85, color=VERMELHO, edgecolor="none",
               label="resultado divergente")
    ax.axvline(NOTA_MINIMA, color="#1A1A1A", ls=(0, (4, 3)), lw=1.1)
    ax.axhline(NOTA_MINIMA, color="#1A1A1A", ls=(0, (4, 3)), lw=1.1)
    ax.set_xlim(-1, 21)
    ax.set_ylim(-1, 21)
    ax.set_xlabel("Nota final em Matemática")
    ax.set_ylabel("Nota final em Língua Portuguesa")
    ax.legend(loc="lower right", fontsize=8.5)
    limpar(ax)
    ax.xaxis.grid(True)
    fig.suptitle(f"Quase um terço dos alunos tem resultado divergente",
                 fontsize=13, fontweight="bold", x=0.012, ha="left", y=0.985)
    fig.text(0.012, 0.925,
             f"{discordantes.sum()} de {len(largo)} alunos ({100 * discordantes.mean():.1f}%) "
             f"passam em uma disciplina e reprovam na outra · r = {r:.2f}",
             fontsize=9, color=CINZA, ha="left")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    rodape(fig, "Fonte: Student Performance (UCI 320) · 358 alunos pareados · "
                "dispersão aleatória aplicada para separar pontos sobrepostos")
    fig.savefig(f"{FIG}/05_disciplinas_dispersao.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
def main():
    mat, por = carregar()
    conferir_integridade(mat, por)
    largo, longo = integrar(mat, por)
    univariada(mat, por)
    analisar_alvo(mat, por)
    bivariada(mat)
    outliers(mat, por)
    categoricos_vs_alvo(mat)
    comparar_disciplinas(largo)

    largo.to_csv(f"{OUT}/alunos_largo.csv", index=False)
    longo.to_csv(f"{OUT}/alunos_longo.csv", index=False)
    secao("CONCLUÍDO")
    print(f"figuras em {FIG}/ e tabelas em {OUT}/")


if __name__ == "__main__":
    main()
