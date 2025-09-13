import pandas as pd
import streamlit as st

class ClickBusAnalytics:
    """Classe para análises dos 3 desafios ClickBus com BigQuery"""

    def __init__(self, db):
        self.db = db
        # Garante que o nome completo da tabela seja usado nas queries
        self.clientes_table = f"`{db.project_id}.{db.dataset_id}.clientes`"
        self.compras_table = f"`{db.project_id}.{db.dataset_id}.compras`"
        self.viagens_table = f"`{db.project_id}.{db.dataset_id}.viagens`"
        self.trechos_table = f"`{db.project_id}.{db.dataset_id}.trechos`"

    def desafio_1_segmentacao(self) -> dict:
        """Desafio 1: Segmentação de Clientes (BigQuery)"""
        try:
            sql_segmentacao = f"""
            WITH cliente_stats AS (
                SELECT
                    c.id,
                    c.nome,
                    COUNT(co.id) as total_compras,
                    COALESCE(SUM(co.valor_total), 0) as valor_total_gasto,
                    MAX(co.data_compra) as ultima_compra,
                    DATE_DIFF(CURRENT_DATE(), DATE(MAX(co.data_compra)), DAY) as dias_ultima_compra
                FROM {self.clientes_table} c
                LEFT JOIN {self.compras_table} co ON c.id = co.cliente_id
                GROUP BY c.id, c.nome
            ),
            segmentacao AS (
                SELECT
                    *,
                    CASE
                        WHEN valor_total_gasto >= 2000 AND total_compras >= 10 THEN 'VIP'
                        WHEN valor_total_gasto >= 500 AND total_compras >= 5 THEN 'Frequente'
                        WHEN total_compras >= 1 AND dias_ultima_compra <= 90 THEN 'Ocasional'
                        ELSE 'Inativo'
                    END as segmento
                FROM cliente_stats
            )
            SELECT
                segmento,
                COUNT(*) as quantidade_clientes,
                AVG(valor_total_gasto) as valor_medio_gasto,
                AVG(total_compras) as media_compras
            FROM segmentacao
            GROUP BY segmento
            ORDER BY quantidade_clientes DESC
            """
            resultado = self.db.execute_safe_query(sql_segmentacao)
            return {"success": True, "data": resultado, "query": sql_segmentacao}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def desafio_2_previsao_compra(self) -> dict:
        """Desafio 2: Previsão de Próxima Compra (BigQuery)"""
        try:
            sql_previsao = f"""
            WITH cliente_comportamento AS (
                SELECT
                    c.id,
                    c.nome,
                    COUNT(co.id) as total_compras,
                    COALESCE(SUM(co.valor_total), 0) as valor_total,
                    DATE_DIFF(CURRENT_DATE(), DATE(MAX(co.data_compra)), DAY) as dias_ultima_compra
                FROM {self.clientes_table} c
                LEFT JOIN {self.compras_table} co ON c.id = co.cliente_id
                GROUP BY c.id, c.nome
                HAVING COUNT(co.id) > 0
            ),
            probabilidades AS (
                SELECT
                    *,
                    -- Lógica de probabilidade simplificada para BigQuery
                    GREATEST(0.1, LEAST(1.0,
                        (LEAST(1.0, total_compras / 10.0) * 0.4) +
                        (GREATEST(0.1, 1.0 - (dias_ultima_compra / 365.0)) * 0.4) +
                        (LEAST(1.0, valor_total / 1000.0) * 0.2)
                    )) as probabilidade_30dias
                FROM cliente_comportamento
            )
            SELECT
                id,
                nome,
                total_compras,
                valor_total,
                dias_ultima_compra,
                ROUND(probabilidade_30dias * 100, 2) as probabilidade_percentual
            FROM probabilidades
            WHERE probabilidade_30dias > 0.5
            ORDER BY probabilidade_30dias DESC
            LIMIT 20
            """
            resultado = self.db.execute_safe_query(sql_previsao)
            return {"success": True, "data": resultado, "query": sql_previsao}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def desafio_3_previsao_trecho(self) -> dict:
        """Desafio 3: Previsão de Próximo Trecho (BigQuery)"""
        try:
            sql_trechos = f"""
            WITH cliente_trechos AS (
                SELECT
                    c.id as cliente_id,
                    c.nome,
                    t.origem,
                    t.destino,
                    COUNT(*) as frequencia_trecho,
                    MAX(co.data_compra) as ultima_viagem_trecho,
                    ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY COUNT(*) DESC, MAX(co.data_compra) DESC) as rank_trecho
                FROM {self.clientes_table} c
                JOIN {self.compras_table} co ON c.id = co.cliente_id
                JOIN {self.viagens_table} v ON co.viagem_id = v.id
                JOIN {self.trechos_table} t ON v.trecho_id = t.id
                GROUP BY c.id, c.nome, t.origem, t.destino
            )
            SELECT
                cliente_id,
                nome,
                CONCAT(origem, ' → ', destino) as trecho_previsto,
                frequencia_trecho
            FROM cliente_trechos
            WHERE rank_trecho = 1
            ORDER BY frequencia_trecho DESC
            LIMIT 20
            """
            resultado = self.db.execute_safe_query(sql_trechos)
            return {"success": True, "data": resultado, "query": sql_trechos}
        except Exception as e:
            return {"success": False, "error": str(e)}