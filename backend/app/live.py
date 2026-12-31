"""The live site: the API and the built frontend on one address. Started by deploy.py."""

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .main import app


def serve_frontend(api: FastAPI, folder: Path) -> None:
    api.mount("/assets", StaticFiles(directory=folder / "assets"))

    @api.get("/{path:path}", include_in_schema=False)
    def page(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(404, "Not found.")
        # React shows the right page for the address. Never cached, so updates appear at once.
        return FileResponse(folder / "index.html", headers={"Cache-Control": "no-cache"})


if "FRONTEND_DIR" in os.environ:
    serve_frontend(app, Path(os.environ["FRONTEND_DIR"]))
