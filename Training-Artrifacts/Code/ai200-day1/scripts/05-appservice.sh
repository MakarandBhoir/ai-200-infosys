# 1. Plan and web app from the image in ACR
az appservice plan create -g ${RG} -n ${PLAN} --is-linux --sku B1
az webapp create -g ${RG} --plan ${PLAN} -n ${APP} --deployment-container-image-name ${ACR_NAME}.azurecr.io/${REPO}:v1

# 2. Managed identity, and permission to pull from the registry
PRINCIPAL_ID=$(az webapp identity assign -g ${RG} -n ${APP} --query principalId -o tsv)
ACR_ID=$(az acr show -n ${ACR_NAME} --query id -o tsv)
az role assignment create --assignee-object-id ${PRINCIPAL_ID} --assignee-principal-type ServicePrincipal --role AcrPull --scope ${ACR_ID}

# 3. Tell App Service to pull with the identity (no password)
az webapp config set -g ${RG} -n ${APP} --generic-configurations acrUseManagedIdentityCreds=true
az webapp config container set -g ${RG} -n ${APP} --container-image-name ${ACR_NAME}.azurecr.io/${REPO}:v1 --container-registry-url https://${ACR_NAME}.azurecr.io

# 4. App settings (the app listens on 5000)
az webapp config appsettings set -g ${RG} -n ${APP} --settings WEBSITES_PORT=5000 APP_ENV=production WEBSITES_ENABLE_APP_SERVICE_STORAGE=true

# 5. Always On, health check, logging
az webapp config set -g ${RG} -n ${APP} --always-on true --generic-configurations healthCheckPath=/health
az webapp log config -g ${RG} -n ${APP} --docker-container-logging filesystem

# 6. Restart and test (the first start can take 1 to 2 minutes)
az webapp restart -g ${RG} -n ${APP}
curl https://${APP}.azurewebsites.net/health