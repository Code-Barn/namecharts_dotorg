#!/usr/bin/env python3
"""Generate blank fillable pedigree chart SVGs and placeholder PDFs."""

from pathlib import Path

OUT = Path("src/namecharts_dotorg/static/downloads")
VB = 1950
BRAND = "#0D9488"
FILL = "#FFFFFF"
BORDER = "#E2E8F0"
LABEL = "#334155"
MUTED = "#94A3B8"
FONT = "Inter, -apple-system, BlinkMacSystemFont, sans-serif"

CHARTS = [
    (4, "4-Generation", 15, "Great-Grandparents"),
    (5, "5-Generation", 31, "2nd Great-Grandparents"),
    (6, "6-Generation", 63, "3rd Great-Grandparents"),
    (7, "7-Generation", 127, "4th Great-Grandparents"),
]


def build_svg(gen: int, label: str, ancestors: int, subject_note: str) -> str:
    top_m, bot_m, side_m, gap = 100, 65, 40, 12
    chart_top = top_m
    chart_bot = VB - bot_m
    chart_h = chart_bot - chart_top
    chart_l, chart_r = side_m, VB - side_m
    chart_w = chart_r - chart_l
    col_w = chart_w / gen
    cell_w = col_w - gap
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VB} {VB}" '
        f'width="{VB}" height="{VB}">',
        f'<rect width="{VB}" height="{VB}" fill="{FILL}"/>',
        f'<text x="{VB / 2}" y="54" text-anchor="middle" font-family="{FONT}" '
        f'font-size="38" font-weight="700" fill="{LABEL}">{label} Blank Research Chart</text>',
        f'<text x="{VB / 2}" y="82" text-anchor="middle" font-family="{FONT}" '
        f'font-size="19" fill="{MUTED}">{ancestors} ancestors \u00b7 {subject_note}</text>',
    ]

    for col in range(gen):
        n = 2 ** (gen - 1 - col)
        cx = chart_l + col * col_w + gap / 2
        cell_h = (chart_h - (n - 1) * gap) / n

        gen_label = f"Gen {col + 1}"
        lines.append(
            f'<text x="{cx + cell_w / 2:.1f}" y="{chart_top - 10}" '
            f'text-anchor="middle" font-family="{FONT}" font-size="14" '
            f'font-weight="600" fill="{MUTED}">{gen_label}</text>'
        )

        for row in range(n):
            cy = chart_top + row * (cell_h + gap)
            # cell bg + brand top accent
            lines.append(
                f'<rect x="{cx}" y="{cy}" width="{cell_w}" height="{cell_h}" '
                f'rx="6" fill="{FILL}" stroke="{BORDER}" stroke-width="1.5"/>'
            )
            lines.append(
                f'<line x1="{cx}" y1="{cy}" x2="{cx + cell_w}" y2="{cy}" '
                f'stroke="{BRAND}" stroke-width="2.5" stroke-linecap="round"/>'
            )
            tx = cx + 10
            ly = cy + 26
            ls = 21
            # name
            lines.append(
                f'<text x="{tx}" y="{ly}" font-family="{FONT}" font-size="13" '
                f'fill="{LABEL}" font-weight="500">Name</text>'
            )
            lines.append(
                f'<line x1="{tx}" y1="{ly + 6}" x2="{cx + cell_w - 10}" y2="{ly + 6}" '
                f'stroke="{BORDER}" stroke-width="1"/>'
            )
            # birth
            ly += ls + 4
            lines.append(
                f'<text x="{tx}" y="{ly}" font-family="{FONT}" font-size="12" '
                f'fill="{MUTED}">b. __ / __ / ____</text>'
            )
            lines.append(
                f'<line x1="{tx}" y1="{ly + 5}" x2="{cx + cell_w - 10}" y2="{ly + 5}" '
                f'stroke="{BORDER}" stroke-width="1"/>'
            )
            # death (only if enough room)
            if cell_h > 90:
                ly += ls
                lines.append(
                    f'<text x="{tx}" y="{ly}" font-family="{FONT}" font-size="12" '
                    f'fill="{MUTED}">d. __ / __ / ____</text>'
                )
                lines.append(
                    f'<line x1="{tx}" y1="{ly + 5}" x2="{cx + cell_w - 10}" y2="{ly + 5}" '
                    f'stroke="{BORDER}" stroke-width="1"/>'
                )

    lines.append(
        f'<text x="{VB / 2}" y="{VB - 26}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="13" fill="{MUTED}">'
        f"namecharts.org \u00b7 Printable Blank Research Chart \u00b7 "
        f"For personal genealogical research</text>"
    )
    lines.append("</svg>")
    return "\n".join(lines)


def _build_placeholder_pdf() -> bytes:
    """Minimal valid PDF: single blank US Letter page."""
    body = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>\nendobj\n"
    )
    xref_offset = len(body)
    xref = (
        b"xref\n0 4\n"
        b"0000000000 65535 f \r\n"
        b"0000000009 00000 n \r\n"
        b"0000000058 00000 n \r\n"
        b"0000000115 00000 n \r\n"
    )
    trailer = (
        b"trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n"
        + str(xref_offset).encode()
        + b"\n%%EOF\n"
    )
    return body + xref + trailer


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pdf_bytes = _build_placeholder_pdf()
    for gen, label, ancestors, note in CHARTS:
        svg = build_svg(gen, label, ancestors, note)
        svg_name = f"namechart_{gen}gen_blank.svg"
        (OUT / svg_name).write_text(svg)
        print(f"  {svg_name:32s} {len(svg):>6d} bytes")
        pdf_name = f"namechart_{gen}gen_blank.pdf"
        (OUT / pdf_name).write_bytes(pdf_bytes)
        print(f"  {pdf_name:32s} {len(pdf_bytes):>6d} bytes (placeholder)")
    print(f"\n  wrote {len(CHARTS) * 2} files to {OUT}/")


if __name__ == "__main__":
    main()
