import json
from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from .ingress import resolve_custom_domain

BASE_DIR = Path(__file__).resolve().parent
DOWNLOADS_DIR = BASE_DIR / "static" / "downloads"
FIXTURES_DIR = BASE_DIR / "static" / "fixtures"

# Public share tokens -> immutable IR fixtures. Unknown tokens 404 (no registry leakage).
VIEWABLE_TOKENS = {
    "demo": "sample_historical.json",
    "demo_historical_kennedy_archive": "sample_historical.json",
    "callaghan_american_diaspora": "callaghan_diaspora.json",
}

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def _viewer_context(ir: dict, share_token: str, motif: str, *, custom: dict | None) -> dict:
    """Build the shared viewer.html context, adding branded variant when `custom` is set."""
    display_domain = custom["display_domain"] if custom else ""
    return {
        "share_token": share_token,
        "tree_purpose": ir.get("tree_purpose", "HISTORICAL_RESEARCH"),
        "researcher_alias": ir.get("researcher_alias", ""),
        "title": ir.get("title", "Namecharts View"),
        "attribution": ir.get("attribution", ""),
        "depth": ir.get("depth", 5),
        "motif": motif,
        "ir": ir,
        "is_custom_domain": custom is not None,
        "custom_domain": display_domain,
        "custom_attribution": (
            f"Presented by {display_domain} · Powered by namecharts.org" if custom else ""
        ),
    }


def _render_viewer(request, ir: dict, share_token: str, *, custom: dict | None = None):
    motif = (
        "CircularSunbeam"
        if ir.get("motif", "SquareCanonical") == "CircularSunbeam"
        else "SquareCanonical"
    )
    if request.query_params.get("motif", "").lower() in {"circular", "sunbeam"}:
        motif = "CircularSunbeam"
    context = _viewer_context(ir, share_token, motif, custom=custom)
    return templates.TemplateResponse(request, "viewer.html", context)


async def index(request):
    # Namesake Commons ingress: a mapped custom-domain host serves its diaspora
    # chart directly on "/" with the custom domain preserved in the browser.
    host = request.headers.get("host") or request.url.hostname or ""
    custom = resolve_custom_domain(host)
    if custom is not None:
        fixture = VIEWABLE_TOKENS.get(custom["share_token"])
        if fixture is not None:
            file_path = FIXTURES_DIR / fixture
            if file_path.is_file():
                ir = json.loads(file_path.read_text(encoding="utf-8"))
                return _render_viewer(request, ir, custom["share_token"], custom=custom)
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
    return _render_viewer(request, ir, share_token)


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
