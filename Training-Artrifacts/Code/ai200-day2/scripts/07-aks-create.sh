# Create the cluster (takes about 5 to 10 minutes). Needs the registry from 01-setup-acr.sh.

# 1. Cluster, with permission to pull from your registry (attach-acr gives the kubelet identity AcrPull)
az aks create -g ${RG} -n ${AKS} --location ${LOCATION} --node-count 2 --generate-ssh-keys --attach-acr ${ACR_NAME}

# 2. Install kubectl if you do not have it, then connect to the cluster
az aks install-cli
az aks get-credentials -g ${RG} -n ${AKS} --overwrite-existing
or
brew install kubectl
kubectl version --client


# 3. Check
az aks get-credentials -g ${RG} -n ${AKS} --overwrite-existing
kubectl get nodes
kubectl get pods -A
