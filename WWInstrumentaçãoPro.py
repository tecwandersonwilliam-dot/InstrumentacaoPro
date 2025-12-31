import streamlit as st
import math
import urllib.parse
from datetime import datetime
import pytz

# Configuração da Página
st.set_page_config(page_title="WW - Instrumentação Pro", page_icon="📟", layout="centered")

# --- INICIALIZAÇÃO SEGURA DO ESTADO ---
if 'calibracao_ativa' not in st.session_state:
    st.session_state.calibracao_ativa = False
if 'leituras' not in st.session_state:
    st.session_state.leituras = []

# Função para resetar
def reiniciar_app():
    st.session_state.calibracao_ativa = False
    st.session_state.leituras = []
    st.rerun()

# Estilização para Mobile
st.markdown("""
    <style>
    .stNumberInput input { font-size: 1.2rem !important; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { padding: 8px 12px; }
    </style>
    """, unsafe_allow_html=True)

st.title("📟 WW - Instrumentação Pro")
st.caption("Engenharia Wanderson William | Responsabilidade Técnica")

# --- ABAS ---
tab1, tab2, tab3 = st.tabs(["📊 Calibração", "🔄 Inverso", "🌡️ PT100"])

with tab1:
    # 1. IDENTIFICAÇÃO (Sempre visível para conferência)
    with st.expander("🔍 Dados do Instrumento & ART", expanded=not st.session_state.calibracao_ativa):
        tag = st.text_input("TAG", value="PT-101").upper()
        local = st.text_input("Equipamento/Local", value="Compressor Principal")
        art = st.text_input("Nº ART / TRT", value="00000000")
        
        c1, c2, c3 = st.columns(3)
        unidade = c1.selectbox("Unid.", ["Bar", "°C", "m³", "%", "mm", "mmH2O"])
        lrv = c2.number_input("LRV (4mA)", value=0.0)
        urv = c3.number_input("URV (20mA)", value=10.0)
        
        classe = st.slider("Classe Tolerância (%)", 0.1, 5.0, 1.0)

    st.markdown("---")

    # 2. CONTROLE DE SESSÃO
    if not st.session_state.calibracao_ativa:
        if st.button("🚀 INICIAR COLETA DE DADOS", use_container_width=True):
            st.session_state.calibracao_ativa = True
            st.rerun()
    else:
        # 3. COLETA DE PONTOS
        st.subheader("📥 Registro de Ponto")
        col_a, col_b = st.columns(2)
        ma_in = col_a.number_input("mA Lido", value=4.000, step=0.001, format="%.3f")
        ref_in = col_b.number_input(f"Padrão ({unidade})", value=0.000, step=0.001)

        # Cálculos de Erro
        span = urv - lrv if (urv - lrv) != 0 else 1
        v_calc = ((ma_in - 4) / 16) * span + lrv
        erro_p = (abs(v_calc - ref_in) / span) * 100
        status_p = "✅ OK" if erro_p <= classe else "❌ FORA"

        if st.button("📥 SALVAR ESTE PONTO", use_container_width=True):
            st.session_state.leituras.append({
                "Ponto": len(st.session_state.leituras) + 1,
                "mA": ma_in,
                "Referência": ref_in,
                "Calculado": round(v_calc, 3),
                "Erro (%)": round(erro_p, 2),
                "Status": status_p
            })
            st.toast("Ponto registrado com sucesso!")

        # 4. TABELA E RELATÓRIO
        if st.session_state.leituras:
            st.write("### 📝 Tabela de Calibração")
            st.table(st.session_state.leituras)

            # Gerar texto para WhatsApp
            fuso = pytz.timezone('America/Sao_Paulo')
            dh = datetime.now(fuso).strftime("%d/%m/%Y %H:%M")
            
            txt = f"*RELATÓRIO TÉCNICO DE CALIBRAÇÃO*\n📅 {dh}\n\n🏷️ *TAG:* {tag}\n🏗️ *Local:* {local}\n📜 *ART:* {art}\n📊 *Classe:* {classe}%\n---\n"
            for p in st.session_state.leituras:
                txt += f"📍 {p['mA']:.3f}mA | Ref: {p['Referência']}{unidade} | Erro: {p['Erro (%)']}% ({p['Status']})\n"
            txt += "\n---\n✅ *Responsável:* Wanderson William"

            link_wa = f"https://wa.me/?text={urllib.parse.quote(txt)}"
            
            st.markdown(f'''
                <a href="{link_wa}" target="_blank">
                    <button style="width:100%; background-color:#25D366; color:white; border:none; padding:15px; border-radius:10px; font-weight:bold;">
                        📲 ENVIAR PARA WHATSAPP
                    </button>
                </a>
            ''', unsafe_allow_html=True)

        if st.button("🔄 RESETAR TUDO", type="secondary", use_container_width=True):
            reiniciar_app()

with tab2:
    st.subheader("🔄 Calculadora Reversa")
    st.caption("Quanto injetar para obter o valor?")
    v_desejado = st.number_input(f"Valor em {unidade} alvo", value=lrv)
    span_rev = urv - lrv if (urv - lrv) != 0 else 1
    ma_alvo = ((v_desejado - lrv) / span_rev) * 16 + 4
    st.metric("Corrente de Saída", f"{ma_alvo:.3f} mA")

with tab3:
    st.subheader("🌡️ Termometria PT100")
    r_ohm = st.number_input("Resistência (Ω)", value=100.00, step=0.01)
    # Fórmula DIN IEC 751
    t_result = (r_ohm - 100) / 0.3851
    st.metric("Temperatura", f"{t_result:.2f} °C")
    st.info("Padrão α = 0.00385")

st.caption("© 2025 Todos os direitos reservados: Wanderson William")