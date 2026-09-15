# Architecture

`namecharts.org` is a stateless rendering plane. It consumes sanitized lineage
data produced upstream by `iyou_name` and renders it as printable vectors and
live-interactive WebAssembly views. It holds no durable state, manages no user
accounts, and stores no cleartext living-person records.

---

## 1. Stateless Vector Architecture

### 1.1 IR Schema Contract

All chart content originates as `namecharts.federated_lineage.v1` JSON
Intermediate Representation (IR) payloads emitted by `iyou_name`.

| Property | Rule |
| --- | --- |
| `share_token` | High-entropy UUIDv4 key; opaque to clients; maps to one IR payload. |
| `living_projection` | Boolean per-node; `true` = living individual, triggers redaction. |
| `researcher_alias` | Optional attribution watermark string; rendered beside charts. |
| `nodes` | Array of lineage nodes (ancestors); every node carries a generation depth. |
| `vitals` | Living nodes: all vitals wiped; deceased/historical nodes: preserved. |

The IR schema version (`federated_lineage.v1`) is published and governed in the
`iyou_name` repository; `namecharts.org` consumes only immutable, signed
versions of this schema.

### 1.2 Rendering Pipeline

```
┌──────────────┐   JSON IR + share_token   ┌─────────────────────────┐
│   iyou_name  │ ──────────────────────────►│   namecharts.org        │
│  (upstream)  │   HTTP POST / API fetch    │                         │
└──────────────┘                           │  1. Validate IR schema   │
                                           │  2. Sanitize redactions  │
                                           │  3. Layout geometry      │
                                           │  4. Render vectors       │
                                           └─────────────────────────┘
```

**Rendering is a pure function:**

```
render(ir_payload, motif, depth) → VectorArtifact (PDF | SVG | Canvas)
```

- **No server-side IR mutation** — the payload is consumed as-is after
  validation.
- **Client-side or static-edge rendering** — layout computation and vector
  emission happen entirely in the browser (WebAssembly) or at an edge function
  layer; no server-generated rasterization occurs for interactive views.

### 1.3 `namecharts-core` WebAssembly Bridge

The layout engine (`namecharts-core`) is a Rust crate compiled to WebAssembly
via `wasm-bindgen` and consumed by the browser.

| Component | Responsibility |
| --- | --- |
| `namecharts-core` (Rust) | Geometry computation, cell tessellation, label placement, vector path generation. |
| `wasm-bindgen` FFI | Typed bindings exposing core layout functions to JavaScript. |
| Browser host | Canvas/SVG viewport, user interaction, container sizing. |

The WASM binary is a **stateless computation unit** — it receives IR data and
returns pre-tessellated vector geometry with no persistent side effects.

### 1.4 Symmetrical Geometry Parity

Two motifs are supported; both must produce geometrically equivalent information
at equivalent depths:

| Motif | Geometry | Cell Shape | Coordinate System |
| --- | --- | --- | --- |
| `SquareCanonical` | Mitered rectilinear | Axis-aligned rectangles | Cartesian `(x, y)` |
| `CircularSunbeam` | Concentric polar annular | Radial wedges + annular rings | Polar `(θ, r)` |

**Parity invariant:** For a given IR payload at the same generation depth, both
motifs must encode identical lineage information and permit identical data
retrieval on cell interaction (click/tap).

---

## 2. Editorial Neutrality & The Unlisted Model

### 2.1 No Centralized Platform Gallery

`namecharts.org` does **not** maintain:

- A curated catalog of historical or political figures.
- An editorially managed gallery of public charts.
- Any recommendation, discovery, or browse interface over stored content.

Charts are addressed exclusively via their opaque `share_token`. If a token is
not known to a client, the chart is not discoverable. There is no index.

### 2.2 Researcher Attribution

When a chart was created or annotated with attribution metadata, the
`researcher_alias` field is rendered as a subtle, non-clickable watermark in
the chart footer:

```
┌──────────────────────────────────────────┐
│                                          │
│              [ chart content ]           │
│                                          │
├──────────────────────────────────────────┤
│ Research: genealogist_jane  ·  2026-01-05│
└──────────────────────────────────────────┘
```

The watermark is **static and non-interactive** — it provides attribution
without creating a link to any external platform.

### 2.3 Living Individual Handling

Nodes with `"living_projection": true` are subject to the **ancestry frontier
redaction protocol**:

1. **Hollow wireframe cells** — the cell outline is drawn as a dashed-border
   "ancestry frontier" with a translucent fill.
2. **Vitals wiped** — all name strings, dates, and location fields are
   replaced with redacted placeholders (`[REDACTED]`).
3. **No data leakage** — the IR is sanitized at ingestion; the WASM engine
   never receives raw living-person data.

This ensures that living individuals are visible as structural placeholders
within the lineage graph without exposing any identifying information.

---

## 3. Printable Document Matrix

`namecharts.org` provides downloadable, pen-and-ink-optimized blank fillable
vector chart sheets. These are designed for manual handwriting research
sessions before digital ledger entry.

### 3.1 Generation Depth Matrix

| Depth | Cells (ancestors) | Primary Use |
| --- | --- | --- |
| 4-gen | 15 | Pedigree chart — parents, grandparents, great-grandparents |
| 5-gen | 31 | Extended pedigree — great-great-grandparents |
| 6-gen | 63 | Deep lineage — 5th-great-grandparents |
| 7-gen | 127 | Maximum density — pen-and-ink research grids |

