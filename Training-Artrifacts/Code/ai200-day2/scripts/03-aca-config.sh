# Settings and secrets (Lab 03): same image, different configuration.

# 1. Store a secret on the app, then point an environment variable at it with secretref
az containerapp secret set -n ${ACA_APP} -g ${RG} --secrets api-key=demo-secret-123
az containerapp update -n ${ACA_APP} -g ${RG} --set-env-vars APP_ENV=production API_KEY=secretref:api-key

# 2. Check: the app says the key arrived, but never shows it
FQDN=$(az containerapp show -n ${ACA_APP} -g ${RG} --query properties.configuration.ingress.fqdn -o tsv)
curl https://${FQDN}/config

# 3. Secret values are read at replica start. Change the secret, then restart the revision to apply it
az containerapp secret set -n ${ACA_APP} -g ${RG} --secrets api-key=rotated-secret-456
REVISION=$(az containerapp revision list -n ${ACA_APP} -g ${RG} --query "[0].name" -o tsv)
az containerapp revision restart -n ${ACA_APP} -g ${RG} --revision ${REVISION}
curl https://${FQDN}/config

# 4. See the list of secret names (values stay hidden)
az containerapp secret list -n ${ACA_APP} -g ${RG} -o table
