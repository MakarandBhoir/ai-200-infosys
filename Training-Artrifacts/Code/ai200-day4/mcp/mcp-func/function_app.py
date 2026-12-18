import json
import logging
import os

import azure.functions as func
from azure.servicebus import ServiceBusClient, ServiceBusMessage
from azure.cosmos import CosmosClient
from openai import AzureOpenAI

app = func.FunctionApp()

# ---------------------------------------------------------------
# Sample product catalog (same style as the RetailDB dataset)
# ---------------------------------------------------------------
PRODUCTS = {
    "101": {"id": "101", "category": "Laptop", "name": "Surface Laptop 6", "description": "Lightweight business laptop"},
    "102": {"id": "102", "category": "Phone", "name": "Samsung Galaxy S25", "description": "Android smartphone with AI features"},
    "103": {"id": "103", "category": "Tablet", "name": "iPad Air", "description": "Portable tablet for productivity and creativity"},
    "122": {"id": "122", "category": "Laptop", "name": "ThinkPad X1", "description": "Durable laptop for business travelers"},
}

# ---------------------------------------------------------------
# Tool 1: get_product  -> MCP clients (Copilot, Claude, agents) can call this
# ---------------------------------------------------------------
get_product_props = json.dumps([
    {"propertyName": "product_id", "propertyType": "string", "description": "The product id, e.g. 101"},
])


@app.mcp_tool_trigger(
    arg_name="context",
    tool_name="get_product",
    description="Get product details (name, category, description) by product id.",
    tool_properties=get_product_props,
)
def get_product(context) -> str:
    args = json.loads(context)["arguments"]
    product = PRODUCTS.get(str(args.get("product_id")))
    if not product:
        return json.dumps({"error": "Product not found"})
    return json.dumps(product)


# ---------------------------------------------------------------
# Tool 2: search_products by category
# ---------------------------------------------------------------
search_props = json.dumps([
    {"propertyName": "category", "propertyType": "string", "description": "Category, e.g. Laptop, Phone, Tablet"},
])


@app.mcp_tool_trigger(
    arg_name="context",
    tool_name="search_products",
    description="List products in a category.",
    tool_properties=search_props,
)
def search_products(context) -> str:
    args = json.loads(context)["arguments"]
    category = str(args.get("category", "")).lower()
    results = [p for p in PRODUCTS.values() if p["category"].lower() == category]
    return json.dumps(results)


# ---------------------------------------------------------------
# Tool 3: place_order -> sends a message to the Service Bus queue
# ---------------------------------------------------------------
order_props = json.dumps([
    {"propertyName": "product_id", "propertyType": "string", "description": "The product id to order"},
    {"propertyName": "quantity", "propertyType": "integer", "description": "Number of units"},
])


@app.mcp_tool_trigger(
    arg_name="context",
    tool_name="place_order",
    description="Place an order. The order is sent to the Service Bus 'orders' queue.",
    tool_properties=order_props,
)
def place_order(context) -> str:
    args = json.loads(context)["arguments"]
    product = PRODUCTS.get(str(args.get("product_id")))
    quantity = int(args.get("quantity", 1))
    if not product:
        return json.dumps({"error": "Product not found"})

    order = {
        "orderId": f"ORD-{os.urandom(3).hex().upper()}",
        "productId": product["id"],
        "name": product["name"],
        "category": product["category"],
        "quantity": quantity,
    }

    conn_str = os.environ["SERVICEBUS_CONNECTION_STR"]
    queue = os.getenv("SERVICEBUS_QUEUE_NAME", "orders")
    with ServiceBusClient.from_connection_string(conn_str) as client:
        with client.get_queue_sender(queue_name=queue) as sender:
            sender.send_messages(ServiceBusMessage(
                json.dumps(order),
                content_type="application/json",
                subject="NewOrder",
                message_id=order["orderId"],
                application_properties={"category": order["category"]},
            ))
    logging.info("Order sent: %s", order["orderId"])
    return json.dumps({"status": "queued", "order": order})


# ---------------------------------------------------------------
# Tool 4: semantic_search -> vector search on Cosmos DB (RetailDB/Products)
# Products must already be loaded with embeddings (your app2.py)
# ---------------------------------------------------------------
semantic_props = json.dumps([
    {"propertyName": "query", "propertyType": "string", "description": "Natural language search, e.g. 'laptop for work trips'"},
    {"propertyName": "top", "propertyType": "integer", "description": "Number of results (default 3)"},
])


@app.mcp_tool_trigger(
    arg_name="context",
    tool_name="semantic_search",
    description="Semantic (vector) search over the product catalog in Cosmos DB.",
    tool_properties=semantic_props,
)
def semantic_search(context) -> str:
    args = json.loads(context)["arguments"]
    query = args["query"]
    top = max(1, min(int(args.get("top", 3)), 10))

    openai_client = AzureOpenAI(
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        api_version="2024-02-01",
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    )
    embedding = openai_client.embeddings.create(
        model=os.getenv("EMBEDDING_DEPLOYMENT", "text-embedding-3-small"),
        input=query,
    ).data[0].embedding

    cosmos = CosmosClient(os.environ["COSMOS_ENDPOINT"], os.environ["COSMOS_KEY"])
    container = cosmos.get_database_client("RetailDB").get_container_client("Products")

    sql = """
        SELECT TOP @top c.id, c.name, c.category, c.description,
               VectorDistance(c.embedding, @emb) AS SimilarityScore
        FROM c
        ORDER BY VectorDistance(c.embedding, @emb)
    """
    items = container.query_items(
        query=sql,
        parameters=[{"name": "@top", "value": top}, {"name": "@emb", "value": embedding}],
        enable_cross_partition_query=True,
    )
    return json.dumps(list(items))
