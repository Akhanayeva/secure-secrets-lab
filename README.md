## Lab Description

In this lab, I created a Python application from scratch that securely retrieves secrets from multiple sources. The application demonstrates four mechanisms of secret provisioning:

1. Environment variables (ENV)  
2. Encrypted config file using OpenSSL  
3. Encrypted YAML file using SOPS + GPG  
4. HashiCorp Vault (KV v2, dev mode)  

The lab covers creating the project locally, encrypting secrets, configuring Vault, and ensuring the app can read secrets from all sources. The project is fully functional and ready for GitHub submission.
