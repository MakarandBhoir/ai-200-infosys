# Revisions: update without breaking users, split traffic, roll back.
FQDN=$(az containerapp show -n ${ACA_APP} -g ${RG} --query properties.configuration.ingress.fqdn -o tsv)

# 1. Multiple revision mode, and note the current revision name
az containerapp revision set-mode -n ${ACA_APP} -g ${RG} --mode multiple
REV_OLD=$(az containerapp revision list -n ${ACA_APP} -g ${RG} --query "[0].name" -o tsv)
echo ${REV_OLD}

# 2. Keep all traffic on the old revision, then create the new one from v2 (it gets 0 percent)
az containerapp ingress traffic set -n ${ACA_APP} -g ${RG} --revision-weight ${REV_OLD}=100
az containerapp update -n ${ACA_APP} -g ${RG} --image ${ACR_NAME}.azurecr.io/${REPO}:v2 --revision-suffix v2
az containerapp revision list -n ${ACA_APP} -g ${RG} -o table

# 3. Canary: 90 percent old, 10 percent new
az containerapp ingress traffic set -n ${ACA_APP} -g ${RG} --revision-weight ${REV_OLD}=90 ${ACA_APP}--v2=10

# 4. Call the app 20 times and see which revision answers
for i in $(seq 1 20); do curl -s https://${FQDN}/info | grep -o '"revision":"[^"]*"'; done

# 5. Roll forward: all traffic to v2. Or roll back: all traffic to the old revision
az containerapp ingress traffic set -n ${ACA_APP} -g ${RG} --revision-weight ${ACA_APP}--v2=100
az containerapp ingress traffic set -n ${ACA_APP} -g ${RG} --revision-weight ${REV_OLD}=100

# 6. Finish on v2 and tidy up: deactivate the old revision, back to single revision mode
az containerapp ingress traffic set -n ${ACA_APP} -g ${RG} --revision-weight ${ACA_APP}--v2=100
az containerapp revision deactivate -n ${ACA_APP} -g ${RG} --revision ${REV_OLD}
az containerapp revision set-mode -n ${ACA_APP} -g ${RG} --mode single
az containerapp revision list -n ${ACA_APP} -g ${RG} --all -o table
