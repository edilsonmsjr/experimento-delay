import streamlit as st
import pandas as pd
import numpy as np
import os
import time
from datetime import datetime

# Importações de Rigor Científico
try:
    from scipy.optimize import curve_fit
    import matplotlib.pyplot as plt
    HAS_MATH = True
except:
    HAS_MATH = False

try:
    from num2words import num2words
    HAS_NUM2WORDS = True
except:
    HAS_NUM2WORDS = False

# --- LÓGICA MATEMÁTICA ---
def modelo_hiperbolico(D, k):
    return 1 / (1 + k * D)

def calcular_auc(x, y):
    if len(x) < 2: return 0
    x_norm = np.array(x) / max(x)
    return np.trapz(y, x_norm)

# --- CONFIGURAÇÃO VISUAL ---
st.set_page_config(page_title="Lab Neuro Buriti", layout="wide", initial_sidebar_state="collapsed")

def carregar_estilo_experimental():
    st.markdown("""
        <style>
            /* Altera a cor de todos os textos base para azul claro */
            html, body, [class*="ViewMetaData"], p, span, label { 
                font-size: 18px !important; 
                color: #00BFFF !important; 
            }
            
            #MainMenu {visibility: hidden;} header {visibility: hidden;} footer {visibility: hidden;}
            
            /* Fundo do App */
            .stApp { background-color: #121212; }
            
            /* Títulos das Seções */
            .section-title { 
                color: #1E90FF; 
                font-size: 24px; 
                font-weight: bold; 
                margin-bottom: 20px; 
                border-bottom: 2px solid #1E90FF; 
            }
            
            /* Títulos Principais (H1, H2, H3) */
            h1, h2, h3 { color: #1E90FF !important; }

            /* Estilo dos Botões */
            div.stButton > button {
                height: 350px !important; 
                font-size: 30px !important; 
                font-weight: bold !important;
                background-color: #1E1E1E !important; 
                color: #00BFFF !important; /* Texto do botão em azul */
                border: 3px solid #1E90FF !important; 
                border-radius: 20px !important;
            }
            
            /* Ajuste para inputs de texto e números para aparecerem em azul */
            input { color: #00BFFF !important; }
            
            [data-testid="stSidebar"] { display: none; }
        </style>
        """, unsafe_allow_html=True)

if 'fase' not in st.session_state:
    st.session_state['fase'] = "CONFIG"

# --- TELA 1: CONFIGURAÇÃO ---
if st.session_state['fase'] == "CONFIG":
    carregar_estilo_experimental()
    st.markdown("<style>[data-testid='stSidebar'] { display: block !important; }</style>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center;'>PAINEL DO EXPERIMENTADOR</h1>", unsafe_allow_html=True)
    
    with st.sidebar:
        st.header("SESSÃO")
        nome_pesq = st.text_input("ID do Pesquisador", "Junior")
        moeda = st.text_input("Moeda", "Reais")
        caminho = st.text_input("Caminho da Pasta:", os.path.join(os.path.expanduser("~"), "Documents"))
        if os.path.exists(caminho): st.session_state['pasta'] = caminho

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown("<div class='section-title'>1. VALORES</div>", unsafe_allow_html=True)
        contexto = st.radio("Contexto:", ["Ganhos", "Perdas"], horizontal=True)
        valor_atrasado = st.number_input(f"Magnitude Atrasada ({moeda}):", value=1000.0)

    with col_b:
        st.markdown("<div class='section-title'>2. ATRASOS</div>", unsafe_allow_html=True)
        df_init = pd.DataFrame([{"Qtd": 1, "Un": "Semanas"}, {"Qtd": 1, "Un": "Meses"}, {"Qtd": 6, "Un": "Meses"}, {"Qtd": 1, "Un": "Anos"}])
        atrasos_edit = st.data_editor(df_init, num_rows="dynamic", use_container_width=True,
                                     column_config={"Un": st.column_config.SelectboxColumn(options=["Dias", "Semanas", "Meses", "Anos"])})

    if st.button("▶️ INICIAR COLETA", use_container_width=True):
        if 'pasta' not in st.session_state: st.error("Erro no diretório.")
        else:
            conv = {"Dias": 1, "Semanas": 7, "Meses": 30, "Anos": 365}
            perguntas = []
            passos = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
            for _, row in atrasos_edit.iterrows():
                if pd.isna(row['Qtd']): continue
                dias = int(row['Qtd'] * conv[row['Un']])
                for p in passos:
                    v_im = round(valor_atrasado * p, 2)
                    perguntas.append({
                        "Pesquisador": nome_pesq, "A": valor_atrasado, "V_Im": v_im, "Dias": dias,
                        "Txt": f"{row['Qtd']} {row['Un']}", "Moeda": moeda, "Ratio": p,
                        "Ext_Im": num2words(v_im, lang='pt_BR') if HAS_NUM2WORDS else "",
                        "Ext_A": num2words(valor_atrasado, lang='pt_BR') if HAS_NUM2WORDS else ""
                    })
            st.session_state.update({'perguntas': perguntas, 'respostas': [], 'indice': 0, 'fase': "EXECUCAO"})
            st.rerun()

