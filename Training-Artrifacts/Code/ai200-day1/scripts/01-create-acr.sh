# mac
az group create --name $RG --location $LOCATION -o table
az acr create --resource-group $RG --name $ACR_NAME --sku Basic --admin-enabled false -o table
az acr show -n $ACR_NAME --query "{name:name, loginServer:loginServer, sku:sku.name, adminEnabled:adminUserEnabled}" -o table


# windows powershell
az group create --name $RG --location $LOCATION -o table
az acr create --resource-group $RG --name $ACR_NAME --sku Basic --admin-enabled false -o table
az acr show -n $ACR_NAME --query loginServer -o tsv
