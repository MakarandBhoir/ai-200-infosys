# Deletes everything: registry, environment, apps, cluster and storage. AKS also removes its own node resource group.
az group delete --name ${RG} --yes --no-wait
