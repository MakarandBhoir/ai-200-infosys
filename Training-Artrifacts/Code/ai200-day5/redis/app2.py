# pip install azure-cosmos redis
import os, json, redis
from azure.cosmos import CosmosClient, PartitionKey, exceptions

# Connections (set these as environment variables)
cache = redis.Redis(host=os.environ["REDIS_HOST"], port=int(os.getenv("REDIS_PORT", "10000")),
                    password=os.environ["REDIS_KEY"], ssl=True, decode_responses=True)
db = CosmosClient(os.environ["COSMOS_ENDPOINT"], os.environ["COSMOS_KEY"]).create_database_if_not_exists("shop")
products = db.create_container_if_not_exists("products", PartitionKey(path="/category"))


def save_product(id, category, name):
    products.upsert_item({"id": id, "category": category, "name": name})  # 1. save in Cosmos DB
    cache.delete(f"product:{id}")                                          # 2. remove old copy from cache


def get_product(id, category):
    data = cache.get(f"product:{id}")
    if data:                                                               # found in Redis -> fast
        return json.loads(data), "from REDIS cache"
    item = products.read_item(id, partition_key=category)                  # not in cache -> read Cosmos DB
    cache.set(f"product:{id}", json.dumps(item), ex=60)                    # keep in cache for 60 seconds
    return item, "from COSMOS DB"


save_product("1", "toys", "Toy Car")
print(get_product("1", "toys"))   # first time  -> from COSMOS DB
print(get_product("1", "toys"))   # second time -> from REDIS cache
