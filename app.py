# app.py
import os
import json
import subprocess
from pathlib import Path

# --- 1) secret from environment
api_key_env = os.getenv("API_KEY_ENV")

# --- 2) secret from encrypted config file (OpenSSL variant)
enc_path = Path("config.json.enc")
dec_path = Path("config.json.dec")
config_data = None

if enc_path.exists():
    config_pass = os.getenv("CONFIG_PASS")
    if not config_pass:
        print("CONFIG_PASS env variable not set — cannot decrypt config.json.enc")
    else:
        try:
            subprocess.check_call([
                "openssl", "enc", "-aes-256-cbc", "-d",
                "-in", str(enc_path), "-out", str(dec_path),
                "-pass", f"pass:{config_pass}"
            ])
            with open(dec_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
        except Exception as e:
            print("Error decrypting config.json.enc:", e)
else:
    p = Path("config.json")
    if p.exists():
        with open(p, "r", encoding="utf-8") as f:
            config_data = json.load(f)

api_key_file = config_data.get("api_key") if config_data else None

# --- 3) secret from sops-encrypted yaml (SOPS variant)
# we'll attempt to decrypt secret.enc.yaml using sops command if present
sops_yaml_enc = Path("secret.enc.yaml")
sops_yaml_dec = Path("secret.dec.yaml")
sops_data = None
if sops_yaml_enc.exists():
    try:
        # sops -d secret.enc.yaml > secret.dec.yaml
        subprocess.check_call([
            "sops", "-d", str(sops_yaml_enc), "-o", str(sops_yaml_dec)
        ])
        import yaml
        with open(sops_yaml_dec, "r", encoding="utf-8") as f:
            sops_data = yaml.safe_load(f)
    except Exception as e:
        print("Error decrypting secret.enc.yaml via sops:", e)

api_key_sops = sops_data.get("api_key") if sops_data else None

# --- 4) secret from Vault (KV v2 at secret/myapp)
api_key_vault = None
vault_addr = os.getenv("VAULT_ADDR")
vault_token = os.getenv("VAULT_TOKEN")
if vault_addr and vault_token:
    try:
        import hvac
        client = hvac.Client(url=vault_addr, token=vault_token)
        read = client.secrets.kv.v2.read_secret_version(path="myapp")
        api_key_vault = read['data']['data'].get("api_key")
    except Exception as e:
        print("Error fetching secret from Vault:", e)

print("=== Secrets summary ===")
print("API_KEY from ENV: ", api_key_env)
print("API_KEY from config (OpenSSL): ", api_key_file)
print("API_KEY from SOPS (YAML): ", api_key_sops)
print("API_KEY from Vault: ", api_key_vault)
print("=======================")

# cleanup decrypted files
if dec_path.exists():
    try:
        dec_path.unlink()
    except Exception:
        pass
if sops_yaml_dec.exists():
    try:
        sops_yaml_dec.unlink()
    except Exception:
        pass
