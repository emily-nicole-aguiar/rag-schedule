# app.py
"""
Módulo principal unificado: orquestração da pipeline RAG-SQL e execução de testes/exemplos.
Integra funcionalidades de pipeline.py e main.py.
Execute este arquivo para testar o sistema.
"""

import time
from database import ChromaManager
from sql_handler import SQLHandler


def time_it(func, *args, **kwargs):
    """Função auxiliar para medir tempo de execução."""
    start = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed = time.perf_counter() - start
    print(f"⏱️  {func.__name__:<25} levou {elapsed:.2f}s")
    return result


class RAGPipeline:
    """Classe principal para executar a pipeline RAG-SQL completa."""

    @staticmethod
    def run(user_question):
        """Executa a pipeline completa para uma pergunta do usuário."""
        print("\n" + "="*50)
        print(f"🚀 Iniciando pipeline para a pergunta: '{user_question}'")
        print("="*50)

        # 1. Consulta RAG e cache
        relevant_context, cached_sql = time_it(ChromaManager.query_rag_with_cache, user_question)

        if cached_sql:
            print("⚡ Cache Semântico Ativado! Reutilizando SQL.")
            sql_query = cached_sql
        else:
            print("🧠 Cache não ativado. Gerando novo SQL com segurança.")
            # 2. Geração de SQL seguro
            sql_query = time_it(SQLHandler.generate_safe_sql, user_question, relevant_context)

        print(f"💬 SQL a ser executado: {sql_query}")

        # 3. Execução do SQL
        results = time_it(SQLHandler.execute_sql, sql_query)
        
        # 4. Tratamento da resposta
        final_answer = time_it(SQLHandler.treat_response, results, user_question)

        # 5. Armazenamento no histórico (apenas se novo)
        if not cached_sql and "Error" not in sql_query:
            time_it(ChromaManager.store_history, user_question, sql_query)
        
        return final_answer


if __name__ == "__main__":
    # Popula o ChromaDB na primeira execução
    ChromaManager.populate_schemas()

    # Teste 1: Pergunta que requer JOIN
    question1 = "Quais os 5 modelos mais entregues pela operadora Movistar no Brasil?"
    answer1 = RAGPipeline.run(question1)
    print(f"\n✅ Resposta Final 1:\n{answer1}")

    # Teste 2: Pergunta simples sobre outra tabela
    question2 = "Qual universidade teve a maior média de notas em 2013?"
    answer2 = RAGPipeline.run(question2)
    print(f"\n✅ Resposta Final 2:\n{answer2}")
    
    # Teste 3: Pergunta similar para testar cache
    question3 = "qual a universidade com maior desempenho em 2019?"
    answer3 = RAGPipeline.run(question3)
    print(f"\n✅ Resposta Final 3 (do cache):\n{answer3}")