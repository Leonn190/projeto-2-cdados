# Projeto 2 – Grupo 5 (ADM/ECO) – Até o Tópico B

import pandas as pd

print("A) Introdução\n")
print("Vamos comparar 2019 e 2023 do ENEM, limpando os dados e calculando a MPE do grupo 5 (ADM/ECO).")
print("A ideia é deixar as bases preparadas para a parte de análise (EDA).\n")

def ler_base(nome):
    for enc in ["latin-1", "utf-8"]:
        try:
            df = pd.read_csv(nome + ".csv", sep=";", encoding=enc, low_memory=False)
            print(f"Base {nome} carregada ({df.shape[0]} linhas).")
            return df
        except Exception:
            pass
    df = pd.read_parquet(nome + ".parquet")
    print(f"Base {nome} carregada ({df.shape[0]} linhas).")
    return df

df19 = ler_base("Dados2019")
df23 = ler_base("Dados2023")

cols = [
    "NU_NOTA_CN","NU_NOTA_CH","NU_NOTA_LC","NU_NOTA_MT","NU_NOTA_REDACAO",
    "TP_PRESENCA_CN","TP_PRESENCA_CH","TP_PRESENCA_LC","TP_PRESENCA_MT",
    "IN_TREINEIRO","TP_ST_CONCLUSAO",
    "TP_SEXO","TP_COR_RACA","SG_UF_PROVA","TP_ESCOLA",
    "Q001","Q002","Q006","Q024","Q025"
]

def ajustar_colunas(df):
    for c in cols:
        if c not in df.columns:
            df[c] = pd.NA
            print(f"(coluna {c} não encontrada, criada vazia)")
    return df[cols].copy()

df19 = ajustar_colunas(df19)
df23 = ajustar_colunas(df23)

def filtrar(df):
    pres = (
        (df["TP_PRESENCA_CN"] == 1) &
        (df["TP_PRESENCA_CH"] == 1) &
        (df["TP_PRESENCA_LC"] == 1) &
        (df["TP_PRESENCA_MT"] == 1)
    )
    nao_treineiro = (df["IN_TREINEIRO"].fillna(0).astype("Int64") == 0)
    red_ok = df["NU_NOTA_REDACAO"].notna()
    em_ok = df["TP_ST_CONCLUSAO"].fillna(-1).astype("Int64").isin([1,2])
    return df.loc[pres & nao_treineiro & red_ok & em_ok].copy()

df19 = filtrar(df19)
df23 = filtrar(df23)

print(f"\nApós os filtros: 2019 → {df19.shape[0]} registros | 2023 → {df23.shape[0]} registros.")

def calc_mpe(df):
    lc = pd.to_numeric(df["NU_NOTA_LC"], errors="coerce")
    mt = pd.to_numeric(df["NU_NOTA_MT"], errors="coerce")
    ch = pd.to_numeric(df["NU_NOTA_CH"], errors="coerce")
    cn = pd.to_numeric(df["NU_NOTA_CN"], errors="coerce")
    re = pd.to_numeric(df["NU_NOTA_REDACAO"], errors="coerce")
    comp = 0.25*lc + 0.40*mt + 0.25*ch + 0.10*cn
    df["MPE_ADMECO"] = 0.75*comp + 0.25*re
    return df

df19 = calc_mpe(df19)
df23 = calc_mpe(df23)

rename = {
    "TP_SEXO":"SEXO",
    "TP_COR_RACA":"COR_RACA",
    "SG_UF_PROVA":"UF_PROVA",
    "TP_ESCOLA":"TIPO_ESCOLA",
    "Q001":"ESCOLARIDADE_MAE",
    "Q002":"ESCOLARIDADE_PAI",
    "Q006":"RENDA_FAMILIAR",
    "Q025":"COMP_PC_CASA",
    "Q024":"INTERNET_CASA",
    "TP_ST_CONCLUSAO":"STATUS_EM",
    "NU_NOTA_CN":"NOTA_CN",
    "NU_NOTA_CH":"NOTA_CH",
    "NU_NOTA_LC":"NOTA_LC",
    "NU_NOTA_MT":"NOTA_MT",
    "NU_NOTA_REDACAO":"NOTA_RED",
    "MPE_ADMECO":"MPE_ADMECO"
}

final_cols = [
    "TP_SEXO","TP_COR_RACA","SG_UF_PROVA","TP_ESCOLA",
    "Q001","Q002","Q006","Q025","Q024","TP_ST_CONCLUSAO",
    "NU_NOTA_LC","NU_NOTA_MT","NU_NOTA_CH","NU_NOTA_CN","NU_NOTA_REDACAO","MPE_ADMECO"
]

base19 = df19[final_cols].rename(columns=rename)
base23 = df23[final_cols].rename(columns=rename)

print("\nB) Estrutura das bases limpas:")
print("2019:", base19.shape, " | 2023:", base23.shape)
print("\nExemplo de linhas 2019:")
print(base19.head(3))
print("\nExemplo de linhas 2023:")
print(base23.head(3))

base19.to_csv("base_limpa_2019_grupo5_admeco.csv", index=False)
base23.to_csv("base_limpa_2023_grupo5_admeco.csv", index=False)
print("\nBases salvas para a próxima etapa (EDA).")

print("\nResumo geral:")
print("- Filtros: presente nas 4 provas, não treineiro, redação válida, EM concluído/concluindo.")
print("- MPE: 0,75*(0,25*LC + 0,40*MT + 0,25*CH + 0,10*CN) + 0,25*Redação.")
print("- Features: sexo, raça, UF, tipo de escola, escolaridade dos pais, renda, PC e internet em casa, status EM.")
