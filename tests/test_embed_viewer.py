import pytest
from httpx import ASGITransport, AsyncClient

from namecharts_dotorg.app import app

FIXTURE_PATH = "static/fixtures/sample_historical.json"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def load_fixture():
    import json
    from pathlib import Path

    app_dir = Path(__file__).resolve().parents[1] / "src" / "namecharts_dotorg"
    return json.loads((app_dir / FIXTURE_PATH).read_text(encoding="utf-8"))


@pytest.mark.anyio
async def test_view_demo_returns_200(client):
    response = await client.get("/view/demo")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_view_share_token_returns_200(client):
    response = await client.get("/view/demo_historical_kennedy_archive")
    assert response.status_code == 200
    assert "John Fitzgerald Kennedy" in response.text


@pytest.mark.anyio
async def test_view_attrs_ir_and_wireframe(client):
    response = await client.get("/view/demo")
    assert response.status_code == 200
    assert "window.__NAMECHARTS_IR__ = " in response.text
    assert "__NAMECHARTS_MOTIF__" in response.text
    assert "researcher_alias" in response.text
    assert "living_projection" in response.text
    assert "Privacy-Protected View" in response.text


@pytest.mark.anyio
async def test_view_default_motif_square(client):
    response = await client.get("/view/demo")
    assert response.status_code == 200
    assert '__NAMECHARTS_MOTIF__ = "SquareCanonical"' in response.text


@pytest.mark.anyio
async def test_view_motif_query_param_circular(client):
    response = await client.get("/view/demo?motif=circular")
    assert response.status_code == 200
    assert '__NAMECHARTS_MOTIF__ = "CircularSunbeam"' in response.text


@pytest.mark.anyio
async def test_view_unknown_token_404(client):
    response = await client.get("/view/nonexistent_token_xyz")
    assert response.status_code == 404
    assert "404" in response.text


@pytest.mark.anyio
async def test_embed_route_returns_200(client):
    response = await client.get("/embed")
    assert response.status_code == 200
    assert "<namecharts-embed" in response.text
    assert "/static/js/namecharts_embed.js" in response.text


@pytest.mark.anyio
async def test_embed_demo_uses_fixture(client):
    response = await client.get("/embed")
    assert response.status_code == 200
    assert "/static/fixtures/sample_historical.json" in response.text
    assert "namecharts:cell:select" in response.text


@pytest.mark.anyio
async def test_embed_js_available(client):
    response = await client.get("/static/js/namecharts_embed.js")
    assert response.status_code == 200
    assert response.headers["content-type"].split(";")[0] in {
        "application/javascript",
        "text/javascript",
        "application/octet-stream",
    }
    assert response.text.count("namecharts-embed") >= 1
    assert "customElements.define" in response.text
    assert "namecharts:cell:select" in response.text
    assert "postMessage" in response.text


@pytest.mark.anyio
async def test_fixture_json_served_as_js(client):
    response = await client.get("/static/fixtures/sample_historical.json")
    assert response.status_code == 200
    assert "namecharts.federated_lineage.v1" in response.text
    assert '"living_projection": true' in response.text


def test_fixture_has_living_projection():
    ir = load_fixture()
    living = [n for n in ir["nodes"] if n.get("living_projection")]
    assert living, "fixture must contain at least one living_projection node"
    for node in living:
        assert node["name"], "living node should carry a placeholder name to be redacted"


def test_fixture_depths_consistent():
    ir = load_fixture()
    assert ir["depth"] == 5
    assert ir["share_token"] == "demo_historical_kennedy_archive"
    assert ir["researcher_alias"] == "@american_historical_archive"
    assert ir["tree_purpose"] == "HISTORICAL_RESEARCH"
    assert ir["schema"] == "namecharts.federated_lineage.v1"
    assert ir["root"]["name"] == "John Fitzgerald Kennedy"
    gens = {n["generation"] for n in ir["nodes"]}
    assert gens == {2, 3, 4, 5}


def test_fixture_slots_unique_and_strings():
    ir = load_fixture()
    slots = {ir["root"]["slot"]}
    for node in ir["nodes"]:
        assert isinstance(node["slot"], str)
        assert node["slot"] not in slots
        slots.add(node["slot"])
    assert "0" in slots
    full = {2: 2, 3: 4, 4: 8, 5: 16}
    for gen, count in full.items():
        gen_slots = [n["slot"] for n in ir["nodes"] if n["generation"] == gen]
        # generations 2-4 fully populated; gen 5 is the partial ancestry frontier
        expected = count if gen < 5 else min(count, len(gen_slots))
        assert len(gen_slots) == expected, f"gen {gen} expected {expected} slots"

    consumed = {n["slot"] for n in ir["nodes"]}
    valid = {
        "0",
        "1",
        "2",
        *(f"{q}{i}" for q in "ABCD" for i in ["", "1", "2", "11", "12", "21", "22"]),
    }
    assert consumed <= valid
