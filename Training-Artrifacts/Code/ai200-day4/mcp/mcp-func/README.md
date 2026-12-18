# Retail MCP Server on Azure Functions (Python)

Tools: get_product, search_products, place_order (Service Bus), semantic_search (Cosmos DB vector search)

## Run locally
1. Fill in local.settings.json (Service Bus, Azure OpenAI, Cosmos DB). Never commit real keys.
2. pip install -r requirements.txt
3. func start   (needs Azure Functions Core Tools v4 + Azurite or a storage connection string)
4. VS Code: MCP: Add Server -> HTTP -> http://localhost:7071/runtime/webhooks/mcp
5. In Copilot agent mode try:
   - "Find a laptop for work trips"      -> semantic_search
   - "Show product 122"                  -> get_product
   - "Order 2 of product 101"            -> place_order, then run receiver.py

## Deploy (Flex Consumption)
func azure functionapp publish <APP_NAME>
Add the same settings as app settings. Endpoint: https://<APP_NAME>.azurewebsites.net/runtime/webhooks/mcp
Send the system key in the x-functions-key header.