# --- TELA 2: EXECUÇÃO ---
elif st.session_state['fase'] == "EXECUCAO":
    carregar_estilo_experimental()
    idx = st.session_state['indice']
    if idx < len(st.session_state['perguntas']):
        p = st.session_state['perguntas'][idx]
        cont = st.empty()
        with cont.container():
            st.markdown("<br><br>", unsafe_allow_html=True)
            _, centro, _ = st.columns([0.5, 9, 0.5])
            with centro:
                # Texto de progresso em cinza azulado para visibilidade
                st.markdown(f"<p style='text-align:center; color:#4682B4;'>{idx+1} / {len(st.session_state['perguntas'])}</p>", unsafe_allow_html=True)
                c1, c2 = st.columns(2, gap="medium")
                if c1.button(f"{p['V_Im']:.2f} {p['Moeda']}\n({p['Ext_Im']} {p['Moeda']})\n\nAGORA", key=f"im_{idx}", use_container_width=True):
                    p['Escolha'] = "Imediata"; st.session_state['respostas'].append(p); cont.empty(); time.sleep(0.3); st.session_state['indice'] += 1; st.rerun()
                if c2.button(f"{p['A']:.2f} {p['Moeda']}\n({p['Ext_A']} {p['Moeda']})\n\nEM {p['Txt'].upper()}", key=f"at_{idx}", use_container_width=True):
                    p['Escolha'] = "Atrasada"; st.session_state['respostas'].append(p); cont.empty(); time.sleep(0.3); st.session_state['indice'] += 1; st.rerun()
    else:
        st.session_state['fase'] = "AGRADECIMENTO"; st.rerun()

# --- TELA 3: AGRADECIMENTO (TELA BRANCA COM LETRAS AZUIS) ---
elif st.session_state['fase'] == "AGRADECIMENTO":
    st.markdown("""
        <style>
            .stApp { background-color: #FFFFFF !important; }
            h1, h3, p { color: #1E90FF !important; text-align: center !important; }
            h1 { margin-top: 200px !important; }
            button p { color: #FFFFFF !important; } /* Garante que o texto dentro do botão de agradecimento seja legível se o botão for azul */
        </style>
    """, unsafe_allow_html=True)
    st.markdown("<h1>MUITO BEM, VOCÊ FINALIZOU!</h1>", unsafe_allow_html=True)
    st.markdown("<h3>Agradecemos sua participação.</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #4682B4 !important;'>Aguarde o pesquisador para prosseguir.</p>", unsafe_allow_html=True)
    if st.button("PROSSEGUIR PARA RESULTADOS (PESQUISADOR)"):
        st.session_state['fase'] = "ANALISE"; st.rerun()

# --- TELA 4: ANÁLISE ---
elif st.session_state['fase'] == "ANALISE":
    carregar_estilo_experimental()
    st.markdown("<style>[data-testid='stSidebar'] { display: block !important; }</style>", unsafe_allow_html=True)
    st.title("RELATÓRIO CIENTÍFICO")
    df = pd.DataFrame(st.session_state['respostas'])
    
    atrasos = sorted(df['Dias'].unique())
    pontos_y = []
    for d in atrasos:
        sub = df[df['Dias'] == d]
        v_indif = sub[sub['Escolha'] == "Imediata"]['Ratio'].max()
        pontos_y.append(v_indif if not pd.isna(v_indif) else 0)

    k, auc = 0.0, 0.0
    if HAS_MATH and len(atrasos) > 0:
        try:
            popt, _ = curve_fit(modelo_hiperbolico, atrasos, pontos_y, p0=[0.01], bounds=(0, 5))
            k = popt[0]
        except: k = 0.0
        auc = calcular_auc(atrasos, pontos_y)

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Grau de Impulsividade (k)", f"{k:.5f}")
    with c2:
        st.metric("Área Sob a Curva (AUC)", f"{auc:.4f}")

    if HAS_MATH:
        fig, ax = plt.subplots(figsize=(10, 4))
        fig.patch.set_facecolor('#121212')
        ax.set_facecolor('#121212')
        ax.plot(atrasos, pontos_y, 'co', markersize=10, label="Indiferença", color='#00BFFF')
        d_lin = np.linspace(0, max(atrasos), 100)
        ax.plot(d_lin, modelo_hiperbolico(d_lin, k), 'r--', label="Curva Hiperbólica", color='#1E90FF')
        ax.tick_params(colors='#00BFFF')
        ax.set_xlabel("Dias", color="#00BFFF")
        ax.set_ylabel("Valor Relativo", color="#00BFFF")
        st.pyplot(fig)

    st.markdown("### Tabela de Dados Brutos")
    st.dataframe(df, use_container_width=True)

    if st.button("💾 SALVAR CSV E FINALIZAR", use_container_width=True):
        nome_arq = f"DATA_DD_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(os.path.join(st.session_state['pasta'], nome_arq), index=False, encoding='utf-8-sig')
        st.success("Dados Salvos!")
        time.sleep(1)
        st.session_state.clear(); st.rerun()
