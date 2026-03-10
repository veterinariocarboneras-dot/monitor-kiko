import streamlit as st
import yfinance as yf
import pandas as pd
import time

# Configuración de la página
st.set_page_config(page_title="Monitor de Mercados KIKO", layout="wide")

# --- FUNCIONES DE DATOS ---
def get_data(tickers):
    data_list = []
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            info = stock.fast_info
            price = info.last_price
            prev_close = info.previous_close
            change = price - prev_close
            pct_change = (change / prev_close) * 100
            
            data_list.append({
                "Activo": ticker,
                "Precio": round(price, 2),
                "Cambio": round(change, 2),
                "Var %": f"{pct_change:.2f}%",
                "Color": "green" if change >= 0 else "red"
            })
        except:
            continue
    return pd.DataFrame(data_list)

def generate_ticker_html(df):
    """Genera el HTML para la cinta con movimiento"""
    items = ""
    for _, row in df.iterrows():
        color = "#00ff00" if "-" not in row["Var %"] else "#ff4b4b"
        items += f"<span style='color: white; margin-right: 50px; font-family: monospace; font-size: 18px;'>" \
                 f"{row['Activo']}: <span style='color: {color};'>${row['Precio']} ({row['Var %']})</span></span>"
    
    html_code = f"""
    <div style="background-color: #0e1117; padding: 12px; border-top: 2px solid #31333f; border-bottom: 2px solid #31333f; overflow: hidden; white-space: nowrap;">
        <marquee behavior="scroll" direction="left" scrollamount="7">
            {items}
        </marquee>
    </div>
    """
    return html_code

# --- INTERFAZ ---
st.title("📈 Monitor de Mercados en Vivo de KIKO")

# Sidebar
st.sidebar.header("Configuración")
default_assets = "2330.TW,ZTS, AMZN,V, MA, CSPX.L, GOOGL,META, MSCI, MSFT, CSU.TO, WKL.AS, DNP.WA, ZEG.L, BTC-USD, GC=F, SI=F, ^VIX"
assets_input = st.sidebar.text_input("Lista de Tickers:", default_assets)
assets = assets_input.upper().replace(" ", "").split(",")
refresh_rate = st.sidebar.slider("Refresco (segundos):", 5, 60, 10)

# Contenedores vacíos para actualizar
cinta_placeholder = st.empty()
st.write("##") # Espaciador
metrics_placeholder = st.empty()

# --- BUCLE PRINCIPAL ---
while True:
    df_data = get_data(assets)
    
    # 1. Actualizar Cinta Dinámica
    with cinta_placeholder:
        st.markdown(generate_ticker_html(df_data), unsafe_allow_html=True)
    
    # 2. Actualizar Cuadrícula de Precios y Tabla
    with metrics_placeholder.container():
        # Organizar métricas en filas de 4 columnas
        num_cols = 4
        for i in range(0, len(df_data), num_cols):
            cols = st.columns(num_cols)
            for j in range(num_cols):
                if i + j < len(df_data):
                    row = df_data.iloc[i + j]
                    cols[j].metric(
                        label=row["Activo"], 
                        value=f"${row['Precio']}", 
                        delta=row["Var %"]
                    )
        
        st.write("---")
        st.write("### 📊 Detalle de Cartera")
        # Mostramos la tabla sin la columna de color para que quede limpia
        st.dataframe(df_data.drop(columns=["Color"]), use_container_width=True)
        st.caption(f"Última actualización: {time.strftime('%H:%M:%S')}")

    time.sleep(refresh_rate)
