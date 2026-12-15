# Run from the project root (the folder that contains aca/).

# 1. Apply the YAML: image, env vars, resources, three probes and scale limits in one file
az containerapp update -n ${ACA_APP} -g ${RG} --yaml aca/containerapp.yaml
az containerapp revision list -n ${ACA_APP} -g ${RG} -o table
FQDN=$(az containerapp show -n ${ACA_APP} -g ${RG} --query properties.configuration.ingress.fqdn -o tsv)
curl https://${FQDN}/health

# 2. Liveness demo: make /health fail. The platform restarts the container, and the app is healthy again
curl https://${FQDN}/break/health
az containerapp logs show -n ${ACA_APP} -g ${RG} --type system --tail 30
az containerapp replica list -n ${ACA_APP} -g ${RG} -o table

# 3. Readiness demo: make /ready fail. The replica leaves traffic, with no restart
curl https://${FQDN}/break/ready
curl -i https://${FQDN}/health
# Fix it by restarting the revision
REVISION=$(az containerapp revision list -n ${ACA_APP} -g ${RG} --query "[0].name" -o tsv)
az containerapp revision restart -n ${ACA_APP} -g ${RG} --revision ${REVISION}
curl https://${FQDN}/ready
