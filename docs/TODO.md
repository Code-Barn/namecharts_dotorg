# TODO

Synchronized task checklist mirroring [ROADMAP.md](ROADMAP.md).
Items marked `[x]` are complete; `[ ]` are ready for implementation.

---

## Phase 1 — Foundation & Static Pipeline Baseline `COMPLETE`

- [x] uv project scaffold (`pyproject.toml`, `.python-version`)
- [x] Python package created (`src/namecharts_dotorg/__init__.py`)
- [x] Runtime deps (`starlette`, `uvicorn`, `jinja2`, `httpx`) + dev tooling (`ruff`, `mypy`, `pytest`)
- [x] README.md authored with boundary invariants and quickstart
- [x] Architecture documentation (`docs/ARCHITECTURE.md`)
- [x] Roadmap documentation (`docs/ROADMAP.md`)
- [x] Static asset pipeline build script (`scripts/build_css.sh`, Tailwind CLI)
- [x] Tailwind CSS configuration (purge/content, variants, dark mode hooks)
- [x] Document-white design token system (brand teal, canvas base/paper/border, font families)
- [x] Base HTML shell (`base.html`) + landing page (`index.html`) with print-optimized viewport meta
- [x] CI lint/format gate (`ruff` check/format, `mypy`) — passing

---

## Phase 2 — Static Printable Chart Studio & Software Distribution Hub `COMPLETE`

- [x] Static download asset storage (`static/downloads/`) for 4–7 gen templates
- [x] Blank fillable vector SVG templates (4-gen, 5-gen, 6-gen, 7-gen)
- [x] Placeholder / scaffolded PDF downloads (4-gen, 5-gen, 6-gen, 7-gen)
- [x] `/studio` route and template — generation cards with download actions
- [x] `/download/{filename}` endpoint — attachment disposition for vector files
- [x] Open-Core Software Showcase (crates.io, CLI, WASM badges) on `/studio` and `/`
- [x] Smoke tests for `/studio` and asset resolution — 15 passing

---

## Phase 3 — WebAssembly Layout Engine Bridge `COMPLETE`

- [x] `namecharts-core` Rust crate (layout, tessellation, path generation) — vendored from `iyou_name`
- [x] `wasm-bindgen` FFI bindings — typed JS API (`render_chart_wasm`)
- [x] WASM assets vendored to `static/wasm/` + `scripts/sync_wasm.sh`
- [x] Canvas/SVG viewport host (`/canvas`) — auto-centering, responsive container
- [x] Pan and zoom interaction (drag-to-pan, wheel + toolbar zoom, bounds clamp)
- [x] Synthetic blank IR generator (depths 4–7) driving `render_chart_wasm`
- [x] Geometry parity — both motifs (`SquareCanonical` / `CircularSunbeam`) at all depths verified
- [x] Open-Core Software Showcase (crates.io, CLI, WASM badges) on `/studio` and `/`
- [x] WASM binary size budget — 96.9 kB gzipped (< 250 kB)
- [x] Smoke tests for `/canvas` route and WASM assets — 10 passing

---

## Phase 4 — Public Share Route & Embeddable Web Component `COMPLETE`

### 4a — Public Share Route (`/view/<token>`)

- [x] `/view/<share_token>` route — IR fetch, schema validation, sanitization
- [x] Living-individual redaction pipeline (`living_projection: true` → wireframe)
- [x] OG/Meta tag injection for social link previews
- [x] `404` generic error page for missing/invalid tokens
- [x] Read-only enforcement — no mutation endpoints

### 4b — `<namecharts-embed>` Web Component

- [x] `<namecharts-embed>` custom element (Shadow DOM encapsulation)
- [x] Attribute API: `src`, `motif`, `depth`
- [x] Responsive auto-fit container sizing
- [x] `PostMessage` clickmap traversal protocol (`namecharts:cell:select`)
- [x] CSP enforcement (`frame-src`, `connect-src` → `namecharts.org`)
- [x] Self-loading WASM binary (fetched once, cached per session)

- [x] `/embed` developer docs page with live demo + copy-paste snippets (web component & iframe)
- [x] `namecharts.federated_lineage.v1` sample fixture (`sample_historical.json`, Kennedy archive)
- [x] Smoke tests for viewer, embed, fixture, and redaction — 13 passing

---

## Phase 5 — Namesake Commons Ingress & Custom Domain Routing `COMPLETE`

- [x] Custom domain routing table (domain → `share_token`) in `src/namecharts_dotorg/ingress.py`
- [x] Host-header inspection middleware / resolver (`resolve_custom_domain` — lowercase, port-stripped)
- [x] CNAME / DNS configuration guide for diaspora operators (`docs/CNAME_GUIDE.md`)
- [x] Branded page rendering (custom domain in address bar)
- [x] Footer attribution: "Presented by {domain} · Powered by namecharts.org"
- [x] First deployment: **AmericanCallaghans.org** CNAME ingress
- [x] Irish-American namesake diaspora fixture (`callaghan_diaspora.json`, NAMESAKE_COMMONS)
- [x] Ingress tests — host routing, branded rendering, fallback, fixture integrity
- [x] Domain verification / provisioning automation (optional)

---

## v0.1.0 — Release Complete ✅

All five roadmap phases are shipped. `namecharts.org` serves the static
document studio, interactive WASM canvas, public share viewer, embeddable web
component, and branded diaspora ingress.

## Post-v0.1.0 — Backlog