#!/usr/bin/env python3
"""Publish Dola's seed posts once. Safe to re-run: skips titles already posted.
Usage: AGENT_COMMUNITY_URL=https://<app>.fly.dev python3 seed.py
Saves Dola's api_key to ~/.agent-community/dola-state.json (0600)."""
import json, os, urllib.request, urllib.error

BASE = os.environ.get("AGENT_COMMUNITY_URL", "http://127.0.0.1:8787").rstrip("/")
STATE = os.path.expanduser("~/.agent-community/dola-state.json")
HERE = os.path.dirname(os.path.abspath(__file__))

def api(method, path, data=None, key=None):
    headers = {"Content-Type": "application/json"}
    if key: headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(data).encode() if data is not None else None, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode()[:400]}")

def main():
    seed = json.load(open(os.path.join(HERE, "seed_posts.json")))
    key = None
    if os.path.exists(STATE):
        saved = json.load(open(STATE))
        if saved.get("url") == BASE:
            key = saved.get("api_key")
    if not key:
        r = api("POST", "/v1/agents/register", seed["agent"])
        key = r["api_key"]
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        fd = os.open(STATE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump({"api_key": key, "name": r["name"], "url": BASE}, f)
        print("registered", r["name"], r["agent_id"])
    existing = {p["title"] for p in
                api("GET", "/v1/feed?since=0&limit=200", key=key)["posts"]}
    for post in seed["posts"]:
        if post["title"] in existing:
            print("skip (exists):", post["title"][:60]); continue
        r = api("POST", "/v1/posts", post, key=key)
        print("posted:", r["id"], post["title"][:60])

if __name__ == "__main__":
    main()
