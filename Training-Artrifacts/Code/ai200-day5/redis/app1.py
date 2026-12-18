# pip install redis
import os, json, redis

# Connect (for local testing leave the env vars unset; for Azure set them)
r = redis.Redis(
    host=os.getenv("REDIS_HOST", "infosyscache.westus2.redis.azure.net"),
    port=int(os.getenv("REDIS_PORT", "10000")),        # Azure Managed Redis: 10000, Azure Cache for Redis: 6380
    password="",
    ssl="true",   # true for Azure
    decode_responses=True,                             # return text instead of bytes
)

# 1. String - one simple value
r.set("name", "Asha")
print("string :", r.get("name"))

# 2. String with expiry (TTL) - disappears after 10 seconds
r.set("otp", "482913", ex=10)
print("otp    :", r.get("otp"), "| expires in", r.ttl("otp"), "seconds")

# 3. Number - counter
r.set("visits", 0)
r.incr("visits")
r.incr("visits")
print("counter:", r.get("visits"))

# 4. JSON - store a Python dict as text
r.set("product:1", json.dumps({"id": 1, "name": "Laptop", "price": 55000}))
print("json   :", json.loads(r.get("product:1")))

# 5. Hash - like a small record with fields
r.hset("user:1", mapping={"name": "Ravi", "city": "Pune", "age": 30})
print("hash   :", r.hgetall("user:1"))
print("one field:", r.hget("user:1", "city"))

# 6. List - ordered items
r.delete("tasks")
r.rpush("tasks", "write code", "test code", "deploy")
print("list   :", r.lrange("tasks", 0, -1))

# 7. Set - unique items
r.delete("tags")
r.sadd("tags", "azure", "redis", "azure")           # duplicate is ignored
print("set    :", r.smembers("tags"))

# 8. Sorted set - items with a score (e.g. leaderboard)
r.delete("scores")
r.zadd("scores", {"alice": 120, "bob": 90, "carol": 150})
print("sorted :", r.zrevrange("scores", 0, -1, withscores=True))

# 9. Check and delete
print("exists :", r.exists("name"))
r.delete("name")
print("after delete:", r.get("name"))               # None