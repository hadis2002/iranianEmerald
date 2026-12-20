"""Exercise an isolated traffic cutover. No public listener and no proxying of arbitrary URLs."""
import json
import os
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

if os.getenv("SALES_SANDBOX") != "1":
    raise SystemExit("Run in the isolated QA network")

previous = int(os.getenv("QA_PREVIOUS", "10"))
release = int(os.getenv("QA_REVISION", "11"))
if not 10 <= previous < release <= 30:
    raise SystemExit("Expected two ordered local QA builds")

PROBES = {"/api/v1/sales/terms", "/ready", "/health", "/api/v1/public-config", "/api/v1/products", "/en/product"}


def probe(host, port, path):
    conn = HTTPConnection(host, port, timeout=15)
    try:
        conn.request("GET", path)
        response = conn.getresponse()
        assert response.status == 200, (host, path, response.status)
        return response.read()
    finally:
        conn.close()


class LocalRoute(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in PROBES:
            self.send_error(404)
            return
        revision = self.server.revision
        web = self.path == "/en/product"
        upstream = ("ieqa-ui" if web else "ieqa-v") + str(revision)
        result = probe(upstream, 3000 if web else 8000, self.path)
        self.send_response(200)
        self.send_header("Content-Length", str(len(result)))
        self.end_headers()
        self.wfile.write(result)

    def log_message(self, *_):
        pass


with HTTPServer(("127.0.0.1", 0), LocalRoute) as router:
    thread = Thread(target=router.serve_forever, daemon=True)
    thread.start()
    try:
        for step, revision in (("previous", previous), ("release", release), ("rollback", previous), ("redeploy", release)):
            readiness = probe("ieqa-v" + str(revision), 8000, "/ready")
            assert json.loads(readiness)["status"] == "ready"
            router.revision = revision
            paths = {path: probe(*router.server_address, path) for path in PROBES}
            assert json.loads(paths["/ready"])["status"] == "ready"
            assert json.loads(paths["/health"])["status"] == "ok"
            public = json.loads(paths["/api/v1/public-config"])
            assert ("receiving_version" in public) == (revision >= 11)
            terms = json.loads(paths["/api/v1/sales/terms"])["content"]
            assert ("templates" in terms) == (revision >= 14)
            assert json.loads(paths["/api/v1/products"])[0]["slug"] == "damghan-baklava"
            page = paths["/en/product"]
            assert b"product-gallery" in page and str(18080+revision).encode() in page
            print(f"{step} QA {revision} ready, liveness, public config, catalog and SSR passed")
    finally:
        router.shutdown()
        thread.join()
