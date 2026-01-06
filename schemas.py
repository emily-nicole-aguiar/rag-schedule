# schemas.py
"""
Definições dos documentos de schema para enriquecimento do ChromaDB.
Cada documento representa uma tabela com descrição, colunas e relacionamentos.
"""

SCHEMA_DOCUMENTS = [
    {
        "id": "table_TabelaOriginal",
        "content": """
        Tabela: TabelaOriginal. 
        Descrição: Tabela principal (fato) que registra cada entrega de um modelo em um país. Use esta tabela para perguntas sobre quantidades, datas e status.
        Colunas: 
        - Modelo (TEXTO): O nome do modelo do item entregue. Ex: 'ModeloX', 'ProdutoY'.
        - País (TEXTO): O país de destino da entrega. Mapeie nomes em português para inglês (ex: Brasil -> 'Brazil', França -> 'France').
        - Data_Entrega (DATA): A data exata em que a entrega foi realizada. Use funções como YEAR() e MONTH() para agregar por período.
        - Status (TEXTO): A situação atual da entrega. Valores comuns: 'Done', 'Completed', 'Analysis'.
        - id_operadora (INTEIRO): Chave estrangeira que identifica a operadora. Use esta coluna para conectar com a tabela 'CadastroOperadoras'.
        
        RELACIONAMENTOS:
        - Para saber o NOME da operadora, faça um JOIN com a tabela 'CadastroOperadoras' usando: TabelaOriginal.id_operadora = CadastroOperadoras.id.
        """
    },
    {
        "id": "table_CadastroOperadoras",
        "content": """
        Tabela: CadastroOperadoras.
        Descrição: Tabela de cadastro (dimensão) com os nomes das operadoras de logística.
        Colunas:
        - id (INTEIRO): Chave primária única da operadora.
        - nome_operadora (TEXTO): O nome comercial da operadora. Ex: 'LogiFast', 'RapidTrans', 'EntregaGlobal'.
        
        RELACIONAMENTOS:
        - Esta tabela se conecta à 'TabelaOriginal' pela coluna 'id'. Use-a para buscar o nome da operadora a partir de um 'id_operadora'.
        """
    },
    {
        "id": "table_GraduateEmployment",
        "content": """
        Tabela: GraduateEmployment.
        Descrição: Contém dados anuais sobre o emprego de graduados em Singapura, incluindo taxas de emprego e salários por universidade e curso.
        Colunas:
        - year (INTEIRO): Ano da pesquisa.
        - university (TEXTO): Nome da universidade.
        - degree (TEXTO): Nome do curso/graduação.
        - employment_rate_overall (NUMÉRICO): Taxa de emprego geral (de 0 a 100).
        - basic_monthly_mean (NUMÉRICO): Salário mensal básico médio.
        - gross_monthly_median (NUMÉRICO): Mediana do salário mensal bruto.
        """
    }
]