"""Serves the website on this computer only:  python site/tools/serve.py [port] [--open]"""
import sys
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Handler(SimpleHTTPRequestHandler):
    # Windows can have the wrong type for .js in its registry, and browsers refuse modules sent with it
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".mjs": "text/javascript",
                      ".json": "application/json", ".webp": "image/webp", ".mp4": "video/mp4", ".glb": "model/gltf-binary", ".ttf": "font/ttf"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *args):
        pass


port = next((int(a) for a in sys.argv[1:] if a.isdigit()), 8090)
site = str(Path(__file__).resolve().parents[1])
server = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=site))
print(f"Lumis website: http://localhost:{port}   (close this window to stop it)")
if "--open" in sys.argv:
    webbrowser.open(f"http://localhost:{port}")
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
