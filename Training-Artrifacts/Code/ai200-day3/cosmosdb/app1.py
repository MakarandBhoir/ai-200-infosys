from openai import AzureOpenAI

client = AzureOpenAI(
    api_key="Key",  # Replace with your actual Azure OpenAI API key
    api_version="2024-02-01",
    azure_endpoint="https://makarandbhoir-0186-resource.openai.azure.com"  # Replace with your actual Azure OpenAI endpoint
)

response = client.embeddings.create(
    model="text-embedding-3-small",
    input="portable computer for work trips"
)

embedding = response.data[0].embedding

print(len(embedding))
print(embedding)  # Print the first 10 dimensions of the embedding