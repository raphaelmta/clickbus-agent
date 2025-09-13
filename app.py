import streamlit as st
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path

# --- Carrega variáveis de ambiente de forma robusta ---
dotenv_path = Path(__file__).resolve().parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

# --- Configuração da Página ---
st.set_page_config(page_title="ClickBus Analytics", page_icon="🚌", layout="wide")

# --- CSS Personalizado ---
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #FF6B35 0%, #F7931E 100%); padding: 1rem;
        border-radius: 10px; color: white; text-align: center; margin-bottom: 2rem;
    }
    .stSpinner > div { text-align: center; }
    .stCodeBlock, .stDataFrame { margin-top: 1rem; }
    .explanation-box {
        background-color: #f0f2f6;
        border-left: 5px solid #FF6B35;
        padding: 1rem;
        margin-top: 1.5rem;
        border-radius: 5px;
        color: #333;
        text-align: justify; 
    }
</style>
""", unsafe_allow_html=True)

# --- Funções de Inicialização (Cache para performance) ---
@st.cache_resource
def init_database():
    try:
        from modules.database import ClickBusDatabase
        db = ClickBusDatabase()
        if db.test_connection():
            return db
    except Exception as e:
        st.error(f"❌ Falha na conexão com BigQuery: {e}")
    return None

@st.cache_resource
def init_ai_agent():
    try:
        from modules.ai_agent import ClickBusAIAgent
        project_id = os.getenv('GCP_PROJECT_ID')
        dataset_id = 'clickbus_chalenge'
        return ClickBusAIAgent(project_id=project_id, dataset_id=dataset_id)
    except Exception as e:
        st.warning(f"⚠️ IA indisponível: {e}")
    return None

@st.cache_resource
def init_analytics(_db):
    if _db:
        from modules.analytics import ClickBusAnalytics
        return ClickBusAnalytics(_db)
    return None

# --- Funções de Página ---
def page_ai_queries(ai_agent, db):
    st.header("🤖 Consultas Inteligentes com IA")
    user_query = st.text_area("Faça uma pergunta em linguagem natural sobre os dados:", height=100)

    if st.button("Executar Consulta", type="primary"):
        if user_query.strip() and db and ai_agent:
            with st.spinner("1/3 - Gerando consulta SQL..."):
                res_ia = ai_agent.generate_sql_from_natural_language(user_query)
            
            if res_ia.get("success"):
                sql_query = res_ia.get("sql")
                st.code(sql_query, language='sql')
                
                try:
                    with st.spinner("2/3 - Executando no BigQuery..."):
                        df = db.execute_safe_query(sql_query)
                    
                    st.dataframe(df, use_container_width=True)
                    
                    if not df.empty:
                        with st.spinner("3/3 - Gerando explicação..."):
                            explanation = ai_agent.generate_explanation(df, user_query)
                            st.markdown(f'<div class="explanation-box">💡 **Explicação:**<br>{explanation}</div>', unsafe_allow_html=True)
                    else:
                        st.info("A consulta não retornou dados.")
                except Exception as e:
                    st.error(f"Erro ao executar no BigQuery: {e}")
            else:
                st.error(f"Falha ao gerar SQL: {res_ia.get('explanation')}")

def page_desafios(analytics_agent, ai_agent, desafio_func, title, description):
    st.header(title)
    st.markdown(description)

    if st.button(f"Executar Análise do {title}", type="primary"):
        if analytics_agent and ai_agent:
            with st.spinner("1/3 - Preparando a consulta do desafio..."):
                result = desafio_func()

            if result.get("success"):
                sql_query = result.get("query")
                st.code(sql_query, language='sql')

                with st.spinner("2/3 - Executando no BigQuery..."):
                    df = result.get("data")
                
                st.dataframe(df, use_container_width=True)
                
                if not df.empty:
                    with st.spinner("3/3 - Gerando explicação..."):
                        explanation = ai_agent.generate_explanation(df, title)
                        st.markdown(f'<div class="explanation-box">💡 **Explicação:**<br>{explanation}</div>', unsafe_allow_html=True)
                else:
                    st.info("A análise não retornou dados.")
            else:
                st.error(f"Erro na análise: {result.get('error')}")

# --- Aplicação Principal ---
def main():
    st.markdown('<div class="main-header"><h1>🚌 ClickBus Analytics Suite</h1></div>', unsafe_allow_html=True)

    # Inicializa os módulos
    db = init_database()
    ai_agent = init_ai_agent()
    analytics_agent = init_analytics(db)

    # Sidebar para navegação e status
    st.sidebar.title("🧭 Navegação")
    page = st.sidebar.radio("Selecione a análise:", [
        "🤖 Consultas com IA",
        "🎯 Desafio 1: Segmentação",
        "🔮 Desafio 2: Previsão de Compra",
        "🗺️ Desafio 3: Previsão de Trecho"
    ])
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔧 Status do Sistema")
    st.sidebar.success("✅ BigQuery Conectado" if db else "❌ BigQuery Desconectado")
    st.sidebar.success("✅ IA Disponível" if ai_agent else "⚠️ IA Indisponível")

    # Roteamento de páginas
    if not db or not ai_agent:
        st.warning("Aguardando conexão com o BigQuery e disponibilidade da IA para continuar.")
        return

    if page == "🤖 Consultas com IA":
        page_ai_queries(ai_agent, db)
    elif page == "🎯 Desafio 1: Segmentação":
        page_desafios(analytics_agent, ai_agent, analytics_agent.desafio_1_segmentacao, 
                      "🎯 Desafio 1: Segmentação de Clientes",
                      "Esta análise segmenta os clientes em categorias (VIP, Frequente, Ocasional, Inativo) com base no histórico de compras.")
    elif page == "🔮 Desafio 2: Previsão de Compra":
        page_desafios(analytics_agent, ai_agent, analytics_agent.desafio_2_previsao_compra,
                      "🔮 Desafio 2: Previsão de Compra",
                      "Calcula uma pontuação de probabilidade de compra para os clientes nos próximos 30 dias, destacando os mais propensos a comprar novamente.")
    elif page == "🗺️ Desafio 3: Previsão de Trecho":
        page_desafios(analytics_agent, ai_agent, analytics_agent.desafio_3_previsao_trecho,
                      "🗺️ Desafio 3: Previsão de Próximo Trecho",
                      "Prevê o próximo trecho de viagem mais provável para cada cliente com base em seu histórico de viagens mais frequente.")

if __name__ == "__main__":
    main()