# namecharts.org

The open public document studio, printable chart repository, and embeddable
visualization client for the Namecharts ecosystem.

## Conjoined Twin Boundary Invariant

`namecharts.org` is the companion rendering client to `iyou_name`. It operates
**statelessly**:

- **Zero local SQL database persistence** — no server-side durable store; request
  lifecycles are self-contained.
- **No private user accounts** — no authentication, sessions, or personal identity
  layer.
- **Zero cleartext living-person records** — living individuals are never stored,
  transmitted, or rendered with identifying vitals.

## Data Contract

`namecharts.org` is a **pure rendering function** of sanitized,
living-masked JSON Intermediate Representation (IR) payloads.

- Every chart is derived exclusively from a
  `namecharts.federated_lineage.v1` JSON IR payload.
- Payloads are keyed by high-entropy `share_token`s (see
  [Public Share Route](docs/ARCHITECTURE.md#5-public-share-route--view-token)).
- No chart content is invented server-side; rendering is deterministic over the
  supplied IR.

## Core Functional Surface

| Surface | Description | Route / Entrypoint |
| --- | --- | --- |
| **Printable blank fillable vector charts** | 4-gen through 7-gen chart sheets as pure-vector PDF/SVG downloads, ready for pen-and-ink research annotation. | `/studio` |
| **Standalone public chart viewer** | Token-addressable read-only viewer for a shared lineage IR payload. | `/view/<share_token>` |
| **WebAssembly embeddable widget** | Opaque embed for third-party pages and diaspora sites. | `<namecharts-embed src="..." />` |
| **Public historical research viewing** | Read-only publication surface for historical (non-living) lineage research. | `/view/<token>` (historical) |
| **Namesake diaspora commons ingress** | Custom-domain / CNAME ingress routing a diaspora project (e.g. **AmericanCallaghans.org**) to a specific public ledger. | CNAME → `/render/<share_token>` |

## Quickstart (uv)

This repository uses [`uv`](https://docs.astral.sh/uv/) for environment and
dependency management. Python `3.12` is pinned via `.python-version`.

```bash
# Install uv (once): curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync the project environment
uv sync

# Run the CLI entrypoint
uv run namecharts-dotorg
```

## Repository Layout

```
.
├── pyproject.toml              # uv build configuration (uv_build backend)
├── README.md                   # This document
├── docs/
│   ├── ARCHITECTURE.md         # Stateless vector & rendering architecture
│   ├── ROADMAP.md              # Phased technical rollout (Phases 1–5)
│   └── TODO.md                 # Synchronized task checklist, Phase 1 active
└── src/namecharts_dotorg/     # Python package (studio/static pipeline)
```

## Documentation Index

- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Task Checklist](docs/TODO.md)