import os
import hvac
import yaml
import subprocess

# 1️⃣ Секрет из ENV
api_env = os.environ.get("API_KEY", "default-env-secret")
print("API_KEY from ENV:", api_env)

# 2️⃣ Секрет из локального config (OpenSSL)
try:
    with open("secret.yaml", "r") as f:
        api_config = yaml.safe_load(f).get("api_key", "default-config-secret")
except FileNotFoundError:
    api_config = "default-config-secret"
print("API_KEY from config (OpenSSL):", api_config)

# 3️⃣ Секрет из SOPS YAML
try:
    subprocess.run(
        ["sops", "-d", "secret.enc.yaml"],
        check=True,
        capture_output=True,
        text=True
    )
    with open("secret.dec.yaml", "r") as f:
        api_sops = yaml.safe_load(f).get("api_key", "default-sops-secret")
    os.remove("secret.dec.yaml")
except Exception:
    api_sops = "default-sops-secret"
print("API_KEY from SOPS (YAML):", api_sops)

# 4️⃣ Секрет из Vault
try:
    client = hvac.Client(
        url=os.environ['VAULT_ADDR'],
        token=os.environ['VAULT_TOKEN']
    )
    secret = client.secrets.kv.v2.read_secret_version(path='myapp')
    api_vault = secret['data']['data'].get('api_key', 'default-vault-secret')
except Exception:
    api_vault = "default-vault-secret"
print("API_KEY from Vault:", api_vault)
