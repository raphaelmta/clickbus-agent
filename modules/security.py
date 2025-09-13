class ClickBusSecurityManager:
    """Gerenciador de segurança para consultas SQL"""
    
    # Configurações de segurança
    SECURITY_CONFIG = {
        "allowed_operations": ["SELECT"],
        "forbidden_keywords": [
            "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", 
            "CREATE", "GRANT", "REVOKE", "EXEC", "EXECUTE", "CALL",
            "MERGE", "REPLACE", "LOAD", "COPY", "BULK", "IMPORT"
        ],
        "max_rows": 10000,
        "timeout_seconds": 30
    }
    
    @staticmethod
    def validate_sql(sql_query: str) -> dict:
        """Valida se a consulta SQL é segura"""
        sql_upper = sql_query.upper().strip()
        
        # Verifica se está vazio
        if not sql_query.strip():
            return {"is_valid": False, "message": "Consulta SQL vazia"}
        
        # Verifica se começa com SELECT
        if not sql_upper.startswith("SELECT"):
            return {"is_valid": False, "message": "Apenas consultas SELECT são permitidas"}
        
        # Verifica palavras-chave proibidas
        for keyword in ClickBusSecurityManager.SECURITY_CONFIG["forbidden_keywords"]:
            if keyword in sql_upper:
                return {"is_valid": False, "message": f"Operação '{keyword}' não permitida"}
        
        # Verifica se tem LIMIT (adiciona se não tiver)
        if "LIMIT" not in sql_upper:
            sql_query += f" LIMIT {ClickBusSecurityManager.SECURITY_CONFIG['max_rows']}"
        
        return {"is_valid": True, "message": "Consulta válida", "sql": sql_query}
    
    @staticmethod
    def log_query(sql_query: str, user_info: dict = None):
        """Registra consulta para auditoria"""
        # Implementar logging se necessário
        pass
