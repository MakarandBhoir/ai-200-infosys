# 1. Build the private base image (run inside the base/ folder)
az acr build --registry $ACR_NAME --image base/python-slim:1 .

# 2. Create the task that builds the app on that base image
az acr task create --registry $ACR_NAME --name app-on-private-base --image "${REPO}:base-{{.Run.ID}}" --context "https://github.com/MakarandBhoir/python-test.git#main:app" --file Dockerfile --arg BASE_IMAGE=$ACR_NAME.azurecr.io/base/python-slim:1 --git-access-token <Your-Git-PAT> --commit-trigger-enabled false

az acr task create --registry $ACR_NAME --name task1 --image "${REPO}:v3" --context "https://github.com/MakarandBhoir/ai-200-infosys.git#main" --file Dockerfile  --git-access-token <Your-Git-PAT> --commit-trigger-enabled false

# 3. Run the task once
az acr task run --registry $ACR_NAME --name task1
az acr task run --registry $ACR_NAME --name app-on-private-base

# 4. Rebuild the base image (run inside the base/ folder again)
az acr build --registry $ACR_NAME --image base/python-slim:1 --no-logs .

# 5. Wait about a minute, then check the runs and the tags
az acr task list-runs --registry $ACR_NAME -o table
az acr repository show-tags --name $ACR_NAME --repository $REPO -o table