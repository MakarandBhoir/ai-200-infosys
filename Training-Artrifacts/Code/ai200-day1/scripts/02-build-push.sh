# mac
az acr build --registry $ACR_NAME --image ${REPO}:v1 --image ${REPO}:latest --build-arg GIT_SHA=v1 .
az acr build --registry $ACR_NAME --image ${REPO}:v1
az acr build --registry $ACR_NAME --image ${REPO}:v2 --image ${REPO}:latest .

az acr repository list -n $ACR_NAME -o table
az acr repository show-tags -n $ACR_NAME --repository $REPO -o table
az acr manifest list-metadata -r $ACR_NAME -n $REPO --query '[].{digest:digest, tags:join(`, `, tags), created:createdTime}' -o table



