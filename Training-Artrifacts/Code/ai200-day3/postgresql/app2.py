import psycopg2
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="Key",  # Replace with your actual Azure OpenAI API key
    api_version="2024-02-01",
    azure_endpoint="https://makarandbhoir-0186-resource.openai.azure.com"  # Replace with your actual Azure OpenAI endpoint
)

#question = "How can I securely store passwords?"
question = "How can i have schemaless database in azure?"

response = client.embeddings.create(
    model="text-embedding-3-small",
    input=question
)

query_vector = response.data[0].embedding

vector_string = "[" + ",".join(map(str, query_vector)) + "]"

conn = psycopg2.connect(
    host="infosys-postgresql.postgres.database.azure.com",
    database="postgres",
    user="makarand",
    password="Key",
    sslmode="require"
)

cursor = conn.cursor()

cursor.execute(
    """
    SELECT
        service_name,
        description,
        embedding <=> %s::vector AS distance
    FROM knowledgebase
    ORDER BY embedding <=> %s::vector
    LIMIT 1
    """,
    (vector_string, vector_string)
)

for row in cursor.fetchall():
    print(row)

cursor.close()
conn.close()