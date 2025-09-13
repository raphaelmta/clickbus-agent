#!/bin/bash

echo "🚌 ClickBus Challenge 2025 - Agente Integrado Python"
echo "===================================================="

# Verificações de pré-requisitos
echo "🔍 Verificando pré-requisitos..."

# 1. Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado!"
    echo "📥 Instale Python 3.8+ e tente novamente"
    exit 1
fi
echo "✅ Python 3 encontrado: $(python3 --version)"

# 2. Verifica arquivo .env
if [ ! -f .env ]; then
    echo "❌ Arquivo .env não encontrado!"
    echo "📋 Copie .env.example para .env e configure suas credenciais"
    echo ""
    echo "Exemplo de configuração para BigQuery:"
    echo "GCP_PROJECT_ID=seu-projeto-gcp"
    echo "GOOGLE_APPLICATION_CREDENTIALS=/caminho/para/sua/chave.json"
    echo "OPENAI_API_KEY=sk-sua_chave_openai"
    exit 1
fi
echo "✅ Arquivo .env encontrado"

# 3. Verifica aplicação principal
if [ ! -f app.py ]; then
    echo "❌ Arquivo app.py não encontrado!"
    echo "📋 Certifique-se que o arquivo principal está na pasta"
    exit 1
fi
echo "✅ Aplicação principal encontrada"

# Configuração do ambiente Python
echo "🔧 Configurando ambiente Python..."

# 4. Cria ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# 5. Ativa ambiente virtual
echo "🔄 Ativando ambiente virtual..."
source venv/bin/activate

# 6. Instala dependências
echo "📥 Instalando dependências..."
pip install --upgrade pip
pip install -r requirements.txt

# 7. Testa configurações do BigQuery
echo "🗄️  Testando configurações..."
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()

# Verifica variáveis essenciais para o BigQuery
required_vars = ['GCP_PROJECT_ID', 'GOOGLE_APPLICATION_CREDENTIALS']
missing_vars = []

for var in required_vars:
    if not os.getenv(var):
        missing_vars.append(var)

if missing_vars:
    print(f'❌ Variáveis faltando no .env: {missing_vars}')
    exit(1)
else:
    print('✅ Configurações do BigQuery OK')

# Verifica OpenAI (opcional)
if os.getenv('OPENAI_API_KEY'):
    print('✅ OpenAI API Key configurada')
else:
    print('⚠️  OpenAI API Key não configurada (funcionalidade IA será limitada)')
"

if [ $? -ne 0 ]; then
    echo "❌ Erro nas configurações. Verifique o arquivo .env"
    exit 1
fi

# 8. Inicia aplicação Streamlit
echo "🚀 Iniciando aplicação Streamlit..."
echo "🌐 Acesse: http://localhost:8501"
echo "⏹️  Para parar: Ctrl+C"
echo ""

streamlit run app.py --server.port 8501 --server.address localhost

echo "✅ Aplicação finalizada!"