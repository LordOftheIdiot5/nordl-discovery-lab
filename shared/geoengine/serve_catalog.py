"""Minimal local map catalog API (stdlib only).

Usage:
    python shared/geoengine/demo_combined.py /tmp/nordl-map-demo
    python shared/geoengine/serve_catalog.py /tmp/nordl-map-demo --port 8765

Endpoints:
    GET /api/health
    GET /api/catalog
    GET /api/layers
    GET /api/layers/{id}
    GET /            → note

Research prototype. No authentication.
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from catalog import dataset_summaries, load_catalog, resolve_dataset


def make_handler(root: Path):
    catalog_path = root / "catalog.json"

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body, content_type="application/json"):
            data = body if isinstance(body, (bytes, bytearray)) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(data)

        def _json(self, code, obj):
            self._send(code, json.dumps(obj, indent=2))

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self):
            path = unquote(self.path.split("?", 1)[0])
            try:
                if path == "/api/health":
                    return self._json(200, {"ok": True, "service": "nordl-map-catalog"})
                if path in ("/", "/api"):
                    return self._json(200, {
                        "service": "nordl-map-catalog",
                        "endpoints": [
                            "/api/health",
                            "/api/catalog",
                            "/api/layers",
                            "/api/layers/{id}",
                        ],
                    })
                catalog = load_catalog(catalog_path)
                if path == "/api/catalog":
                    return self._json(200, catalog)
                if path == "/api/layers":
                    return self._json(200, {"datasets": dataset_summaries(catalog)})
                if path.startswith("/api/layers/"):
                    dataset_id = path[len("/api/layers/"):].strip("/")
                    if not dataset_id or "/" in dataset_id:
                        return self._json(400, {"error": "invalid id"})
                    try:
                        doc = resolve_dataset(catalog, dataset_id, root)
                    except KeyError:
                        return self._json(404, {"error": "not found", "id": dataset_id})
                    except FileNotFoundError as e:
                        return self._json(404, {"error": "file missing", "detail": str(e)})
                    return self._json(200, doc)
                return self._json(404, {"error": "not found"})
            except Exception as e:
                return self._json(500, {"error": "server", "detail": str(e)})

        def log_message(self, fmt, *args):
            print("%s - %s" % (self.address_string(), fmt % args))

    return Handler


def main():
    p = argparse.ArgumentParser(description="Serve Nordl map catalog API")
    p.add_argument("root", help="Directory containing catalog.json and layer files")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    root = Path(args.root).resolve()
    if not (root / "catalog.json").is_file():
        raise SystemExit(f"missing catalog.json in {root}")
    server = ThreadingHTTPServer((args.host, args.port), make_handler(root))
    print(f"Nordl catalog API on http://{args.host}:{args.port}")
    print(f"root={root}")
    server.serve_forever()


if __name__ == "__main__":
    main()
