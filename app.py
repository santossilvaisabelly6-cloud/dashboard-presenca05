import streamlit as st
import pandas as pd

st.set_page_config(layout="wide")

st.title("Dashboard - Controle de Presença Board")

# =========================
# UPLOAD DO EXCEL
# =========================
arquivo = st.file_uploader("Envie sua planilha Excel", type=["xlsx"])

if arquivo:

    # =========================
    # LEITURA
    # =========================
    df = pd.read_excel(arquivo, header=4)

    # LIMPEZA
    df.columns = df.columns.astype(str).str.strip()

    # DEBUG (opcional)
    # st.write(df.columns)

    # =========================
    # RENOMEAR COLUNAS (SE EXISTIREM)
    # =========================
    rename_map = {
        "NOME COMPLETO": "nome",
        "EDIÇÃO x TURMA": "turma",
        "OBSERVAÇÕES - 1º ENCONTRO": "obs1",
        "OBSERVAÇÕES - 2º ENCONTRO": "obs2",
        "OBSERVAÇÕES - 3º ENCONTRO": "obs3"
    }

    for col in rename_map:
        if col in df.columns:
            df = df.rename(columns={col: rename_map[col]})

    # =========================
    # GARANTIR COLUNAS
    # =========================
    for col in ["nome", "turma", "obs1", "obs2", "obs3"]:
        if col not in df.columns:
            df[col] = ""

    # =========================
    # BASE EDITÁVEL
    # =========================
    st.subheader("Base de Dados")
    df = st.data_editor(df, num_rows="dynamic")

    # =========================
    # TRATAMENTO TURMA / EDIÇÃO
    # =========================
    df["turma"] = df["turma"].astype(str).str.strip()

    split_cols = df["turma"].str.split(" - ", n=1, expand=True)

    if split_cols.shape[1] == 2:
        df["turma_nome"] = split_cols[0]
        df["edicao"] = split_cols[1]
    else:
        df["turma_nome"] = df["turma"]
        df["edicao"] = "Não identificado"

    # =========================
    # REPOSIÇÃO
    # =========================
    def check_reposicao(row):
        textos = [
            str(row.get("obs1", "")),
            str(row.get("obs2", "")),
            str(row.get("obs3", ""))
        ]
        return any("repos" in t.lower() for t in textos)

    df["reposicao"] = df.apply(check_reposicao, axis=1)

    # =========================
    # KPIs
    # =========================
    st.markdown("## 📊 Visão Geral")

    col1, col2, col3 = st.columns(3)

    total = len(df)
    total_repos = df["reposicao"].sum()
    taxa = (total_repos / total * 100) if total > 0 else 0

    col1.metric("Total de Participantes", total)
    col2.metric("Total de Reposições", total_repos)
    col3.metric("Taxa de Reposição", f"{taxa:.1f}%")

    st.divider()

    # =========================
    # GRÁFICOS
    # =========================
    st.markdown("## 📈 Análises")

    st.subheader("Participantes por Turma")
    participantes = df.groupby("turma_nome")["nome"].count()
    st.bar_chart(participantes)

    st.divider()

    st.subheader("Reposições por Turma")
    reposicoes = df[df["reposicao"] == True]
    reposicoes_por_turma = reposicoes.groupby("turma_nome")["nome"].count()
    st.bar_chart(reposicoes_por_turma)

    st.divider()

    # =========================
    # FILTROS
    # =========================
    st.sidebar.title("Filtros")

    lista_edicoes = sorted(df["edicao"].dropna().unique())
    edicao = st.sidebar.selectbox("Selecione a edição", lista_edicoes)

    df_edicao = df[df["edicao"] == edicao]

    lista_turmas = sorted(df_edicao["turma_nome"].dropna().unique())
    turma = st.sidebar.selectbox("Selecione a turma", lista_turmas)

    df_turma = df_edicao[df_edicao["turma_nome"] == turma]

    # =========================
    # KPIs DA TURMA
    # =========================
    st.markdown(f"## 📌 Resumo: {edicao} | {turma}")

    col1, col2, col3 = st.columns(3)

    total_turma = len(df_turma)
    reposicoes_turma_count = df_turma["reposicao"].sum()
    taxa_turma = (reposicoes_turma_count / total_turma * 100) if total_turma > 0 else 0

    col1.metric("Participantes", total_turma)
    col2.metric("Reposições", reposicoes_turma_count)
    col3.metric("Taxa de Reposição", f"{taxa_turma:.1f}%")

    st.divider()

    # =========================
    # LISTA
    # =========================
    st.subheader("Reposições da Turma")

    reposicoes_turma = df_turma[df_turma["reposicao"] == True]

    if len(reposicoes_turma) > 0:
        st.dataframe(
            reposicoes_turma[["nome", "turma_nome", "edicao", "obs1", "obs2", "obs3"]],
            use_container_width=True
        )
    else:
        st.info("Nenhuma reposição encontrada")

else:
    st.info("Faça upload da planilha para iniciar")