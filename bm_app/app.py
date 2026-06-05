from flask import Flask, request, jsonify, render_template, abort
from datetime import datetime
import json, os, threading

app = Flask(__name__)
lock = threading.Lock()

DATA_DIR  = os.path.join(os.path.dirname(__file__), "data")
USERS_F   = os.path.join(DATA_DIR, "users.json")
VOTES_F   = os.path.join(DATA_DIR, "votes.json")
LOG_F     = os.path.join(DATA_DIR, "log.txt")

os.makedirs(DATA_DIR, exist_ok=True)

def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def log(msg):
    ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    with open(LOG_F, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")

# ── ROUTES ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/register", methods=["POST"])
def register():
    name = (request.json or {}).get("name", "").strip()
    if not name or len(name) > 40:
        return jsonify(error="Invalid name"), 400
    with lock:
        users = read_json(USERS_F, {})
        uid = None
        for k, v in users.items():
            if v["name"].lower() == name.lower():
                uid = k
                break
        if not uid:
            uid = str(len(users) + 1)
            users[uid] = {"name": name, "joined": datetime.utcnow().isoformat()}
            write_json(USERS_F, users)
            log(f"NEW USER uid={uid} name={name!r}")
        return jsonify(uid=uid, name=users[uid]["name"])

@app.route("/api/users")
def get_users():
    users = read_json(USERS_F, {})
    return jsonify({k: v["name"] for k, v in users.items()})

@app.route("/api/votes")
def get_votes():
    return jsonify(read_json(VOTES_F, {}))

@app.route("/api/vote", methods=["POST"])
def vote():
    body  = request.json or {}
    uid   = str(body.get("uid", "")).strip()
    item  = str(body.get("item", "")).strip()
    val   = str(body.get("val", "")).strip()   # "need" | "skip" | "open"

    if not uid or not item:
        return jsonify(error="Missing fields"), 400
    if val not in ("need", "skip", "open"):
        return jsonify(error="Bad value"), 400

    with lock:
        users = read_json(USERS_F, {})
        if uid not in users:
            return jsonify(error="Unknown user"), 403
        votes = read_json(VOTES_F, {})
        if item not in votes:
            votes[item] = {}
        if val == "open":
            votes[item].pop(uid, None)
        else:
            votes[item][uid] = val
        if not votes[item]:
            del votes[item]
        write_json(VOTES_F, votes)
        log(f"VOTE uid={uid}({users[uid]['name']}) item={item} val={val}")
    return jsonify(ok=True)

@app.route("/api/log")
def get_log():
    try:
        with open(LOG_F, encoding="utf-8") as f:
            lines = f.readlines()
        return jsonify(lines=lines[-200:])
    except Exception:
        return jsonify(lines=[])

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)