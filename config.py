# config.py
"""
Configurações iniciais do sistema RAG-SQL.
Inclui carregamento de variáveis de ambiente, configuração do Gemini, engine SQL e ChromaDB.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai
from sqlalchemy import create_engine
import chromadb
from chromadb.utils import embedding_functions

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("Defina GEMINI_API_KEY no .env ou como variável de ambiente!")

genai.configure(api_key=GEMINI_API_KEY)
MODEL = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config=genai.types.GenerationConfig(
        max_output_tokens=2048,
        temperature=0.1
    )
)

SERVER = "EMILYNICOLE"
DATABASE = "datasets"
engine_str = f"mssql+pyodbc://@{SERVER}/{DATABASE}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
ENGINE = create_engine(engine_str)

CHROMA_CLIENT = chromadb.PersistentClient(path="./chroma_db")
EMBEDDING_FN = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="modelos/all-MiniLM-L6-v2"
)

SCHEMA_COLLECTION = CHROMA_CLIENT.get_or_create_collection(
    name="schema_collection_v3_enriched",
    embedding_function=EMBEDDING_FN
)

HISTORY_COLLECTION = CHROMA_CLIENT.get_or_create_collection(
    name="history_collection_v3",
    embedding_function=EMBEDDING_FN
)