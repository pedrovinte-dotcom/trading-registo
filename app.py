import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Registo de Trading", layout="wide")

st.title("📊 Registo Automático de Trading Desportivo")

# Upload do ficheiro (CSV ou Excel)
uploaded_file = st.file_uploader("Carrega o teu ficheiro (CSV ou Excel)", type=["csv", "xlsx"])

if uploaded_file is not None:
    # Se for CSV
    if uploaded_file.name.endswith(".csv"):
        raw_data = pd.read_csv(uploaded_file, header=None, names=["linha"])
    else:  # Se for Excel
        raw_data = pd.read_excel(uploaded_file, header=None, names=["linha"])
    
    # Função para separar os dados (ex: "Real Madrid Vs Barcelona match odds 5€")
    def separar_linha(linha):
        if pd.isna(linha):
            return None, None, None
        partes = str(linha).split()
        try:
            lucro = partes[-1]  # último elemento (ex: 5€ ou -10€)
            mercado = partes[-3] + " " + partes[-2]  # penúltimos dois (ex: match odds / over 2.5)
            jogo = " ".join(partes[:-3])  # o resto é o nome do jogo
            return jogo, mercado, lucro
        except:
            return None, None, None

    # Aplica a separação a todas as linhas
    dados = raw_data["linha"].apply(separar_linha)
    df = pd.DataFrame(dados.tolist(), columns=["Jogo", "Mercado", "Lucro"])

    # Limpeza da coluna lucro (retirar € e converter para número)
    df["Lucro"] = df["Lucro"].str.replace("€", "", regex=False)
    df["Lucro"] = pd.to_numeric(df["Lucro"], errors="coerce")

    st.subheader("📋 Dados Processados")
    st.dataframe(df)

    # Gráfico de lucro por mercado
    st.subheader("📈 Lucro por Mercado")
    fig1 = px.bar(df.groupby("Mercado", as_index=False)["Lucro"].sum(),
                  x="Mercado", y="Lucro", color="Mercado",
                  title="Lucro Total por Tipo de Mercado")
    st.plotly_chart(fig1, use_container_width=True)

    # Gráfico de evolução acumulada
    st.subheader("📉 Evolução do Lucro Acumulado")
    df["Lucro Acumulado"] = df["Lucro"].cumsum()
    fig2 = px.line(df, x=df.index, y="Lucro Acumulado", 
                   title="Lucro Acumulado ao longo dos trades")
    st.plotly_chart(fig2, use_container_width=True)

else:
    st.info("⬆️ Carrega um ficheiro CSV ou Excel para começar.")
