# Roadmap

Phased technical rollout for `namecharts.org`. Each phase produces a deployable
increment; phases may overlap in development but are sequenced in dependency
order.

---

## Phase 1 — Foundation & Static Pipeline Baseline

**Goal:** Establish the uv-managed project scaffold, static asset hosting, and
the document-white design token system that all subsequent phases build on.

| Deliverable | Status |
| --- | --- |
| `uv` project configuration (`pyproject.toml`, `.python-version`) | Done |
| Python package scaffold (`src/namecharts_dotorg/`) | Done |
| Runtime deps (`starlette`, `uvicorn`, `jinja2`, `httpx`) + dev tooling (`ruff`, `mypy`, `pytest`) | Done |
| Static asset pipeline (build, optimize, serve) | Done |
| Tailwind CSS configuration (purge, variants, dark mode hooks) | Done |
| Document-white design token system (color, type, spacing, elevation) | Done |
| Base HTML shell and viewport meta for print-optimized rendering | Done |
| CI lint/format gate (`ruff`, `black`, `mypy`) | Done |

**Exit criteria:** `uv run` serves a blank white page with correct viewport
meta, Tailwind utility classes active, and design tokens loaded.

---

## Phase 2 — Static Printable Chart Studio & Software Distribution Hub

**Goal:** Serve authentic print-ready vector PDF/SVG templates directly for
download via a curated studio showcase. Dynamic in-browser rendering is
reserved for Phase 3 (WASM engine); Phase 2 delivers pre-rendered canonical
vector assets with a polished storefront UI and an open-core software showcase.

| Deliverable | Status |
| --- | --- |
| Static download asset storage (`static/downloads/`) for 4–7 gen templates | Done |
| Blank fillable vector SVG templates (4-gen, 5-gen, 6-gen, 7-gen) | Done |
| Placeholder / scaffolded PDF downloads (4-gen, 5-gen, 6-gen, 7-gen) | Done |
| `/studio` route and template — generation cards with download actions | Done |
| `/download/{filename}` endpoint — attachment disposition for vector files | Done |
| Open-Core Software Showcase (crates.io, CLI, WASM badges) | Done |
| Smoke tests for `/studio` and asset resolution | Done |

**Exit criteria:** A visitor to `/studio` sees four chart cards with
ancestors-per-gen, dimensions, and print descriptions, clicks Download PDF or
SVG, and receives a correctly-typed attachment. `pytest`, `ruff`, and `mypy`
all pass.

---

## Phase 3 — WebAssembly Layout Engine Bridge `COMPLETE`

**Goal:** Integrate the `namecharts-core` Rust crate as a WebAssembly binary
in the browser, enabling client-side IR-driven layout and interactive rendering.

| Deliverable | Status |
| --- | --- |
| `namecharts-core` Rust crate — layout, tessellation, label placement, path generation | Done |
| `wasm-bindgen` FFI bindings — typed JS API (`render_chart_wasm`) | Done |
| WASM assets vendored to `static/wasm/` (+ `scripts/sync_wasm.sh`) | Done |
| Canvas/SVG viewport host (`/canvas`) — auto-centering, responsive container | Done |
| Pan and zoom interaction (drag-to-pan, wheel + toolbar zoom, bounds clamp) | Done |
| Synthetic blank IR generator (depths 4–7) driving `render_chart_wasm` | Done |
| Geometry parity tests — `SquareCanonical` vs `CircularSunbeam` at equal depth | Done |
| WASM binary size budget — 96.9 kB gzipped (< 250 kB) | Done |

**Exit criteria:** A browser-hosted canvas loads a static test IR, renders
both motifs, and supports pan/zoom with no visible frame drops at 60 fps —
met; `render_chart_wasm` verified for all 8 motif/depth permutations.

**Exit criteria:** A browser-hosted canvas loads a static test IR, renders
both motifs, and supports pan/zoom with no visible frame drops at 60 fps.

---

## Phase 4 — Public Share Route & Embeddable Web Component

**Goal:** Deliver a token-addressable public chart viewer with
privacy-guarded living-individual wireframing, and a zero-config web component
for third-party embedding.

### 4a — Public Share Route (`/view/<token>`)

| Deliverable | Status |
| --- | --- |
| `/view/<share_token>` route — IR fetch, fixture map, inject to viewer | Done |
| Living-individual redaction pipeline (`living_projection: true` → wireframe) | Done |
| OG/Meta tag injection (title, depth, motif) for social link previews | Done |
| `404` generic error page for missing/invalid tokens | Done |
| Read-only enforcement — no mutation endpoints exposed | Done |

### 4b — `<namecharts-embed>` Web Component

| Deliverable | Status |
| --- | --- |
| `<namecharts-embed>` custom element (Shadow DOM encapsulation) | Done |
| Attribute API: `src`, `motif`, `depth` | Done |
| Responsive auto-fit container sizing | Done |
| `PostMessage` clickmap traversal protocol (`namecharts:cell:select`) | Done |
| CSP enforcement — `frame-src` and `connect-src` restricted to `namecharts.org` | Done |
| Self-loading WASM binary (fetched once per session, cached in browser) | Done |

**Exit criteria:** A `<namecharts-embed>` tag with a valid `src` renders a
fully interactive lineage chart in an iframe or host page; cell selection
dispatches a `PostMessage` to the parent frame. Living-projection nodes
render as dashed gold wireframes with all vital data redacted.

---

## Phase 5 — Namesake Commons Ingress & Custom Domain Routing

**Goal:** Enable diaspora research projects to serve branded, domain-anchored
chart viewers via CNAME routing.

| Deliverable | Status |
| --- | --- |
| Custom domain routing table (domain → `share_token` mapping) | Done |
| CNAME / DNS configuration guide for diaspora project operators | Done |
| Branded page rendering — diaspora domain persists in address bar | Done |
| Footer attribution: "Presented by {domain} · Powered by namecharts.org" | Done |
| First deployment: **AmericanCallaghans.org** CNAME ingress | Done |
| Domain verification / provisioning automation (optional) | Backlog |

**Exit criteria:** A request to `AmericanCallaghans.org` renders the Callaghan
family lineage chart with the custom domain in the address bar and correct
footer attribution.

---

## v0.1.0 — Namesake Commons Launch `COMPLETE`

All five phases shipped: static document studio, interactive WASM canvas,
public share viewer, embeddable web component, and branded diaspora ingress.
`namecharts.org` is a deployable v0.1.0 release.

---

## Phase Summary

| Phase | Name | Dependency |
| --- | --- | --- |
| 1 | Foundation & Static Pipeline Baseline | — |
| 2 | Blank Fillable Chart Vector Studio | Phase 1 |
| 3 | WebAssembly Layout Engine Bridge | Phase 1 |
| 4 | Public Share Route & Embeddable Web Component | Phases 2, 3 |
| 5 | Namesake Commons Ingress & Custom Domain Routing | Phase 4 |

Phases 2 and 3 are parallel-track dependencies of Phase 4. Phase 5 requires
only Phase 4 to be complete.