import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", 10000))

class H(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "":
            self.path = "/novruzovlar-aile-app-v3.html"
        return super().do_GET()

    def log_message(self, *a):
        pass

print(f"Novruzovlar app is running on port {PORT}")
ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
