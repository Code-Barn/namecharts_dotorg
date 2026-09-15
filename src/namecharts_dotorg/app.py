from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


async def index(request):
    return templates.TemplateResponse(request, "index.html")


async def health(request):
    return JSONResponse({"status": "ok", "app": "namecharts.org"})


routes = [
    Route("/", index),
    Route("/health", health),
    Mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static"),
]

app = Starlette(routes=routes)
