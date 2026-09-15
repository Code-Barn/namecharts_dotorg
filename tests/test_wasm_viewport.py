import pytest
from httpx import ASGITransport, AsyncClient

from namecharts_dotorg.app import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.anyio
async def test_canvas_route_returns_200(client):
    response = await client.get("/canvas")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_canvas_has_viewport_and_hud(client):
    response = await client.get("/canvas")
    assert response.status_code == 200
    assert 'id="chart-viewport"' in response.text
    assert 'id="wasm-status"' in response.text
    assert "data-motif=" in response.text
    assert "data-depth=" in response.text


@pytest.mark.anyio
@pytest.mark.parametrize("depth", ["4", "5", "6", "7"])
async def test_canvas_lists_all_depths(client, depth):
    response = await client.get("/canvas")
    assert response.status_code == 200
    assert f'data-depth="{depth}"' in response.text
    assert f"{depth} Gen" in response.text


@pytest.mark.anyio
async def test_canvas_both_motifs_present(client):
    response = await client.get("/canvas")
    assert response.status_code == 200
    assert 'data-motif="SquareCanonical"' in response.text
    assert 'data-motif="CircularSunbeam"' in response.text


@pytest.mark.anyio
async def test_canvas_loads_viewport_module(client):
    response = await client.get("/canvas")
    assert response.status_code == 200
    assert "/static/js/wasm_viewport.js" in response.text


@pytest.mark.anyio
async def test_wasm_js_glue_available(client):
    response = await client.get("/static/wasm/namecharts_core.js")
    assert response.status_code == 200
    assert response.headers["content-type"].split(";")[0] in {
        "application/javascript",
        "text/javascript",
        "application/octet-stream",
    }
    assert "render_chart_wasm" in response.text


@pytest.mark.anyio
async def test_wasm_binary_available(client):
    response = await client.get("/static/wasm/namecharts_core_bg.wasm")
    assert response.status_code == 200
    assert response.headers["content-type"] in {
        "application/wasm",
        "application/octet-stream",
    }
    assert response.content[:8] == b"\x00asm\x01\x00\x00\x00"
