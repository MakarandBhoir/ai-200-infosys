"""
Central place for all settings and secrets.

Today every value comes from environment variables (.env file).
When you move to Azure Key Vault, only get_secret() needs to change
(see the commented block below) - app.py stays exactly the same.
"""
import os
from dotenv import load_dotenv

load_dotenv()


def get_secret(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing setting: {name}. Add it to your .env file.")
    return value

# ---- Key Vault version (use later) --------------------------------------
# from azure.identity import DefaultAzureCredential
# from azure.keyvault.secrets import SecretClient
#
# _kv = SecretClient(vault_url=os.environ["KEY_VAULT_URL"],
#                    credential=DefaultAzureCredential())
#
# def get_secret(name: str) -> str:
#     # Key Vault names cannot contain underscores: COSMOS_KEY -> COSMOS-KEY
#     return _kv.get_secret(name.replace("_", "-")).value
# --------------------------------------------------------------------------

AZURE_OPENAI_API_KEY = lambda: get_secret("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = lambda: get_secret("AZURE_OPENAI_ENDPOINT")
COSMOS_ENDPOINT = lambda: get_secret("COSMOS_ENDPOINT")
COSMOS_KEY = lambda: get_secret("COSMOS_KEY")

# AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY",)
# AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
# COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
# COSMOS_KEY = os.getenv("COSMOS_KEY")


EMBEDDING_DEPLOYMENT = os.getenv("EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "RetailDB")
COSMOS_CONTAINER = os.getenv("COSMOS_CONTAINER", "Products")
