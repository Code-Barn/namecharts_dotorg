import json
from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
DOWNLOADS_DIR = BASE_DIR / "static" / "downloads"
FIXTURES_DIR = BASE_DIR / "static" / "fixtures"

# Public share tokens -> immutable IR fixtures. Unknown tokens 404 (no registry leakage).
VIEWABLE_TOKENS = {
    "demo": "sample_historical.json",
    "demo_historical_kennedy_archive": "sample_historical.json",
}

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


async def index(request):
    return templates.TemplateResponse(request, "index.html")


async def studio(request):
    return templates.TemplateResponse(request, "studio.html")


async def canvas(request):
    return templates.TemplateResponse(request, "canvas.html")


async def embed(request):
    return templates.TemplateResponse(request, "embed.html")


async def view(request):
    share_token = request.path_params["share_token"]
    fixture = VIEWABLE_TOKENS.get(share_token)
    if fixture is None:
        return templates.TemplateResponse(request, "404.html", status_code=404)
    file_path = FIXTURES_DIR / fixture
    if not file_path.is_file():
        return templates.TemplateResponse(request, "404.html", status_code=404)
    ir = json.loads(file_path.read_text(encoding="utf-8"))
    motif = (
        "CircularSunbeam"
        if ir.get("motif", "SquareCanonical") == "CircularSunbeam"
        else "SquareCanonical"
    )
    if request.query_params.get("motif", "").lower() in {"circular", "sunbeam"}:
        motif = "CircularSunbeam"
    return templates.TemplateResponse(
        request,
        "viewer.html",
        {
            "share_token": share_token,
            "tree_purpose": ir.get("tree_purpose", "HISTORICAL_RESEARCH"),
            "researcher_alias": ir.get("researcher_alias", ""),
            "title": ir.get("title", "Namecharts View"),
            "depth": ir.get("depth", 5),
            "motif": motif,
            "ir": ir,
        },
    )


async def health(request):
    return JSONResponse({"status": "ok", "app": "namecharts.org"})


async def download(request):
    filename = request.path_params["filename"]
    # Prevent path traversal — only allow flat filenames in downloads/
    safe_name = Path(filename).name
    if safe_name != filename or "/" in filename or ".." in filename:
        return JSONResponse({"error": "forbidden"}, status_code=403)
    file_path = DOWNLOADS_DIR / safe_name
    if not file_path.is_file():
        return JSONResponse({"error": "not found"}, status_code=404)
    media_type = "application/pdf" if safe_name.endswith(".pdf") else "image/svg+xml"
    return FileResponse(
        path=str(file_path),
        media_type=media_type,
        filename=safe_name,
    )


routes = [
    Route("/", index),
    Route("/studio", studio),
    Route("/canvas", canvas),
    Route("/embed", embed),
    Route("/view/{share_token}", view),
    Route("/download/{filename}", download),
    Route("/health", health),
    Mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static"),
]

app = Starlette(routes=routes)
