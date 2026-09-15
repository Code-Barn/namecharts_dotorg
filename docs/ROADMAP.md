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

## Phase 2 — Blank Fillable Chart Vector Studio

**Goal:** Pure vector PDF/SVG generation for 4-gen through 7-gen blank
fillable chart sheets optimized for pen-and-ink research annotation.

| Deliverable | Status |
| --- | --- |
| Vector layout engine prototype (Rust or Python-native path builder) | Pending |
| `SquareCanonical` motif — mitered rectilinear cell tessellation (4–7 gen) | Pending |
| `CircularSunbeam` motif — concentric polar annular wedge tessellation (4–7 gen) | Pending |
| Blank fillable PDF export (vector paths only; no rasterization) | Pending |
| Blank fillable SVG export (inline styles, accessible text) | Pending |
| Media size presets: US Letter (8.5×11), Tabloid (11×17), Poster (24×36) | Pending |
| Margin annotation ruled lines for pen-and-ink notes | Pending |
| Download endpoint / client-side generation trigger | Pending |

**Exit criteria:** A user can select motif, generation depth, and media size,
and download a print-ready vector chart with no data — pure blank fillable
layout.

---

## Phase 3 — WebAssembly Layout Engine Bridge

**Goal:** Integrate the `namecharts-core` Rust crate as a WebAssembly binary
in the browser, enabling client-side IR-driven layout and interactive rendering.

| Deliverable | Status |
| --- | --- |
| `namecharts-core` Rust crate — layout, tessellation, label placement, path generation | Pending |
| `wasm-bindgen` FFI bindings — typed JS API for core layout functions | Pending |
| WASM binary build pipeline (release, optimize, gzip/brotli) | Pending |
| Canvas/SVG viewport host — auto-centering, responsive container sizing | Pending |
| Pan and zoom interaction (mouse wheel + drag, touch pinch) | Pending |
| Geometry parity tests — `SquareCanonical` vs `CircularSunbeam` at equal depth | Pending |
| WASM binary size budget (< 250 kB gzipped) | Pending |

**Exit criteria:** A browser-hosted canvas loads a static test IR, renders
both motifs, and supports pan/zoom with no visible frame drops at 60 fps.

---

## Phase 4 — Public Share Route & Embeddable Web Component

**Goal:** Token-addressable public chart viewing, living-individual redaction,
and a reusable `<namecharts-embed>` web component for third-party pages.

### 4a — Public Share Route (`/view/<share_token>`)

| Deliverable | Status |
| --- | --- |
| `/view/<share_token>` route — IR fetch, schema validation, sanitization | Pending |
| Living-individual redaction pipeline (`living_projection: true` → wireframe) | Pending |
| OG/Meta tag injection (title, depth, motif) for social link previews | Pending |
| `404` generic error page for missing/invalid tokens | Pending |
| Read-only enforcement — no mutation endpoints exposed | Pending |

### 4b — `<namecharts-embed>` Web Component

| Deliverable | Status |
| --- | --- |
| `<namecharts-embed>` custom element (Shadow DOM encapsulation) | Pending |
| Attribute API: `src`, `motif`, `depth` | Pending |
| Responsive auto-fit container sizing | Pending |
| `PostMessage` clickmap traversal protocol (`namecharts:cell:select`) | Pending |
| CSP enforcement — `frame-src` and `connect-src` restricted to `namecharts.org` | Pending |
| Self-loading WASM binary (fetched once per session, cached in browser) | Pending |

**Exit criteria:** A `<namecharts-embed>` tag with a valid `src` renders a
fully interactive lineage chart in an iframe or host page; cell selection
dispatches a `PostMessage` to the parent frame.

---

## Phase 5 — Namesake Commons Ingress & Custom Domain Routing

**Goal:** Enable diaspora research projects to serve branded, domain-anchored
chart viewers via CNAME routing.

| Deliverable | Status |
| --- | --- |
| Custom domain routing table (domain → `share_token` mapping) | Pending |
| CNAME / DNS configuration guide for diaspora project operators | Pending |
| Branded page rendering — diaspora domain persists in address bar | Pending |
| Footer attribution: "Presented by {domain} · Powered by namecharts.org" | Pending |
| First deployment: **AmericanCallaghans.org** CNAME ingress | Pending |
| Domain verification / provisioning automation (optional) | Pending |

**Exit criteria:** A request to `AmericanCallaghans.org` renders the Callaghan
family lineage chart with the custom domain in the address bar and correct
footer attribution.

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