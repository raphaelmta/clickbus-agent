import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import logging
from google.oauth2 import service_account
from pathlib import Path

# --- Carrega variáveis de ambiente de forma robusta ---
dotenv_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClickBusDatabase:
    """Classe para gerenciar conexões e operações com Google BigQuery"""

    def __init__(self):
        """Inicializa a conexão com o BigQuery"""
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.credentials_path_str = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        self.dataset_id = 'clickbus_chalenge' # Nome do seu dataset
        
        base_dir = Path(__file__).resolve().parent.parent
        self.credentials_path = base_dir / self.credentials_path_str

        if not self.project_id or not self.credentials_path_str:
            raise ValueError("Credenciais GCP_PROJECT_ID ou GOOGLE_APPLICATION_CREDENTIALS não encontradas no .env")

        self.database_url = f"bigquery://{self.project_id}/{self.dataset_id}"
        self.engine = None
        self._init_engine()

        logger.info("ClickBusDatabase para BigQuery inicializado")

    def _init_engine(self):
        """Inicializa o engine SQLAlchemy com configurações para BigQuery"""
        try:
            self.engine = create_engine(
                self.database_url,
                credentials_path=str(self.credentials_path),
                location="us-south1",
                echo=False
            )

            if self.test_connection():
                logger.info("✅ Conexão com BigQuery estabelecida com sucesso")
            else:
                logger.warning("⚠️ Falha na conexão inicial com BigQuery")

        except Exception as e:
            logger.error(f"❌ Erro ao inicializar engine do BigQuery: {e}")
            self.engine = None

    def test_connection(self):
        """Testa a conexão com o BigQuery"""
        if not self.engine:
            return False
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1 as test"))
                test_value = result.fetchone()
                return test_value and test_value[0] == 1
        except Exception as e:
            logger.error(f"Erro no teste de conexão com BigQuery: {e}")
            return False

    def list_tables(self):
        """Lista todas as tabelas no dataset padrão"""
        if not self.test_connection():
            return []
        try:
            query = f"SELECT table_name FROM `{self.project_id}.{self.dataset_id}`.INFORMATION_SCHEMA.TABLES ORDER BY table_name"
            with self.engine.connect() as conn:
                result = conn.execute(text(query))
                return [row[0] for row in result.fetchall()]
        except Exception as e:
            logger.error(f"Erro ao listar tabelas no BigQuery: {e}")
            return []

    def execute_safe_query(self, query, params=None, limit=1000):
        """Executa uma query SELECT de forma segura no BigQuery"""
        if not self.test_connection():
            raise Exception("Não há conexão com o BigQuery")

        query_upper = query.strip().upper()
        # --- CORREÇÃO AQUI ---
        # Agora a verificação permite que a query comece com SELECT ou WITH
        if not (query_upper.startswith('SELECT') or query_upper.startswith('WITH')):
            raise Exception("Apenas consultas SELECT são permitidas")

        try:
            with self.engine.connect() as conn:
                if 'LIMIT' not in query_upper:
                    query += f" LIMIT {limit}"
                result = conn.execute(text(query), params or {})
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                logger.info(f"Query executada no BigQuery com sucesso: {len(df)} registros retornados")
                return df
        except Exception as e:
            logger.error(f"Erro na execução da query no BigQuery: {e}")
            raise Exception(f"Erro na execução: {str(e)}")

    def close(self):
        """Fecha a conexão com o banco"""
        if self.engine:
            self.engine.dispose()
            logger.info("Conexão com BigQuery fechada")