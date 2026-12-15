"""AI-200 Day 2 demo API: runs on Azure Container Apps and on AKS.

Open "/" for a dashboard. Every card calls one endpoint and shows the result live:
  /health        liveness check (platform restarts the container when it fails)
  /ready         readiness check (platform stops sending traffic when it fails)
  /info          version, build, host, revision or pod name, platform
  /config        settings that arrived from env vars, a ConfigMap or a secret
  /predict       a tiny fake "AI inference" endpoint (sentiment of a sentence)
  /counter       writes a file under DATA_DIR (persistent storage test)
  /slow          slow response, used to create concurrent requests for scaling
  /break/ready   makes /ready fail  -> replica removed from traffic
  /break/health  makes /health fail -> container restarted by the platform
  /crash         logs an error and returns 500
"""
import logging
import os
import socket
import sys
import time
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("day2")

VERSION = os.getenv("APP_VERSION", "2.0.0")
GIT_SHA = os.getenv("GIT_SHA", "local")
DATA_DIR = os.getenv("DATA_DIR", "/data")
STARTED = datetime.now(timezone.utc)
STATE = {"health_ok": True, "ready_ok": True}   # one worker process, so this is shared


def platform():
    if os.getenv("CONTAINER_APP_NAME"):
        return "container-apps"
    if os.getenv("KUBERNETES_SERVICE_HOST"):
        return "kubernetes"
    return "local"


