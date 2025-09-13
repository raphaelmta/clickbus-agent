import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
import pandas as pd

# --- Carrega variáveis de ambiente de forma robusta ---
dotenv_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

class ClickBusAIAgent:
    """Agente de IA para consultas e explicações"""

    def __init__(self, project_id: str, dataset_id: str):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY não encontrada no arquivo .env")

        self.client = OpenAI(api_key=api_key)
        self.project_id = project_id
        self.dataset_id = dataset_id

    def generate_sql_from_natural_language(self, query: str) -> dict:
        """Gera SQL a partir de linguagem natural para BigQuery"""
        system_prompt = f"""
        Você é um especialista em Google BigQuery SQL.
        O ID do projeto é `{self.project_id}` e o dataset é `{self.dataset_id}`.
        SEMPRE use o nome completo da tabela no formato `{self.project_id}.{self.dataset_id}.nome_da_tabela`.
        Exemplo: SELECT * FROM `{self.project_id}.{self.dataset_id}.clientes` LIMIT 10;
        REGRAS: APENAS consultas SELECT. Limite os resultados a 100 registros.
        Responda APENAS com JSON no formato: {{"query": "SQL_QUERY_HERE"}}
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Gere uma consulta SQL para: '{query}'"}
                ],
                temperature=0.0,
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)
            return {"sql": result.get("query", ""), "success": True}
        except Exception as e:
            return {"sql": "", "explanation": f"Erro ao gerar consulta: {str(e)}", "success": False}

    def generate_explanation(self, df: pd.DataFrame, user_query: str) -> str:
        """Gera uma explicação sobre os resultados de uma query."""
        if df.empty:
            return "A consulta não retornou dados, então não há insights para gerar."

        # Pega uma amostra dos dados para enviar à IA
        sample = df.head(10).to_string()
        
        system_prompt = f"""
        Você é um analista de dados sênior da ClickBus. Sua tarefa é explicar os resultados de uma consulta de forma clara e concisa para um executivo.
        A pergunta original do usuário foi: "{user_query}"
        Os dados resultantes (amostra) são:
        {sample}
        
        Analise os dados e forneça um resumo inteligente em 1 ou 2 parágrafos. Destaque os principais insights.
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                ],
                temperature=0.5,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Não foi possível gerar a explicação: {str(e)}"