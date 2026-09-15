import pytest
from httpx import ASGITransport, AsyncClient

from namecharts_dotorg.app import app
from namecharts_dotorg.ingress import (
    CUSTOM_DOMAIN_MAP,
    DOMAIN_DISPLAY_NAMES,
    normalize_host,
    resolve_custom_domain,
)

FIXTURE_PATH = "static/fixtures/callaghan_diaspora.json"


def _load_fixture():
    import json
    from pathlib import Path

    app_dir = Path(__file__).resolve().parents[1] / "src" / "namecharts_dotorg"
    return json.loads((app_dir / FIXTURE_PATH).read_text(encoding="utf-8"))


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# ── resolve_custom_domain unit tests ───────────────────────────────────────────


def test_resolve_americancallaghans_org():
    result = resolve_custom_domain("americancallaghans.org")
    assert result is not None
    assert result["share_token"] == "callaghan_american_diaspora"
    assert result["display_domain"] == "AmericanCallaghans.org"


def test_resolve_callaghan_subdomain():
    result = resolve_custom_domain("callaghan.namecharts.org")
    assert result is not None
    assert result["share_token"] == "callaghan_american_diaspora"


def test_resolve_first_party_returns_none():
    for host in ("namecharts.org", "127.0.0.1", "localhost"):
        assert resolve_custom_domain(host) is None


def test_resolve_unmapped_returns_none():
    assert resolve_custom_domain("randomdomain.org") is None


def test_resolve_strips_port():
    result = resolve_custom_domain("americancallaghans.org:8080")
    assert result is not None
    assert result["domain"] == "americancallaghans.org"


def test_resolve_strips_trailing_dot():
    result = resolve_custom_domain("americancallaghans.org.")
    assert result is not None
    assert result["domain"] == "americancallaghans.org"


def test_resolve_normalizes_case():
    result = resolve_custom_domain("AMERICANCALLAGHANS.ORG")
    assert result is not None
    assert result["domain"] == "americancallaghans.org"


def test_normalize_host_basic():
    assert normalize_host("Example.com") == "example.com"
    assert normalize_host(" host:8080 ") == "host"
    assert normalize_host("x.y.z.") == "x.y.z"


def test_normalize_host_empty():
    assert normalize_host("") == ""
    assert normalize_host("   ") == ""


# ── Route-level ingress tests ─────────────────────────────────────────────────


@pytest.mark.anyio
async def test_index_default_host_serves_homepage(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "namecharts.org" in response.text
    assert "__NAMECHARTS_IR__" not in response.text


@pytest.mark.anyio
async def test_custom_domain_renders_branded_viewer():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://americancallaghans.org") as c:
        response = await c.get("/")
        assert response.status_code == 200
        assert "__NAMECHARTS_IR__" in response.text
        assert "AmericanCallaghans.org" in response.text
        assert "Powered by namecharts.org" in response.text


@pytest.mark.anyio
async def test_callaghan_share_token_view_returns_200(client):
    response = await client.get("/view/callaghan_american_diaspora")
    assert response.status_code == 200
    assert "Michael Callaghan" in response.text


@pytest.mark.anyio
async def test_callaghan_fixture_served_as_static_json(client):
    response = await client.get(f"/{FIXTURE_PATH}")
    assert response.status_code == 200
    assert "callaghan_american_diaspora" in response.text
    assert '"living_projection": true' in response.text


@pytest.mark.anyio
async def test_unmapped_custom_domain_falls_back_gracefully():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://randomdomain.org") as c:
        response = await c.get("/")
        assert response.status_code == 200
        assert "namecharts.org" in response.text


@pytest.mark.anyio
async def test_custom_domain_banner_not_on_default(client):
    response = await client.get("/view/demo")
    assert response.status_code == 200
    assert "Powered by namecharts.org" not in response.text
    assert "namecharts.org" in response.text


@pytest.mark.anyio
async def test_callaghan_viewer_displays_attribution(client):
    response = await client.get("/view/callaghan_american_diaspora")
    assert response.status_code == 200
    assert "County Cork to the Midwest" in response.text
    assert "privacy" in response.text.lower()


# ── Fixture schema / integrity tests ──────────────────────────────────────────


def test_fixture_valid_schema():
    ir = _load_fixture()
    assert ir["schema"] == "namecharts.federated_lineage.v1"
    assert ir["share_token"] == "callaghan_american_diaspora"
    assert ir["tree_purpose"] == "NAMESAKE_COMMONS"
    assert ir["researcher_alias"] == "@callaghan_heritage"
    assert ir["attribution"] == "American Callaghans Diaspora Project"
    assert ir["depth"] == 5
    assert ir["root"]["name"] == "Michael Callaghan"
    assert ir["root"]["generation"] == 1


def test_fixture_has_living_projection():
    ir = _load_fixture()
    living = [n for n in ir["nodes"] if n.get("living_projection")]
    assert len(living) >= 1
    for node in living:
        assert node["name"], "living node should carry placeholder name to be redacted"


def test_fixture_generation_coverage():
    ir = _load_fixture()
    gens = {n["generation"] for n in ir["nodes"]}
    assert gens == {2, 3, 4, 5}


def test_fixture_slots_unique_and_canonical():
    ir = _load_fixture()
    slots = {ir["root"]["slot"]}
    for node in ir["nodes"]:
        assert isinstance(node["slot"], str)
        assert node["slot"] not in slots
        slots.add(node["slot"])
    valid = {
        "0",
        "1",
        "2",
        *(f"{q}{i}" for q in "ABCD" for i in ["", "1", "2", "11", "12", "21", "22"]),
    }
    assert slots <= valid


def test_fixture_wasm_assets_exist():
    from pathlib import Path

    wasm_js = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "namecharts_dotorg"
        / "static"
        / "wasm"
        / "namecharts_core.js"
    )
    wasm_bg = wasm_js.parent / "namecharts_core_bg.wasm"
    assert wasm_js.is_file(), "WASM JS glue not found"
    assert wasm_bg.is_file(), "WASM binary not found"


# ── CUSTOM_DOMAIN_MAP guardrail ───────────────────────────────────────────────


def test_domain_map_has_no_first_party():
    assert "namecharts.org" not in CUSTOM_DOMAIN_MAP


def test_display_names_cover_map():
    for domain in CUSTOM_DOMAIN_MAP:
        assert domain in DOMAIN_DISPLAY_NAMES
