# Scale rules. Part A (HTTP) is the demo. Part B (KEDA queue) is optional homework (Lab 05).
FQDN=$(az containerapp show -n ${ACA_APP} -g ${RG} --query properties.configuration.ingress.fqdn -o tsv)

# A1. HTTP rule: about 5 concurrent requests per replica, 1 to 5 replicas
az containerapp update -n ${ACA_APP} -g ${RG} --min-replicas 1 --max-replicas 5 --scale-rule-name http-rule --scale-rule-type http --scale-rule-http-concurrency 5

# A2. Create load: 30 requests that each take 20 seconds, all at once
for i in $(seq 1 30); do curl -s "https://${FQDN}/slow?seconds=20" > /dev/null & done; wait

# A3. In a second terminal while the load runs, watch replicas appear (then disappear a few minutes later)
az containerapp replica list -n ${ACA_APP} -g ${RG} -o table

# B1. Storage account and queue
az storage account create -n ${STORAGE} -g ${RG} -l ${LOCATION} --sku Standard_LRS
CONN=$(az storage account show-connection-string -n ${STORAGE} -g ${RG} --query connectionString -o tsv)
az storage queue create --name ${QUEUE} --connection-string "${CONN}"

# B2. A worker app that scales on queue length, from 0 to 10 replicas (public sample image, no registry needed)
az containerapp create -n ${ACA_APP}-worker -g ${RG} --environment ${ACA_ENV} --image mcr.microsoft.com/k8se/quickstart:latest --min-replicas 0 --max-replicas 10 --secrets queue-conn="${CONN}" --scale-rule-name q-rule --scale-rule-type azure-queue --scale-rule-metadata "queueName=${QUEUE}" "queueLength=5" "accountName=${STORAGE}" --scale-rule-auth "connection=queue-conn"
az containerapp replica list -n ${ACA_APP}-worker -g ${RG} -o table

# B3. Add 25 messages, then watch replicas appear (about 5 messages per replica)
for i in $(seq 1 25); do az storage message put --queue-name ${QUEUE} --content "order-${i}" --connection-string "${CONN}" -o none; done
az containerapp replica list -n ${ACA_APP}-worker -g ${RG} -o table

# B4. Empty the queue and watch it scale back toward zero
az storage message clear --queue-name ${QUEUE} --connection-string "${CONN}"