def instance():
    """Name of the running copy: replica on Container Apps, pod on AKS, host otherwise."""
    return (os.getenv("CONTAINER_APP_REPLICA_NAME") or os.getenv("POD_NAME")
            or socket.gethostname())


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI-200 Day 2 Demo</title>
<style>
  :root { --blue:#0078d4; --dark:#0b2a4a; --bg:#f3f6fa; --card:#fff; --text:#1b2733;
          --muted:#5b6b7b; --ok:#107c10; --bad:#c50f1f; --warn:#b45309; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
         font-family:"Segoe UI Light","Segoe UI",system-ui,-apple-system,Arial,sans-serif; }
  header { background:linear-gradient(135deg,var(--dark),var(--blue)); color:#fff; padding:36px 24px 56px; }
  .wrap { max-width:1040px; margin:0 auto; }
  header h1 { margin:0 0 6px; font-size:32px; font-weight:300; }
  header p { margin:0; opacity:.85; font-size:16px; }
  .chips { margin-top:18px; display:flex; flex-wrap:wrap; gap:10px; }
  .chip { background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.3);
          border-radius:20px; padding:6px 14px; font-size:14px; }
  .chip b { font-weight:600; }
  main { max-width:1040px; margin:-32px auto 40px; padding:0 24px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(290px,1fr)); gap:18px; }
  .card { background:var(--card); border-radius:10px; padding:20px;
          box-shadow:0 2px 10px rgba(11,42,74,.10); display:flex; flex-direction:column; }
  .card h2 { margin:0 0 4px; font-size:19px; font-weight:600; }
  .card .path { color:var(--blue); font-family:Consolas,Menlo,monospace; font-size:13px; }
  .card p { color:var(--muted); font-size:14px; margin:10px 0 14px; flex:1; }
  button { background:var(--blue); color:#fff; border:0; border-radius:6px; padding:9px 16px;
           font-size:14px; cursor:pointer; font-family:inherit; }
  button:hover { background:#106ebe; }
  button.warn { background:var(--warn); }
  button.bad { background:var(--bad); }
  pre { background:#0f1b2a; color:#d6e4f0; border-radius:6px; padding:10px; margin:12px 0 0;
        font-size:12.5px; min-height:44px; max-height:160px; overflow:auto; white-space:pre-wrap; }
  .status { font-size:12px; margin-top:8px; color:var(--muted); }
  .ok { color:var(--ok); } .badtxt { color:var(--bad); }
  footer { text-align:center; color:var(--muted); font-size:13px; padding-bottom:30px; }
</style>
</head>
<body>
<header><div class="wrap">
  <h1>AI-200 Day 2 &middot; Container Apps and AKS - V2</h1>
  <p>The same image, running on two Azure platforms</p>
  <div class="chips">
    <span class="chip">Platform <b>{{ platform }}</b></span>
    <span class="chip">Version <b>{{ version }}</b></span>
    <span class="chip">Build <b>{{ build }}</b></span>
    <span class="chip">Instance <b>{{ instance }}</b></span>
    <span class="chip">Started <b>{{ started }}</b></span>
  </div>
</div></header>

<main><div class="grid">
{% for c in cards %}
  <div class="card">
    <h2>{{ c.title }}</h2>
    <div class="path">GET {{ c.path }}</div>
    <p>{{ c.text }}</p>
    <div><button class="{{ c.cls }}" onclick="call('{{ c.path }}','{{ c.id }}')">{{ c.button }}</button></div>
    <pre id="out-{{ c.id }}">Click the button to call this endpoint.</pre>
    <div class="status" id="st-{{ c.id }}"></div>
  </div>
{% endfor %}
</div></main>
<footer>Refresh the page a few times: with more than one replica, the Instance name changes.</footer>

<script>
async function call(path, id) {
  const out = document.getElementById('out-' + id);
  const st = document.getElementById('st-' + id);
  out.textContent = 'Calling...'; st.textContent = '';
  const t0 = performance.now();
  try {
    const r = await fetch(path);
    const ms = Math.round(performance.now() - t0);
    const txt = await r.text();
    try { out.textContent = JSON.stringify(JSON.parse(txt), null, 2); } catch { out.textContent = txt; }
    st.innerHTML = '<span class="' + (r.ok ? 'ok' : 'badtxt') + '">HTTP ' + r.status + '</span> &middot; ' + ms + ' ms';
  } catch (e) {
    out.textContent = String(e); st.innerHTML = '<span class="badtxt">Request failed</span>';
  }
}
</script>
</body>
</html>"""

CARDS = [
    dict(id="health", path="/health", title="Liveness", button="Check health", cls="",
         text="The liveness probe path. If it keeps failing, the platform restarts the container."),
    dict(id="ready", path="/ready", title="Readiness", button="Check ready", cls="",
         text="The readiness probe path. If it fails, the replica gets no traffic."),
    dict(id="info", path="/info", title="Instance info", button="Show info", cls="",
         text="Platform, version, build, and the replica or pod that answered."),
    dict(id="config", path="/config", title="Configuration", button="Show config", cls="",
         text="Env vars from the platform, a ConfigMap, and whether the secret arrived."),
    dict(id="predict", path="/predict?text=I+love+running+containers+on+Azure", title="AI inference (demo)",
         button="Predict", cls="",
         text="A tiny fake model that scores the sentiment of a sentence. Stands in for an inference API."),
    dict(id="counter", path="/counter", title="Persistent storage", button="Increment counter", cls="",
         text="Writes a counter file under /data. On AKS, mounted from a PersistentVolumeClaim."),
    dict(id="slow", path="/slow?seconds=3", title="Slow request", button="Wait 3 seconds", cls="",
         text="Holds a request open. Many at once make concurrent requests, which triggers scaling."),
    dict(id="bready", path="/break/ready", title="Break readiness", button="Fail readiness", cls="warn",
         text="Readiness starts failing. The replica leaves the traffic pool but is not restarted."),
    dict(id="bhealth", path="/break/health", title="Break liveness", button="Fail liveness", cls="bad",
         text="Liveness starts failing. The platform restarts the container, which fixes it."),
    dict(id="crash", path="/crash", title="Simulate an error", button="Trigger error", cls="bad",
         text="Logs an error and returns HTTP 500. Practise finding it in the logs."),
]


@app.get("/")
def index():
    log.info("dashboard requested")
    return render_template_string(
        PAGE, platform=platform(), version=VERSION, build=GIT_SHA, instance=instance(),
        cards=CARDS, started=STARTED.strftime("%Y-%m-%d %H:%M UTC"))


@app.get("/health")
def health():
    if not STATE["health_ok"]:
        log.error("liveness check failing (break/health was called)")
        return jsonify(status="unhealthy"), 500
    return jsonify(status="healthy", time=datetime.now(timezone.utc).isoformat())


@app.get("/ready")
def ready():
    if not STATE["ready_ok"]:
        log.error("readiness check failing (break/ready was called)")
        return jsonify(status="not ready"), 503
    return jsonify(status="ready")


@app.get("/info")
def info():
    return jsonify(
        platform=platform(),
        version=VERSION,
        build=GIT_SHA,
        instance=instance(),
        revision=os.getenv("CONTAINER_APP_REVISION"),
        namespace=os.getenv("POD_NAMESPACE"),
        python=sys.version.split()[0],
    )


@app.get("/config")
def config():
    # Never print secret values: only say whether they arrived.
    key = os.getenv("API_KEY")
    return jsonify(
        app_env=os.getenv("APP_ENV"),
        data_dir=DATA_DIR,
        api_key_configured=bool(key),
        api_key_length=len(key) if key else 0,
    )


POSITIVE = {"love", "great", "good", "fast", "easy", "happy", "works", "nice", "excellent"}
NEGATIVE = {"hate", "bad", "slow", "broken", "fails", "error", "crash", "terrible", "hard"}


@app.get("/predict")
def predict():
    text = request.args.get("text", "")
    words = {w.strip(".,!?").lower() for w in text.split()}
    score = len(words & POSITIVE) - len(words & NEGATIVE)
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    log.info("predict: %s -> %s", text[:40], label)
    return jsonify(model="demo-sentiment-v1", label=label, score=score, served_by=instance())


@app.get("/counter")
def counter():
    """Increment a counter stored under DATA_DIR."""
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        path = os.path.join(DATA_DIR, "counter.txt")
        n = int(open(path).read()) + 1 if os.path.exists(path) else 1
        with open(path, "w") as f:
            f.write(str(n))
        return jsonify(count=n, path=path, served_by=instance())
    except OSError as exc:
        log.error("storage error: %s", exc)
        return jsonify(error=str(exc), hint="Set DATA_DIR to a writable folder, e.g. ./data"), 500


@app.get("/slow")
def slow():
    seconds = min(float(request.args.get("seconds", 5)), 60)
    log.info("sleeping %.1f seconds", seconds)
    time.sleep(seconds)
    return jsonify(slept=seconds, served_by=instance())


@app.get("/break/ready")
def break_ready():
    STATE["ready_ok"] = False
    log.warning("readiness will now fail")
    return jsonify(message="readiness now fails; restart the revision or pod to fix")


@app.get("/break/health")
def break_health():
    STATE["health_ok"] = False
    log.warning("liveness will now fail")
    return jsonify(message="liveness now fails; the platform will restart this container")


@app.get("/crash")
def crash():
    log.error("simulated failure requested on /crash")
    return jsonify(error="simulated failure"), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
