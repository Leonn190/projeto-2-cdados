import pandas as pd

print("Vamos limpar 2019 e 2023 do ENEM e calcular a MPE de ADM/ECO\n")

def ler(nome):
    for enc in ("latin-1", "utf-8"):
        try:
            df = pd.read_csv(f"{nome}.csv", sep=";", encoding=enc, low_memory=False)
            print(f"{nome}: {len(df)} linhas (csv)")
            return df
        except Exception:
            pass
    raise FileNotFoundError(f"sem {nome}.csv")

df19 = ler("Dados2019")
df23 = ler("Dados2023")

cols = [
    "NU_NOTA_CN","NU_NOTA_CH","NU_NOTA_LC","NU_NOTA_MT","NU_NOTA_REDACAO",
    "TP_PRESENCA_CN","TP_PRESENCA_CH","TP_PRESENCA_LC","TP_PRESENCA_MT",
    "IN_TREINEIRO","TP_ST_CONCLUSAO",
    "TP_SEXO","TP_COR_RACA","SG_UF_PROVA","TP_ESCOLA",
    "Q001","Q002","Q006","Q024","Q025"
]

def pegar_so_o_necessario(df, nome_base):
    faltando = [c for c in cols if c not in df.columns]
    for c in faltando:
        df[c] = pd.NA
    if faltando:
        print(f"{nome_base}: faltaram {len(faltando)} colunas")
    return df[cols].copy()

df19 = pegar_so_o_necessario(df19, "2019")
df23 = pegar_so_o_necessario(df23, "2023")

def filtrar_minimo(df):
    for c in ["TP_PRESENCA_CN","TP_PRESENCA_CH","TP_PRESENCA_LC","TP_PRESENCA_MT"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    pres = (
        (df["TP_PRESENCA_CN"] == 1) &
        (df["TP_PRESENCA_CH"] == 1) &
        (df["TP_PRESENCA_LC"] == 1) &
        (df["TP_PRESENCA_MT"] == 1)
    )
    nao_treineiro = pd.to_numeric(df["IN_TREINEIRO"], errors="coerce").fillna(0).eq(0)
    red_ok = df["NU_NOTA_REDACAO"].notna()
    em_ok = pd.to_numeric(df["TP_ST_CONCLUSAO"], errors="coerce").isin([1, 2])
    return df.loc[pres & nao_treineiro & red_ok & em_ok].copy()

df19 = filtrar_minimo(df19)
df23 = filtrar_minimo(df23)

print(f"\nApós filtros mínimos:")
print(f"2019: {len(df19)} linhas | 2023: {len(df23)} linhas")

def calcular_mpe(df):
    lc = pd.to_numeric(df["NU_NOTA_LC"], errors="coerce")
    mt = pd.to_numeric(df["NU_NOTA_MT"], errors="coerce")
    ch = pd.to_numeric(df["NU_NOTA_CH"], errors="coerce")
    cn = pd.to_numeric(df["NU_NOTA_CN"], errors="coerce")
    re = pd.to_numeric(df["NU_NOTA_REDACAO"], errors="coerce")
    comp = 0.25*lc + 0.40*mt + 0.25*ch + 0.10*cn
    df["MPE_ADMECO"] = 0.75*comp + 0.25*re
    return df

df19 = calcular_mpe(df19)
df23 = calcular_mpe(df23)

renomear = {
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

final = [
    "TP_SEXO","TP_COR_RACA","SG_UF_PROVA","TP_ESCOLA",
    "Q001","Q002","Q006","Q025","Q024","TP_ST_CONCLUSAO",
    "NU_NOTA_LC","NU_NOTA_MT","NU_NOTA_CH","NU_NOTA_CN","NU_NOTA_REDACAO","MPE_ADMECO"
]

base19 = df19[final].rename(columns=renomear)
base23 = df23[final].rename(columns=renomear)

print("\nB) Bases prontas:")
print("2019:", base19.shape, " | 2023:", base23.shape)
print("\nAmostra 2019:")
print(base19.head(3))
print("\nAmostra 2023:")
print(base23.head(3))

base19.to_csv("base_limpa_2019_grupo5_admeco.csv", index=False)
base23.to_csv("base_limpa_2023_grupo5_admeco.csv", index=False)
print("\nSalvo: base_limpa_2019_grupo5_admeco.csv, base_limpa_2023_grupo5_admeco.csv")
