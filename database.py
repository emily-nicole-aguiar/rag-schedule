# database.py
"""
Módulo para gerenciamento do ChromaDB: população de schemas e consultas RAG com cache semântico.
"""

import time
from config import SCHEMA_COLLECTION, HISTORY_COLLECTION
from schemas import SCHEMA_DOCUMENTS


class ChromaManager:
    """Classe para gerenciar operações no ChromaDB, incluindo população e consultas."""

    @staticmethod
    def populate_schemas():
        """Popula o ChromaDB com schemas se ainda não estiver populado."""
        existing = SCHEMA_COLLECTION.count()
        if existing > 0:
            print(f"⚠️ ChromaDB (schema) já possui {existing} documentos. Pular população.")
            return

        documents = [doc["content"] for doc in SCHEMA_DOCUMENTS]
        ids = [doc["id"] for doc in SCHEMA_DOCUMENTS]

        SCHEMA_COLLECTION.add(documents=documents, ids=ids)
        print("✅ Schemas enriquecidos adicionados ao ChromaDB.")

    @staticmethod
    def query_rag_with_cache(user_question, n_results=3, cache_threshold=0.15):
        """Consulta RAG nos schemas e histórico, com verificação de cache semântico."""
        # Busca no histórico por pergunta similar
        history_results = HISTORY_COLLECTION.query(
            query_texts=[user_question],
            n_results=1,
            include=["documents", "distances"]
        )

        cached_sql = None
        if (history_results["documents"] and 
            len(history_results["documents"][0]) > 0 and 
            history_results["distances"] and 
            len(history_results["distances"][0]) > 0 and 
            history_results["distances"][0][0] < cache_threshold):
            print(f"🔍 Encontrada pergunta similar no histórico (distância: {history_results['distances'][0][0]:.3f}). Ativando cache.")
            history_doc = history_results["documents"][0][0]
            if "SQL:" in history_doc:
                cached_sql = history_doc.split("SQL:")[1].split("\n")[0].strip()
                return "", cached_sql

        # Busca nos schemas
        schema_results = SCHEMA_COLLECTION.query(query_texts=[user_question], n_results=n_results)
        schema_relevant = "\n".join(schema_results["documents"][0]) if schema_results["documents"] else ""

        # Contexto do histórico recente
        history_context_docs = HISTORY_COLLECTION.query(query_texts=[user_question], n_results=1)
        history_relevant = "\n".join(history_context_docs["documents"][0]) if history_context_docs["documents"] else "Nenhum histórico relevante."

        full_context = f"Schema relevante:\n{schema_relevant}\n\nExemplo de pergunta/SQL recente:\n{history_relevant}"
        return full_context, None

    @staticmethod
    def store_history(user_question, sql_query):
        """Armazena o par pergunta/SQL no histórico do ChromaDB."""
        import datetime
        history_doc = f"Pergunta: {user_question}\nSQL: {sql_query}"
        history_id = f"query_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        HISTORY_COLLECTION.add(documents=[history_doc], ids=[history_id])
        print(f"🧠 Histórico salvo (ID: {history_id})")