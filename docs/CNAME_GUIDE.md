# Namesake Commons CNAME Ingress

Diaspora research projects (family-name heritage societies) serve **branded,
domain-anchored lineage viewers** through `namecharts.org` by pointing their
own domain at ours with a single DNS `CNAME` record. The custom domain stays
in the visitor's address bar, and the chart is topped with:

> Presented by `{domain}` · Powered by namecharts.org

This is the "Namesake Commons" model: the chart is a public, read-only
publication curated in the companion client (`iyou_name`) and hosted here
free of charge for qualified operators.

---

## 1. How Ingress Works

1. Operator creates a diaspora tree in `iyou_name` with
   `tree_purpose = "NAMESAKE_COMMONS"`.
2. When the tree is published, it is assigned an immutable `share_token`
   (e.g. `callaghan_american_diaspora`) and exported as a
   `namecharts.federated_lineage.v1` JSON fixture.
3. The operator's domain is registered in the ingress routing table
   (`src/namecharts_dotorg/ingress.py` → `CUSTOM_DOMAIN_MAP`).
4. Visitor hits `https://americancallaghans.org/` → the request's `Host`
   header is resolved to the `share_token` → the branded viewer renders the
   diaspora chart on the root path.

The routing table currently maps:

| Host header                          | share_token                    | Fixture                          |
| ---                                 | ---                            | ---                              |
| `americancallaghans.org`              | `callaghan_american_diaspora`  | `callaghan_diaspora.json`        |
| `callaghan.namecharts.org`            | `callaghan_american_diaspora`  | `callaghan_diaspora.json`        |

All other hosts (including `namecharts.org`, `127.0.0.1`, `localhost`) serve
the ordinary homepage and are never routed to a custom chart.

---

## 2. DNS Configuration

Point your apex domain (or a subdomain) at `namecharts.org` with a CNAME
record. For **american** operators on Cloudflare:

```text
Name            Type    Target           Proxy status
americancallaghans.org   CNAME   namecharts.org    Proxied (orange cloud)
```

Equivalent record for an AWS Route 53 / registrar-hosted zone:

```text
americancallaghans.org.  CNAME   namecharts.org.
```

Notes:

- CNAME records may not coexist with other records (MX, TXT, A) at the apex
  on some providers. If your registrar forbids apex CNAMEs, either use
  Cloudflare's **CNAME Flattening** (enabled by default when the record is
  proxied) or map a subdomain such as `tree.americancallaghans.org`.
- DNS propagation is typically minutes with proxied (orange-cloud) records.

---

## 3. HTTPS & TLS Termination

`namecharts.org` terminates TLS on our edge (hosted behind a TLS-terminating
reverse proxy / Fly.io). The CNAME target resolves to the same origin, so
requests to the custom domain arrive with `TLS_SNI = <custom-domain>` and the
`Host` header intact.

Recommended edge configurations:

- **Cloudflare:** set **Proxy status = Proxied** so Cloudflare issues an edge
  certificate for `americancallaghans.org` and forwards the request to
  `namecharts.org`. TLS mode **Full (strict)**.
- **Reverse proxy (nginx / Caddy):** terminate your own certificate and
  proxy_pass to `namecharts.org`, preserving the original `Host` header
  (`proxy_set_header Host $host;`).
- **Fly.io:** add the domain under **Certificates**, configure a required App
  CNAME/ALIAS old record to `{app}.fly.dev`, and set per-app
  `force_https = true`.

Regardless of edge, the `Host` header seen by the app should be the custom
domain (not `namecharts.org`) so ingress routing matches.

---

## 4. Data Contract

Diaspora trees are curated outside `namecharts.org` and imported read-only:

- **Authoring:** `iyou_name` (the companion desktop client) — the only
  writing surface for lineage data.
- **Schema:** `namecharts.federated_lineage.v1`
  (`schema`, `share_token`, `tree_purpose`, `root`, `nodes`, `depth`, …).
- **Purpose:** exported with `tree_purpose = "NAMESAKE_COMMONS"`.
- **Facts:** each `node` carries `name`, `generation`, `slot`,
  `birth_date`/`birth_place`, `death_date`/`death_place`, and
  `living_projection`.
- **Storage:** published fixtures are static, immutable JSON served from
  `static/fixtures/`; there are no mutation endpoints on `namecharts.org`.

Operators own their data; `namecharts.org` only mirrors the exported fixture
used for rendering.

---

## 5. Living Person Privacy Guarantee

`namecharts.org` enforces a **100-year-per-default privacy rule** tuned to the
project (death-based): a person's full vitals are published only once they are
verifiably 100 years deceased, or 100+ years since birth for unlocated
historically unknown individuals — whichever is later.

- Nodes that cannot yet be published are exported with
  `living_projection: true` and a placeholder redaction label.
- On render, the client **wipes the name and every vital field before the
  WASM layout engine touches the data** (`sanitizeIR` in
  `static/js/wasm_viewport.js`).
- Redacted cells render as hollow, dashed gold wireframes ("ancestry
  frontier") — no name, dates, or places are ever present in the DOM.
- The `namecharts:cell:select` traversal protocol never includes redacted
  vital fields.

Because redaction happens before any rendering code sees the payload, the
100-year rule holds even if a fixture were ever served in a plain viewer.