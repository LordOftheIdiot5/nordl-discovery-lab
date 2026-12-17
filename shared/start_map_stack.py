"""Start catalog API and viewer HTTP server in one process group.

Usage (from repo root):

    python shared/start_map_stack.py
    python shared/start_map_stack.py --catalog-port 9876 --viewer-port 5500
    python shared/start_map_stack.py --catalog-dir %TEMP%\\nordl-prod-catalog

Then open:
    http://127.0.0.1:5500/index.html
    (API defaults to http://127.0.0.1:9876 in the viewers)

Ctrl+C stops both.
"""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
from pathlib import Path


def default_catalog_dir() -> Path:
    # Windows TEMP or /tmp
    base = os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp"
    return Path(base) / "nordl-prod-catalog"


def main():
    root = Path(__file__).resolve().parents[1]  # shared/
    repo = root.parent
    geo = root / "geoengine"
    viewer = root / "viewer"

    p = argparse.ArgumentParser(description="Start Nordl catalog + map viewer servers")
    p.add_argument("--catalog-dir", type=Path, default=None)
    p.add_argument("--catalog-port", type=int, default=9876)
    p.add_argument("--viewer-port", type=int, default=5500)
    p.add_argument(
        "--publish",
        action="store_true",
        help="Run publish_production_demo into catalog-dir before serving",
    )
    args = p.parse_args()

    cat_dir = args.catalog_dir or default_catalog_dir()
    cat_dir = Path(os.path.expandvars(str(cat_dir))).expanduser()

    if args.publish or not (cat_dir / "catalog.json").is_file():
        pub = geo / "publish_production_demo.py"
        print(f"Publishing demo catalog → {cat_dir}")
        subprocess.check_call([sys.executable, str(pub), str(cat_dir)], cwd=str(geo))

    serve = geo / "serve_catalog.py"
    if not serve.is_file():
        raise SystemExit(f"missing {serve}")
    if not viewer.is_dir():
        raise SystemExit(f"missing {viewer}")

    procs = []

    def stop(_sig=None, _frame=None):
        for pr in procs:
            try:
                pr.terminate()
            except Exception:
                pass
        for pr in procs:
            try:
                pr.wait(timeout=3)
            except Exception:
                try:
                    pr.kill()
                except Exception:
                    pass
        sys.exit(0)

    signal.signal(signal.SIGINT, stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, stop)

    print(f"Catalog API  http://127.0.0.1:{args.catalog_port}  root={cat_dir}")
    print(f"Viewer       http://127.0.0.1:{args.viewer_port}/index.html")
    print(f"Split        http://127.0.0.1:{args.viewer_port}/split.html")
    print("Ctrl+C to stop both.\n")

    procs.append(
        subprocess.Popen(
            [sys.executable, str(serve), str(cat_dir), "--port", str(args.catalog_port)],
            cwd=str(geo),
        )
    )
    procs.append(
        subprocess.Popen(
            [sys.executable, "-m", "http.server", str(args.viewer_port)],
            cwd=str(viewer),
        )
    )

    # Wait until one exits (or Ctrl+C)
    while True:
        for pr in procs:
            code = pr.poll()
            if code is not None:
                print(f"Process exited with {code}; shutting down.")
                stop()
        time.sleep(0.4)


if __name__ == "__main__":
    main()
