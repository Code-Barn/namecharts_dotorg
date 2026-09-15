"""Namesake Commons ingress: host-header inspection and custom-domain routing.

Diaspora project operators point a CNAME at namecharts.org; the request's
``Host`` header is mapped back to a curated ``namecharts.federated_lineage.v1``
share token so the branded viewer renders on the custom domain root.
"""

from __future__ import annotations

# Custom domain -> share_token routing table (Namesake Commons ingress).
CUSTOM_DOMAIN_MAP: dict[str, str] = {
    "americancallaghans.org": "callaghan_american_diaspora",
    "callaghan.namecharts.org": "callaghan_american_diaspora",
}

# Display names (brand casing) for known mapped domains.
DOMAIN_DISPLAY_NAMES: dict[str, str] = {
    "americancallaghans.org": "AmericanCallaghans.org",
    "callaghan.namecharts.org": "Callaghan.namecharts.org",
}

# Hosts treated as first-party/loopback and never routed to a custom chart.
NON_CUSTOM_HOSTS = {"namecharts.org", "127.0.0.1", "localhost"}


def normalize_host(host: str) -> str:
    """Lowercase, strip whitespace, a trailing port, and a trailing dot."""
    host = (host or "").strip().lower()
    # Strip a trailing port (supports "americancallaghans.org:8080").
    if host and host[-1].isdigit() and ":" in host:
        host = host.rsplit(":", 1)[0]
    return host.rstrip(".")


def resolve_custom_domain(host: str) -> dict | None:
    """Resolve an incoming Host to custom-domain metadata, or ``None``.

    Returns ``{"domain": ..., "display_domain": ..., "share_token": ...}`` for a
    mapped diaspora domain. Returns ``None`` for first-party hosts (namecharts.org,
    loopback addresses) and for any unmapped host.
    """
    host = normalize_host(host)
    if not host or host in NON_CUSTOM_HOSTS:
        return None
    share_token = CUSTOM_DOMAIN_MAP.get(host)
    if share_token is None:
        return None
    display_domain = DOMAIN_DISPLAY_NAMES.get(host, host)
    return {
        "domain": host,
        "display_domain": display_domain,
        "share_token": share_token,
    }
