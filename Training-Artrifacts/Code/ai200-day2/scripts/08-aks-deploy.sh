# Demo 2 and Lab 06: deploy to AKS. Run from the project root (the folder that contains k8s/).

# 1. Settings that are not secret (ConfigMap), and a Secret
kubectl create configmap api-config --from-literal=APP_ENV=production --from-literal=DATA_DIR=/data
kubectl create secret generic api-secret --from-literal=api-key=S3cret-demo-123

# 2. Storage claim, then the Deployment and the Service
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml

az aks update -g ${RG} -n ${AKS} --attach-acr ${ACR_NAME}

# 3. Watch pods start, then wait for the rollout
kubectl get pods -w
kubectl rollout status deployment/day2-api

# 4. Find the public IP (wait until EXTERNAL-IP is not <pending>)
kubectl get svc day2-api --watch

# 5. Call it (replace <EXTERNAL-IP>) and look at config, instances and storage
curl http://<EXTERNAL-IP>/info
curl http://<EXTERNAL-IP>/config
curl http://<EXTERNAL-IP>/counter

# 6. Storage survives a restart: the counter keeps counting after the pods are replaced
kubectl rollout restart deployment/day2-api
kubectl rollout status deployment/day2-api
curl http://<EXTERNAL-IP>/counter

# 7. Update to v2 (rolling update), and roll back
kubectl set image deployment/day2-api api=acrai200demo02.azurecr.io/ai200/day2-api:v2
kubectl rollout status deployment/day2-api
kubectl rollout undo deployment/day2-api

# 8. Logs and resource use
kubectl logs deployment/day2-api
kubectl top pods
