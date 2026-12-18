from openai import AzureOpenAI
import psycopg2

# Azure OpenAI
client = AzureOpenAI(
    api_key="Key",  # Replace with your actual Azure OpenAI API key
    api_version="2024-02-01",
    azure_endpoint="https://makarandbhoir-0186-resource.openai.azure.com"  # Replace with your actual Azure OpenAI endpoint
)

# PostgreSQL Connection
conn = psycopg2.connect(
    host="infosys-postgresql.postgres.database.azure.com",
    database="postgres",
    user="makarand",
    password="Key",
    sslmode="require"
)

cursor = conn.cursor()

# Sample Documents
documents = [
    (
        "Key Vault",
        "Azure Key Vault stores secrets securely"
    ),
    (
        "Blob Storage",
        "Azure Blob Storage stores files and images"
    ),
    (
        "App Service",
        "Azure App Service hosts web applications"
    ),
    (
        "Virtual Machines",
        "Azure Virtual Machines provide compute resources"
    ),
    (
        "Cosmos DB",
        "Azure Cosmos DB is a NoSQL database"
    )
]

for service_name, description in documents:

    # Generate Embedding
    response = client.embeddings.create(
        model="text-embedding-3-small",  # your deployment name
        input=description
    )

    embedding = response.data[0].embedding

    # Convert list to pgvector format
    vector_string = "[" + ",".join(map(str, embedding)) + "]"

    cursor.execute(
        """
        INSERT INTO knowledgebase
        (service_name, description, embedding)
        VALUES (%s, %s, %s)
        """,
        (
            service_name,
            description,
            vector_string
        )
    )

    print(f"Inserted: {service_name}")

conn.commit()

cursor.close()
conn.close()

print("All records inserted successfully.")