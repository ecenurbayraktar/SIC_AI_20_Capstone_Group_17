"""Serve the exported Expo web app from the API server, so one address works in a desktop browser.

Build the web app once (``cd app && npm run build:web``), then start the API as usual and open
http://localhost:8000. The page and the API share the address, so no CORS setting is needed.
If the build folder is missing, the server stays API-only, as before.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse

DEFAULT_WEB_DIR = Path(__file__).resolve().parent.parent / "app" / "dist"


def mount_web_app(app: FastAPI, web_dir: str | Path) -> bool:
    """Add a catch-all GET route serving `web_dir`. Call it after every API route is registered.

    Files in the folder are served as they are; any other path gets ``index.html`` so the app's own
    router can show the right screen after a page reload. Returns False when there is no build.
    """
    root = Path(web_dir).resolve()
    index = root / "index.html"
    if not index.is_file():
        return False

    @app.get("/{path:path}", include_in_schema=False)
    def web_app(path: str, request: Request) -> FileResponse:
        candidate = (root / path).resolve()
        if path and candidate.is_relative_to(root) and candidate.is_file():
            # Hashed bundles never change; index.html must always be fresh so a new build shows up.
            return FileResponse(candidate, headers={"Cache-Control": "public, max-age=31536000, immutable"}
                                if "/_expo/" in f"/{path}" else None)
        if Path(path).suffix and "text/html" not in request.headers.get("accept", ""):
            # A missing script, image or font: a real 404 instead of the HTML page.
            raise HTTPException(status_code=404, detail="Not Found")
        return FileResponse(index, headers={"Cache-Control": "no-cache"})

    return True
