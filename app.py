import os, json, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", 10000))
DB_FILE = os.path.join(os.path.dirname(__file__), "db.json")
LOCK = threading.Lock()
DEFAULT = {"users":[],"tx":[],"debts":[],"plans":[],"cats":{"gelir":["Maaş","Satış","Digər gəlir"],"xerc":["Bazarlıq","Kommunal","Nəqliyyat","Uşaqlar","Sağlamlıq","Məktəb","Digər xərc"]},"limits":{},"chats":[],"requests":[]}

def load():
    try:
        with open(DB_FILE, encoding="utf-8") as f:
            d = json.load(f)
            for k,v in DEFAULT.items():
                d.setdefault(k, v)
            return d
    except Exception:
        return json.loads(json.dumps(DEFAULT))

def merge(old, new):
    # Union by id / by name - so one phone never deletes another phone's data
    out = json.loads(json.dumps(old))
    def by_id(lst, key="id"):
        seen = {str(x.get(key)) for x in lst if isinstance(x, dict) and x.get(key) is not None}
        return seen
    for key in ["tx","debts","plans","chats","requests"]:
        seen = by_id(out.get(key, []))
        for item in new.get(key, []) or []:
            if isinstance(item, dict) and str(item.get("id")) not in seen:
                out.setdefault(key, []).append(item)
                seen.add(str(item.get("id")))
    # users: by name (lowercase)
    names = {str(u.get("name","")).lower() for u in out.get("users", [])}
    for u in new.get("users", []) or []:
        if str(u.get("name","")).lower() not in names:
            out.setdefault("users", []).append(u)
            names.add(str(u.get("name","")).lower())
    # cats: union
    for t in ["gelir","xerc"]:
        s = set(out.get("cats", {}).get(t, []))
        for c in (new.get("cats", {}) or {}).get(t, []) or []:
            if c not in s:
                out.setdefault("cats", {}).setdefault(t, []).append(c)
                s.add(c)
    # limits: newest wins
    out["limits"] = {**out.get("limits", {}), **(new.get("limits", {}) or {})}
    return out

def save(d):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

class H(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", ""):
            self.path = "/novruzovlar-aile-app.html"
        if self.path.startswith("/api/data"):
            with LOCK:
                data = load()
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()
    def do_POST(self):
        if self.path.startswith("/api/data"):
            ln = int(self.headers.get("Content-Length", 0) or 0)
            raw = self.rfile.read(ln) if ln else b"{}"
            try:
                incoming = json.loads(raw.decode("utf-8") or "{}")
            except Exception:
                incoming = {}
            with LOCK:
                merged = merge(load(), incoming)
                save(merged)
            body = json.dumps(merged, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404); self.end_headers()
    def log_message(self, *a):
        pass

print(f"Novruzovlar app running on port {PORT}")
ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
