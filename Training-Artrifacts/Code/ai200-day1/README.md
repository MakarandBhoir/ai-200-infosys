# AI-200 Day 1: Python app and Azure CLI scripts

A small Flask app plus numbered Azure CLI scripts that back the Day 1 demos: ACR, ACR Tasks, and App Service for containers.

## Project layout
```
app/        Flask app, Dockerfile, requirements.txt, acr-task.yaml (multi-step ACR task)
base/       Optional private base image (python:3.12-slim) for the base image trigger demo
scripts/    Numbered Azure CLI steps (00 to 07)
```

## Prerequisites
* Azure CLI, signed in with `az login` (or use Azure Cloud Shell).
* No local Docker is needed: images are built in ACR with `az acr build`.

## Run it
The scripts hold plain `az` commands. Load the variables into your shell, then run each script from the folder shown in the table.

```bash
cd scripts
source ./00-env.sh      # macOS/Linux: exports LOCATION, RG, ACR_NAME, PLAN, APP, SLOT, REPO
bash ./01-create-acr.sh # resource group + registry
cd ../app && bash ../scripts/02-build-push.sh
```

`00-env.sh` has three blocks (mac, PowerShell, cmd). Use only the block for your shell. Edit `ACR_NAME` and `APP` if the names are taken, because they must be globally unique.

## Script to demo map
| Script | Run from | Day 1 topic | What it does |
|---|---|---|---|
| 00-env.sh | scripts/ | Setup | Sets `LOCATION`, `RG`, `ACR_NAME`, `PLAN`, `APP`, `SLOT`, `REPO` |
| 01-create-acr.sh | any | ACR | Creates the resource group and a Basic registry with the admin user off |
| 02-build-push.sh | app/ | `az acr build` | Cloud build tagged `v1` and `latest`, then lists repositories, tags and digests |
| 03-acr-tasks.sh | base/ for steps 1 and 4 | ACR Tasks | Builds a private base image, creates a task that builds the app on it, reruns after a base rebuild to show the trigger |
| 04-protect-and-purge.sh | any | ACR hygiene | Locks the `v1` tag, shows a failed delete, unlocks, runs an `acr purge` dry run |
| 05-appservice.sh | any | App Service | Plan (B1) and web app, managed identity with AcrPull, `WEBSITES_PORT=5000`, health check, logging |
| 06-slots.sh | app/ for step 1 | Slots | Builds `v2`, scales to S1, creates the staging slot, slot settings, swap and rollback |
| 07-cleanup.sh | any | Cleanup | Deletes the resource group |

`app/acr-task.yaml` is a multi-step task (build, smoke test, push). Run it from `app/`:
```bash
az acr run --registry $ACR_NAME --file acr-task.yaml .
```

## App endpoints
`/` dashboard that calls each endpoint, `/health` health check, `/info` version, build, host and non-secret settings, `/secret-check` shows whether `API_KEY` arrived (never the value), `/counter` tests persistent storage under `DATA_DIR` (default `/home/data`), `/slow?seconds=5` slow response (max 60), `/crash` logs an error and returns 500.

## Test the app locally
```bash
cd app
pip install -r requirements.txt
DATA_DIR=./data python app.py   # http://localhost:5000
```

## Good to know
* The container listens on port 5000 on purpose. App Service probes 80/8080 by default, so `WEBSITES_PORT=5000` is required.
* The app image is built from `BASE_IMAGE` (default `python:3.12-slim`); `03-acr-tasks.sh` overrides it with the private base image.
* Slots need Standard tier. `06-slots.sh` scales the plan to S1; run `07-cleanup.sh` when done to stop charges.
* `03-acr-tasks.sh` needs a remote git repo and a personal access token (PAT). Keep the PAT out of the script and the repo, for example read it from `$GIT_PAT`.
