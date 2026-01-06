# sql_handler.py
"""
Módulo unificado para geração de SQL via Gemini (com segurança) e execução/tratamento de resultados.
Integra funcionalidades de sql_generator.py e executor.py.
"""

import pandas as pd
import json
from config import MODEL, ENGINE


class SQLHandler:
    """Classe unificada para gerenciar geração, execução e processamento de SQL."""

    @staticmethod
    def generate_sql(user_question, relevant_context):
        """Gera SQL usando o modelo Gemini com prompt otimizado."""
        prompt = f"""
        Você é um especialista em gerar código T-SQL para SQL Server.
        Sua tarefa é gerar uma ÚNICA query SQL válida baseada na pergunta do usuário e no contexto do schema fornecido.

        <instruções>
        1.  Use APENAS as tabelas e colunas descritas no contexto.
        2.  Preste atenção especial às seções de RELACIONAMENTOS para criar JOINs corretos quando necessário.
        3.  Mapeie nomes em português para seus equivalentes em inglês (ex: França -> 'France', Brasil -> 'Brazil').
        4.  Responda APENAS com o código SQL, sem explicações, comentários ou formatação ```sql.
        </instruções>

        <contexto_schema>
        {relevant_context}
        </contexto_schema>

        <pergunta_usuario>
        {user_question}
        </pergunta_usuario>

        SQL Gerado:
        """

        try:
            response = MODEL.generate_content(prompt)
            sql_query = response.text.strip()
            # Limpeza de markdown
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]
            return sql_query.strip()
        except Exception as e:
            print(f"❌ Erro na API Gemini (generate_sql): {str(e)}")
            return "SELECT 'Erro ao gerar SQL' AS Error;"

    @staticmethod
    def generate_safe_sql(user_question, relevant_context):
        """Gera SQL com verificações de segurança: bloqueia comandos perigosos e adiciona limite."""
        raw_sql = SQLHandler.generate_sql(user_question, relevant_context)

        # Bloqueio de comandos perigosos
        forbidden_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "TRUNCATE", "ALTER", "CREATE", "EXEC"]
        for keyword in forbidden_keywords:
            if keyword in raw_sql.upper():
                print(f"⚠️ ALERTA DE SEGURANÇA: SQL bloqueado por conter '{keyword}': {raw_sql}")
                return "SELECT 'Comando não permitido detectado. Apenas consultas SELECT são autorizadas.' AS SecurityError;"

        # Adição de TOP 1000 se necessário
        if "SELECT" in raw_sql.upper() and "LIMIT" not in raw_sql.upper() and "TOP" not in raw_sql.upper():
            raw_sql = raw_sql.replace("SELECT", "SELECT TOP 1000", 1)
            print("🛡️ Adicionado 'TOP 1000' por segurança à query.")

        return raw_sql

    @staticmethod
    def execute_sql(sql_query):
        """Executa o SQL no engine e retorna resultados em JSON truncados se necessário."""
        try:
            df = pd.read_sql(sql_query, ENGINE)
            if len(df) > 50:
                json_results = df.head(50).to_json(orient='records', indent=2) + f"\n... (resultados truncados, mostrando 50 de {len(df)} registros)"
            else:
                json_results = df.to_json(orient='records', indent=2)
            return json_results
        except Exception as e:
            return json.dumps({"error": str(e)}, indent=2)

    @staticmethod
    def treat_response(sql_results, user_question):
        """Processa os resultados JSON via Gemini para gerar resposta amigável em PT."""
        if len(sql_results) > 1500:
            sql_results = sql_results[:1500] + "\n... (dados truncados)"

        prompt = f"""
        Com base nos seguintes dados em formato JSON, responda à pergunta do usuário de forma clara e concisa em português.
        - Se os dados forem uma lista, resuma os principais pontos ou os top 5 resultados.
        - Se houver uma mensagem de erro, explique o erro de forma amigável.
        - Não mencione que os dados vieram de um JSON ou SQL. Apenas apresente a resposta.

        <dados_json>
        {sql_results}
        </dados_json>

        <pergunta_original>
        {user_question}
        </pergunta_original>

        Resposta final:
        """
        try:
            response = MODEL.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"❌ Erro na API Gemini (treat_response): {str(e)}")
            return f"Houve um problema ao processar os resultados. Dados brutos: {sql_results}"