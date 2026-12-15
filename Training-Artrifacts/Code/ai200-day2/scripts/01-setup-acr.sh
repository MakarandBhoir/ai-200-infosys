# Run the build commands from inside the app/ folder.

# 1. Resource group and registry
az group create --name ${RG} --location ${LOCATION} -o table
az acr create --resource-group ${RG} --name ${ACR_NAME} --sku Basic --admin-enabled false -o table

# 2. Build two versions in the cloud (v2 is used for revisions later)
az acr build --registry ${ACR_NAME} --image ${REPO}:v1 --build-arg GIT_SHA=v1 .
az acr build --registry ${ACR_NAME} --image ${REPO}:v2 --build-arg GIT_SHA=v2 .

# 3. Check
az acr repository show-tags -n ${ACR_NAME} --repository ${REPO} -o table
