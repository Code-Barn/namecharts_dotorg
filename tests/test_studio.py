import pytest
from httpx import ASGITransport, AsyncClient

from namecharts_dotorg.app import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.anyio
async def test_studio_returns_200(client):
    response = await client.get("/studio")
    assert response.status_code == 200


@pytest.mark.anyio
@pytest.mark.parametrize("gen", ["4", "5", "6", "7"])
async def test_studio_lists_each_generation(client, gen):
    response = await client.get("/studio")
    assert response.status_code == 200
    assert f"{gen}-Generation" in response.text


@pytest.mark.anyio
async def test_studio_uses_2x2_grid(client):
    response = await client.get("/studio")
    assert response.status_code == 200
    assert "grid-cols-1 md:grid-cols-2 gap-6" in response.text


@pytest.mark.anyio
async def test_studio_has_download_actions(client):
    response = await client.get("/studio")
    assert response.status_code == 200
    assert "> PDF" in response.text
    assert "> SVG" in response.text
    assert "/download/namechart_4gen_blank.pdf" in response.text
    assert "/download/namechart_7gen_blank.svg" in response.text


@pytest.mark.anyio
@pytest.mark.parametrize("gen", ["4", "5", "6", "7"])
async def test_studio_embeds_vector_thumbnails(client, gen):
    response = await client.get("/studio")
    assert response.status_code == 200
    assert f'src="/static/downloads/namechart_{gen}gen_blank.svg"' in response.text
    assert f"{gen} Gen Preview" in response.text


@pytest.mark.anyio
@pytest.mark.parametrize(
    "filename, content_type",
    [
        ("namechart_6gen_blank.svg", ["image/svg+xml", "application/octet-stream"]),
        ("namechart_4gen_blank.svg", ["image/svg+xml", "application/octet-stream"]),
        ("namechart_7gen_blank.svg", ["image/svg+xml", "application/octet-stream"]),
    ],
)
async def test_download_svg_resolves(client, filename, content_type):
    response = await client.get(f"/download/{filename}")
    assert response.status_code == 200
    assert response.headers["content-type"] in content_type


@pytest.mark.anyio
@pytest.mark.parametrize("gen", ["4", "5", "6", "7"])
async def test_download_pdf_resolves(client, gen):
    response = await client.get(f"/download/namechart_{gen}gen_blank.pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"


@pytest.mark.anyio
async def test_download_rejects_path_traversal(client):
    response = await client.get("/download/..%2Fpyproject.toml")
    assert response.status_code in (403, 404)


@pytest.mark.anyio
async def test_download_missing_file_returns_404(client):
    response = await client.get("/download/not_a_real_file.svg")
    assert response.status_code == 404
