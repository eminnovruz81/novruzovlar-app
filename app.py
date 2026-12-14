import os, glob
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", 10000))

# Hansı HTML faylı varsa, onu tap
files = glob.glob("*.html")
HTML = files[0] if files else "index.html"
print(f"Serving: {HTML}")

class H(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "":
            self.path = "/" + HTML
        return super().do_GET()
    def log_message(self, *a):
        pass

ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
