# 1. Lock the tag: nobody can overwrite or delete it
az acr repository update --name ${ACR_NAME} --image ${REPO}:v1 --write-enabled false --delete-enabled false

# 2. Check that the lock is on
az acr repository show --name ${ACR_NAME} --image ${REPO}:v1 -o json

# 3. Try to delete it (this should fail)
az acr repository delete --name ${ACR_NAME} --image ${REPO}:v1 --yes

# 4. Unlock it again
az acr repository update --name ${ACR_NAME} --image ${REPO}:v1 --write-enabled true --delete-enabled true

# 5. Purge dry run: list old tags that would be deleted, without deleting anything
az acr run --registry ${ACR_NAME} --cmd "acr purge --filter '${REPO}:^v.*' --ago 0d --keep 1 --dry-run" /dev/null