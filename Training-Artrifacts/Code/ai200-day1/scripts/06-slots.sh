# 1. Build a version 2 image (run inside the app/ folder), so staging differs from production
az acr build --registry ${ACR_NAME} --image ${REPO}:v2 --build-arg GIT_SHA=v2 .

# 2. Scale up: slots are not available on the Basic tier
az appservice plan update -g ${RG} -n ${PLAN} --sku S1

# 3. Create the staging slot (copies the production configuration)
az webapp deployment slot create -g ${RG} -n ${APP} --slot ${SLOT} --configuration-source ${APP}

# 4. Give the slot its own identity, and let it pull from the registry
SLOT_PRINCIPAL=$(az webapp identity assign -g ${RG} -n ${APP} --slot ${SLOT} --query principalId -o tsv)
az role assignment create --assignee-object-id ${SLOT_PRINCIPAL} --assignee-principal-type ServicePrincipal --role AcrPull --scope $(az acr show -n ${ACR_NAME} --query id -o tsv)

# 5. Slot settings: these stay with the slot during a swap
az webapp config appsettings set -g ${RG} -n ${APP} --slot ${SLOT} --slot-settings APP_ENV=staging
az webapp config appsettings set -g ${RG} -n ${APP} --slot-settings APP_ENV=production

# 6. Put version 2 into the staging slot
az webapp config container set -g ${RG} -n ${APP} --slot ${SLOT} --container-image-name ${ACR_NAME}.azurecr.io/${REPO}:v2 --container-registry-url https://${ACR_NAME}.azurecr.io

# 7. Check staging, then production (compare the "build" value)
curl https://${APP}-${SLOT}.azurewebsites.net/info
curl https://${APP}.azurewebsites.net/info

# 8. Swap staging into production
az webapp deployment slot swap -g ${RG} -n ${APP} --slot ${SLOT} --target-slot production

# 9. Check production again: it should now show build v2
curl https://${APP}.azurewebsites.net/info

# 10. Roll back by swapping again
az webapp deployment slot swap -g ${RG} -n ${APP} --slot ${SLOT} --target-slot production