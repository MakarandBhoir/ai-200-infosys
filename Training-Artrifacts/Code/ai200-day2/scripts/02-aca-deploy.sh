# Demo 1: deploy a container app. Needs the registry from 01-setup-acr.sh.

# 1. One-time setup: CLI extension and resource providers
az extension add --name containerapp --upgrade
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights

# 2. The environment (it also creates the Log Analytics workspace for logs)
az containerapp env create --name ${ACA_ENV} --resource-group ${RG} --location ${LOCATION}

# 3. Create the app with a public placeholder image and a system-assigned identity.
#    A system identity does not exist until the app exists, so the private image comes in step 6.
az containerapp create --name ${ACA_APP} --resource-group ${RG} --environment ${ACA_ENV} --image mcr.microsoft.com/k8se/quickstart:latest --target-port 80 --ingress external --system-assigned

# 4. Let that identity pull from the registry (AcrPull)
PRINCIPAL_ID=$(az containerapp identity show -n ${ACA_APP} -g ${RG} --query principalId -o tsv)
az role assignment create --assignee-object-id ${PRINCIPAL_ID} --assignee-principal-type ServicePrincipal --role AcrPull --scope $(az acr show -n ${ACR_NAME} --query id -o tsv)

# 5. Wait about a minute for the role to take effect, then tell the app to use the identity for this registry
az containerapp registry set -n ${ACA_APP} -g ${RG} --server ${ACR_NAME}.azurecr.io --identity system

# 6. Point ingress at the port the app listens on (8080), then switch to the real image
az containerapp ingress update -n ${ACA_APP} -g ${RG} --target-port 8080
az containerapp update -n ${ACA_APP} -g ${RG} --image ${ACR_NAME}.azurecr.io/${REPO}:v1 --min-replicas 1 --max-replicas 3

# 7. Verify: state, replicas, address, response, logs
az containerapp show -n ${ACA_APP} -g ${RG} --query properties.provisioningState -o tsv
az containerapp replica list -n ${ACA_APP} -g ${RG} -o table
FQDN=$(az containerapp show -n ${ACA_APP} -g ${RG} --query properties.configuration.ingress.fqdn -o tsv)
curl https://${FQDN}/info
az containerapp logs show -n ${ACA_APP} -g ${RG} --type console --tail 20
az containerapp logs show -n ${ACA_APP} -g ${RG} --type system --tail 20
