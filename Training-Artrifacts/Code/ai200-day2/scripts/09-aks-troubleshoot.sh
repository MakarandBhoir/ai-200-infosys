# Demo 3: find and fix a broken deployment. Run from the project root. Needs 08-aks-deploy.sh first.

# --- Fault 1: pod will not start (image tag does not exist)
kubectl apply -f k8s/broken/deployment-bad-image.yaml
kubectl get pods
kubectl describe pod -l app=day2-api
# read the Events at the bottom: Failed to pull image ... v9 ... not found
kubectl set image deployment/day2-api api=acrai200demo02.azurecr.io/ai200/day2-api:v1
kubectl rollout status deployment/day2-api

# --- Fault 2: Service has no endpoints (selector does not match the pod labels)
kubectl apply -f k8s/broken/service-bad-selector.yaml
kubectl get endpoints day2-api
kubectl get pods --show-labels
kubectl describe svc day2-api
kubectl apply -f k8s/service.yaml
kubectl get endpoints day2-api

# --- Fault 3: endpoints exist but requests fail (wrong targetPort)
kubectl apply -f k8s/broken/service-bad-port.yaml
kubectl get endpoints day2-api
curl -m 5 http://<EXTERNAL-IP>/health
kubectl apply -f k8s/service.yaml
curl http://<EXTERNAL-IP>/health

# --- Bonus: CreateContainerConfigError (a referenced ConfigMap is missing)
kubectl delete configmap api-config
kubectl rollout restart deployment/day2-api
kubectl get pods
kubectl describe pod -l app=day2-api
kubectl create configmap api-config --from-literal=APP_ENV=production --from-literal=DATA_DIR=/data
kubectl rollout status deployment/day2-api

# --- Verify connectivity inside the cluster
kubectl run tmp --rm -it --restart=Never --image=curlimages/curl -- curl -s http://day2-api.default.svc.cluster.local/info
kubectl get endpoints day2-api

# --- Readiness in Kubernetes: fail one pod's readiness and watch it leave the endpoints
POD=$(kubectl get pods -l app=day2-api -o jsonpath='{.items[0].metadata.name}')
kubectl exec ${POD} -- python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/break/ready')"
kubectl get pods
kubectl get endpoints day2-api
kubectl delete pod ${POD}