### 3.2 Media Size Standards

| Format | Dimensions | DPI | Pixels |
| --- | --- | --- | --- |
| US Letter | 8.5 × 11 in | 300 | 2550 × 3300 |
| Tabloid | 11 × 17 in | 300 | 3300 × 5100 |
| Poster | 24 × 36 in | 300 | 7200 × 10800 |

### 3.3 Vector Format Properties

- **PDF output** — embedded vector paths only; no embedded raster images or
  fonts (system fonts referenced).
- **SVG output** — self-contained SVG with inline styles; accessible text
  elements; WCAG AA color contrast in default theme.
- **Print bleed** — 0.125 in bleed on Poster format; none on Letter/Tabloid.
- **Margin annotation lines** — ruled lines for pen-and-ink research notes in
  the outer margin area of each sheet.

---

## 4. Embeddable Web Component Contract

### 4.1 Custom Element Declaration

```html
<namecharts-embed
  src="https://namecharts.org/render/<share_token>"
  motif="circular|square"
  depth="4|5|6|7"
></namecharts-embed>
```

| Attribute | Required | Default | Description |
| --- | --- | --- | --- |
| `src` | Yes | — | Full URL to the JSON IR endpoint, keyed by `share_token`. |
| `motif` | No | `square` | Layout motif: `circular` or `square`. |
| `depth` | No | `4` | Generation depth to render. |

### 4.2 Behavior

- **Shadow DOM encapsulation** — all styling and layout are scoped; no
  CSS bleed with the host page.
- **Responsive auto-fit** — the widget fills its CSS-defined container width
  and maintains aspect ratio.
- **Self-loading** — on first element creation, the WASM binary and IR are
  fetched and cached in the browser session.

### 4.3 PostMessage Clickmap Traversal

When a user interacts (click/tap) with a cell in the embedded widget, the
component dispatches a structured message to the parent frame:

```json
{
  "type": "namecharts:cell:select",
  "share_token": "<token>",
  "node_id": "uuid-of-lineage-node",
  "depth": 5,
  "motif": "circular"
}
```

The parent frame may use this message to trigger navigation, open a detail
panel, or pass the selection to the upstream `iyou_name` editor. The embed
component does **not** navigate the parent frame autonomously.

### 4.4 Security Boundaries

- The embed component fetches only from `namecharts.org` origins (enforced by
  CSP `frame-src` and `connect-src` directives).
- No `document.cookie` or storage access is available inside the Shadow DOM
  encapsulation boundary.
- The WASM binary executes in a sandboxed memory space; no shared-memory
  communication with the host page is established.

---

## 5. Public Share Route — `/view/<share_token>`

### 5.1 Route Resolution

```
GET /view/<share_token>
```

1. Extract `share_token` from the URL path.
2. Fetch the corresponding `namecharts.federated_lineage.v1` JSON IR from the
   storage backend (opaque to the client; may be object storage, CDN, or
   static file).
3. Validate IR schema version and signature.
4. Sanitize living-person redactions.
5. Pass sanitized IR to the WASM layout engine; render to the browser viewport.

### 5.2 Route Behavior

- **Read-only** — no mutation, editing, or annotation endpoints are exposed.
- **No authentication required** — the `share_token` is the sole access
  control; tokens are high-entropy and unguessable.
- **OG/Meta tags** — the `<head>` of the viewer page includes Open Graph
  metadata derived from the chart's title and generation depth, enabling
  link previews on social platforms.
- **Error states** — a missing or invalid `share_token` returns a `404` with
  a generic "Chart not found" page; no information about the token registry
  is leaked.

---

## 6. Namesake Commons Ingress — Custom Domain / CNAME Routing

### 6.1 Purpose

Diaspora research projects (e.g. **AmericanCallaghans.org**) publish their
lineage data via `iyou_name` and want a branded entry point for their community
that renders charts under their own domain.

### 6.2 CNAME Mapping

| Domain | Routes To | IR Source |
| --- | --- | --- |
| `AmericanCallaghans.org` | `namecharts.org/render/<share_token>` | The public ledger IR for the Callaghan family tree |

The mapping is configured at the DNS and CDN/load-balancer level:

```
AmericanCallaghans.org  CNAME  namecharts.org.
```

At the application layer, a custom-domain routing table resolves incoming
requests on the diaspora domain to the correct `share_token` IR payload.

### 6.3 Branded Rendering

When a request arrives via a mapped custom domain:

1. The routing layer resolves the domain → `share_token`.
2. The IR is loaded and rendered as normal (via the standard `/view/` pipeline).
3. The rendered page includes a **subtle footer attribution**:
   ```
   Presented by AmericanCallaghans.org · Powered by namecharts.org
   ```
4. No `namecharts.org` branding replaces the diaspora domain; the custom
   domain remains in the browser's address bar throughout.

---

## Appendix: Invariants Summary

| Invariant | Enforcement |
| --- | --- |
| Stateless operation | No database, no session store, no user accounts |
| Living-person zero-knowledge | IR sanitization at ingestion; WASM never receives raw vitals |
| Rendering determinism | `render(ir, motif, depth)` is a pure function with no side effects |
| Editorial neutrality | No catalog, no gallery, no editorial curation; `share_token`-only access |
| Geometry parity | `SquareCanonical` and `CircularSunbeam` encode identical data at equal depth |
| Token-gated access | `share_token` is the sole access control; no authentication layer |