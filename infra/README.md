# Infrastructure

Terraform for the Azure side of Stockroom: a Linux App Service running the FastAPI
backend, an Azure Database for PostgreSQL flexible server, and a Key Vault that holds
the application secret.

Nothing here has been applied against a live subscription. It is checked with
`terraform fmt -check` and `terraform validate` in CI.

```bash
terraform init
terraform plan -var="db_admin_password=$DB_PASSWORD"
terraform apply -var="db_admin_password=$DB_PASSWORD"
```
