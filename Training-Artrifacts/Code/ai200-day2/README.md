# AI-200 Day 2: Python app and Azure CLI scripts

A small Flask API plus numbered command files for the Day 2 demos and labs: Azure Container Apps and Azure Kubernetes Service (AKS). The same image runs on both platforms.

## Project layout
```
app/        Flask API, Dockerfile (port 8080), requirements.txt
aca/        containerapp.yaml: the "template" part of the app (image, env, resources, probes, scale)
k8s/        deployment.yaml, service.yaml, pvc.yaml
k8s/broken/ Three broken manifests for Demo 3 (bad image tag, bad selector, bad target port)
scripts/    Numbered Azure CLI and kubectl steps (00 to 10)
```

## Prerequisites
* Azure CLI, signed in with `az login` (or use Azure Cloud Shell, which also has `kubectl`).
* No local Docker is needed: images are built in ACR with `az acr build`.
* Day 2 is self-contained: it makes its own resource group (`rg-ai200-day2`) and registry (`acrai200demo02`).

## Run it
The files hold plain commands. Paste them a step at a time, in order.

```bash
cd scripts
# paste the "mac" block of 00-env.sh into your terminal
cd ../app            # build commands run here
# paste 01-setup-acr.sh
cd ..                # YAML and kubectl commands run from the project root
```

`00-env.sh` has three blocks (mac, PowerShell, cmd). Use only the block for your shell. The variables only last in the terminal window where you set them, so paste them again in a new terminal. `ACR_NAME` and `STORAGE` must be globally unique: change `demo02` if the names are taken, and change it in `aca/containerapp.yaml` and the `k8s/` manifests too (they hold the registry name).

Commands marked "watch" (`kubectl get pods -w`, `kubectl get svc ... --watch`) keep running: press Ctrl+C when you have seen enough.

## Script to demo map
| Script | Run from | Day 2 topic | What it does |
|---|---|---|---|
| 00-env.sh | any | Setup | Variables for your shell |
| 01-setup-acr.sh | app/ | Setup | Resource group, registry, builds `v1` and `v2` |
| 02-aca-deploy.sh | any | Demo 1 (Lab 03) | Environment, app, system identity, AcrPull, registry identity, verify |
| 03-aca-config.sh | any | Lab 03 | Secret, `secretref` env var, rotate a secret and restart the revision |
| 04-aca-yaml-probes.sh | root | Deploy with YAML, probes | Apply the YAML, then break and fix liveness and readiness |
| 05-aca-revisions.sh | any | Revisions | Multiple revision mode, 90/10 canary, roll forward and back, deactivate |
| 06-aca-scale.sh | any | Scale rules | HTTP scaling under load; optional KEDA queue rule (Lab 05) |
| 07-aks-create.sh | any | AKS | Cluster with ACR attached, `kubectl` credentials |
| 08-aks-deploy.sh | root | Demo 2 (Lab 06) | ConfigMap, Secret, PVC, Deployment, Service, rolling update, rollback |
| 09-aks-troubleshoot.sh | root | Demo 3 (Lab 08) | Three faults plus a bonus, in-cluster test, readiness |
| 10-cleanup.sh | any | Cleanup | Deletes the resource group |

Lab path: Lab 03 is 01, 02, 03. Lab 06 is 07, 08.

## App endpoints
`/` dashboard that calls each endpoint, `/health` liveness, `/ready` readiness, `/info` platform, version, build, replica or pod, revision, `/config` env vars and whether the secret arrived (never the value), `/predict?text=...` a fake sentiment model that stands in for an inference API, `/counter` writes under `DATA_DIR` (default `/data`), `/slow?seconds=5`, `/break/ready` and `/break/health` make the probes fail, `/crash` returns 500.

## Test the app locally
```bash
cd app
pip install -r requirements.txt
DATA_DIR=./data python app.py   # http://localhost:8080
```

## Windows PowerShell: what differs
Most commands work unchanged. Change these:
| In the scripts | In PowerShell |
|---|---|
| `NAME=$(az ...)` | `$NAME = az ...` |
| `curl ...` | `curl.exe ...` |
| `for i in $(seq 1 20); do ...; done` | `1..20 \| ForEach-Object { curl.exe -s ... }` |
| `... & done; wait` (30 parallel requests) | `1..30 \| ForEach-Object -Parallel { curl.exe -s "https://$using:FQDN/slow?seconds=20" } -ThrottleLimit 30` (PowerShell 7) |
| `\| grep -o '"revision":"[^"]*"'` | `(curl.exe -s https://$FQDN/info \| ConvertFrom-Json).revision` |
| `POD=$(kubectl ... )` | `$POD = kubectl get pods -l app=day2-api -o jsonpath='{.items[0].metadata.name}'` |

Use `${NAME}` or `$NAME` for variables. Where a variable is followed by `:` or `--`, keep the braces, for example `"${ACR_NAME}.azurecr.io/${REPO}:v1"`.

## Good to know
* The app listens on 8080. Set the same number as the Container Apps target port, the Kubernetes `containerPort` and the Service `targetPort`.
* Container Apps: a system-assigned identity only exists after the app exists, so `02-aca-deploy.sh` starts with a public placeholder image, grants AcrPull, then switches to your private image. Wait about a minute after the role assignment.
* Revision-scope changes (image, env vars, scale) create a new revision. Secrets and traffic weights do not. After a secret value changes, restart the revision.
* On AKS, `--attach-acr` gives the cluster's kubelet identity AcrPull, so the pods need no `imagePullSecrets`.
* The pods share one Azure Files volume (ReadWriteMany), so the counter keeps counting across replicas and restarts. Azure Disk would be ReadWriteOnce, one pod at a time.
* The dashboard shows which replica or pod answered. Refresh a few times with more than one replica to see it change.
* AKS and the Container Apps environment cost money while they exist. Run `10-cleanup.sh` when done.
