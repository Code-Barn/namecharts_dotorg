from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent
DOWNLOADS_DIR = BASE_DIR / "static" / "downloads"

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


async def index(request):
    return templates.TemplateResponse(request, "index.html")


async def studio(request):
    return templates.TemplateResponse(request, "studio.html")


async def canvas(request):
    return templates.TemplateResponse(request, "canvas.html")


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
    Route("/download/{filename}", download),
    Route("/health", health),
    Mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static"),
]

app = Starlette(routes=routes)
