import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. Configurações Iniciais e Sessão
if 'rodada' not in st.session_state:
    st.session_state.rodada = 0
    st.session_state.atrasos = [0, 5, 10, 30, 60] # Segundos no deserto
    st.session_state.v_atrasado = 10.0
    st.session_state.v_imediato = 5.0
    st.session_state.ajuste = 2.5
    st.session_state.tentativa_no_bloco = 0
    st.session_state.dados = [] # Para a tabela final

def calcular_auc(atrasos, pontos):
    # Normalização e cálculo da área (Regra do Trapézio)
    x = np.array(atrasos) / max(atrasos)
    y = np.array(pontos) / max(pontos)
    return np.trapz(y, x)

st.title("🌵 Sobrevivência no Deserto: O Teste")

# 2. Lógica do Jogo
if st.session_state.rodada < len(st.session_state.atrasos):
    atraso_atual = st.session_state.atrasos[st.session_state.rodada]
    
    st.subheader(f"Nível {st.session_state.rodada + 1}: O custo da espera é {atraso_atual}s")
    st.write(f"Sua energia atual permite buscar recursos. O que você prefere?")

    col1, col2 = st.columns(2)
    
    with col1:
        if st.button(f"💧 {st.session_state.v_imediato:.2f}L AGORA (Rápido)"):
            st.session_state.v_imediato -= st.session_state.ajuste
            st.session_state.tentativa_no_bloco += 1
            st.rerun()

    with col2:
        if st.button(f"🏺 {st.session_state.v_atrasado:.2f}L DEPOIS (Esperar {atraso_atual}s)"):
            # Simulação lúdica da espera
            if atraso_atual > 0:
                with st.spinner('Enfrentando o calor...'):
                    import time
                    time.sleep(1) # Simulação curta para teste, aumente se quiser realismo
            
            st.session_state.v_imediato += st.session_state.ajuste
            st.session_state.tentativa_no_bloco += 1
            st.rerun()

    # Após 5 tentativas, definimos o ponto de indiferença para este atraso
    if st.session_state.tentativa_no_bloco >= 5:
        st.session_state.dados.append({
            "Atraso (s)": atraso_atual,
            "Ponto de Indiferença": st.session_state.v_imediato
        })
        st.session_state.rodada += 1
        st.session_state.v_imediato = 5.0
        st.session_state.ajuste = 2.5
        st.session_state.tentativa_no_bloco = 0
        st.rerun()

# 3. Resultados e Tabela
else:
    st.success("🎉 Experimento Concluído!")
    df = pd.DataFrame(st.session_state.dados)
    
    # Exibir Tabela
    st.subheader("📋 Dados Coletados")
    st.table(df)

    # Cálculo da AUC
    auc_val = calcular_auc(df["Atraso (s)"], df["Ponto de Indiferença"])
    st.metric("Área Sobre a Curva (AUC)", f"{auc_val:.3f}")

    # Gráfico da Curva
    fig, ax = plt.subplots()
    ax.plot(df["Atraso (s)"], df["Ponto de Indiferença"], marker='o', linestyle='-', color='orange')
    ax.fill_between(df["Atraso (s)"], df["Ponto de Indiferença"], alpha=0.2, color='orange')
    ax.set_xlabel("Atraso (Tempo de Exposição)")
    ax.set_ylabel("Valor Subjetivo (L de Água)")
    ax.set_title("Curva de Desconto Comportamental")
    st.pyplot(fig)

    if st.button("Reiniciar Experimento"):
        for key in st.session_state.keys():
            del st.session_state[key]
        st.rerun()
