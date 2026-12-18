import os
from dotenv import load_dotenv

load_dotenv()   # load .env first so the connection string is available locally

# --- OpenTelemetry -> Application Insights -------------------------------------
# Must run BEFORE Flask is imported so requests are auto-traced. Uses the
# APPLICATIONINSIGHTS_CONNECTION_STRING app setting (App Service sets it for you
# when Application Insights is enabled). Skipped locally if it is not set.
if os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"):
    from azure.monitor.opentelemetry import configure_azure_monitor
    configure_azure_monitor()
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

tracer = trace.get_tracer("semantic-search")
# --------------------------------------------------------------------------------

from flask import Flask, render_template, request, jsonify
from openai import AzureOpenAI
from azure.cosmos import CosmosClient

import config

app = Flask(__name__)

# Clients are created once at startup (secrets are read through config.get_secret)
openai_client = AzureOpenAI(
    api_key=config.AZURE_OPENAI_API_KEY(),
    api_version="2024-02-01",
    azure_endpoint=config.AZURE_OPENAI_ENDPOINT(),
)
cosmos_client = CosmosClient(config.COSMOS_ENDPOINT(), config.COSMOS_KEY())
container = (
    cosmos_client.get_database_client(config.COSMOS_DATABASE)
    .get_container_client(config.COSMOS_CONTAINER)
)

VECTOR_SQL = """
    SELECT TOP @top
        c.id, c.name, c.category, c.description,
        VectorDistance(c.embedding, @emb) AS SimilarityScore
    FROM c
    ORDER BY VectorDistance(c.embedding, @emb)
"""


def semantic_search(query: str, top: int = 5):
    with tracer.start_as_current_span("semantic_search") as span:
        span.set_attribute("search.query_length", len(query))   # length only - no raw user text
        span.set_attribute("search.top", top)

        # Step 1: turn the query into an embedding (Azure OpenAI)
        with tracer.start_as_current_span("openai.embedding") as s1:
            s1.set_attribute("gen_ai.request.model", config.EMBEDDING_DEPLOYMENT)
            embedding = openai_client.embeddings.create(
                model=config.EMBEDDING_DEPLOYMENT, input=query
            ).data[0].embedding

        # Step 2: vector search in Cosmos DB
        with tracer.start_as_current_span("cosmos.vector_search") as s2:
            s2.set_attribute("db.system", "cosmosdb")
            s2.set_attribute("db.name", config.COSMOS_DATABASE)
            s2.set_attribute("db.collection.name", config.COSMOS_CONTAINER)
            items = list(container.query_items(
                query=VECTOR_SQL,
                parameters=[
                    {"name": "@top", "value": top},
                    {"name": "@emb", "value": embedding},
                ],
                enable_cross_partition_query=True,
            ))
            s2.set_attribute("search.result_count", len(items))

        span.set_attribute("search.result_count", len(items))
        return items


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Please enter a search query."}), 400
    try:
        top = max(1, min(int(request.args.get("top", 5)), 20))
        return jsonify({"query": query, "results": semantic_search(query, top)})
    except Exception as e:
        span = trace.get_current_span()          # the Flask request span
        span.record_exception(e)                 # shows up under Exceptions in App Insights
        span.set_status(Status(StatusCode.ERROR, str(e)))
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
