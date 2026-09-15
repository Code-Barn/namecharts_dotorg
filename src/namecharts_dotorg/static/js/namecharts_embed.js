/**
 * <namecharts-embed> — Zero-config, Shadow-DOM web component for embedding
 * privacy-guarded lineage charts powered by the namecharts WASM layout engine.
 *
 * Attributes:
 *   src    – Absolute or relative URL to a namecharts.federated_lineage.v1 JSON payload.
 *   motif  – "square" (default) | "circle" | "CircularSunbeam" | "SquareCanonical"
 *   depth  – 4–7, clamped and coerced to integer.
 *
 * Events emitted (window.postMessage):
 *   { type: 'namecharts:cell:select', share_token, node_id, slot, depth, motif }
 */

class NamechartsEmbed extends HTMLElement {
  static get observedAttributes() {
    return ['src', 'motif', 'depth'];
  }

  constructor() {
    super();
    this._loading = false;
    this._root = this.attachShadow({ mode: 'open' });
    this._root.innerHTML = `
      <style>
        :host {
          display: block;
          width: 100%;
          aspect-ratio: 1 / 1;
          min-height: 300px;
          overflow: hidden;
          border-radius: 12px;
          background: #f8fafc;
        }
        :host([data-motif="circular"]) {
          border-radius: 50%;
        }
        .viewport {
          width: 100%;
          height: 100%;
          position: relative;
          cursor: grab;
        }
        .viewport:active { cursor: grabbing; }
        .status {
          position: absolute;
          inset: 0;
          display: flex;
          align-items: center;
          justify-content: center;
          font-family: system-ui, sans-serif;
          font-size: 0.875rem;
          color: #64748b;
          pointer-events: none;
        }
      </style>
      <div class="viewport" role="img" aria-label="Embedded lineage chart">
        <span class="status">Loading WASM…</span>
      </div>
    `;
    this._viewport = this._root.querySelector('.viewport');
    this._status = this._root.querySelector('.status');
  }

  connectedCallback() {
    this._render();
  }

  attributeChangedCallback(name, old, value) {
    if (old !== value) this._render();
  }

  async _render() {
    if (this._loading) return;
    const src = this.getAttribute('src');
    if (!src) return;

    this._loading = true;
    this._setStatus('Loading chart…');

    try {
      const mod = await import('/static/wasm/namecharts_core.js');
      const { render_chart_wasm } = mod;
      await mod.default({ module_or_path: '/static/wasm/namecharts_core_bg.wasm' });

      const res = await fetch(new URL(src, location.href));
      if (!res.ok) throw new Error(`Fetch failed: ${res.status}`);
      const ir = await res.json();

      const motifAttr = (this.getAttribute('motif') || 'square').toLowerCase();
      const motif = motifAttr === 'circle' || motifAttr === 'circularsunbeam'
        ? 'CircularSunbeam'
        : 'SquareCanonical';
      const depth = Math.min(Math.max(parseInt(this.getAttribute('depth') || '5', 10) || 5, 4), 7);

      const { root: irRoot, ancestors: irAncestors, livingSlots } = this._sanitizeIR(ir);

      const wrap = (node) => ({
        id: node.node_id || node.id || '',
        name: node.name || '',
        generation: node.generation || 1,
        slot: node.slot || '',
        sex: node.sex || 'U',
        birth_date: node.birth_date || '',
        birth_place: node.birth_place || '',
        death_date: node.death_date || '',
        death_place: node.death_place || '',
        is_collapsed: false,
        collapsed_count: null,
        has_children: false,
      });

      const config = {
        palette: 'default_teal',
        center_diamond_color: '#FFFFFF',
        font_family: 'sans-serif',
        motif,
        render_mode: 'Interactive',
        focal_weight: 1.25,
      };

      const svg = render_chart_wasm(
        depth,
        JSON.stringify(wrap(irRoot)),
        JSON.stringify(irAncestors.filter((n) => Number(n.generation) > 1).map(wrap)),
        JSON.stringify(config),
      );

      this._viewport.innerHTML = svg;
      const svgEl = this._viewport.querySelector('svg');
      if (svgEl) {
        svgEl.setAttribute('width', '100%');
        svgEl.setAttribute('height', '100%');
        svgEl.setAttribute('preserveAspectRatio', 'xMidYMid meet');
        svgEl.dataset.motif = motif;
        livingSlots.forEach((slot) => {
          this._viewport.querySelectorAll(`[data-slot="${CSS.escape(slot)}"]`).forEach((cell) => {
            cell.classList.add('living-wireframe');
            cell.setAttribute('data-living-project', 'true');
          });
        });
        svgEl.addEventListener('click', (e) => this._onCellClick(e, ir));
      }

      this._viewport.querySelector('.status')?.remove();
      this.setAttribute('data-loaded', 'true');
    } catch (err) {
      this._setStatus('Failed to load chart');
      console.error('[namecharts-embed] render error:', err);
    } finally {
      this._loading = false;
    }
  }

  _sanitizeIR(ir) {
    const livingSlots = [];
    const wipe = (node) => {
      if (!node) return node;
      const copy = { ...node };
      if (copy.living_projection) {
        copy.name = '';
        copy.birth_date = '';
        copy.birth_place = '';
        copy.death_date = '';
        copy.death_place = '';
        livingSlots.push(copy.slot);
      }
      return copy;
    };
    return {
      root: wipe(ir.root),
      ancestors: (ir.nodes || []).map(wipe),
      livingSlots,
    };
  }

  _onCellClick(e, ir) {
    const cell = e.target.closest('[data-slot]');
    if (!cell) return;
    const payload = {
      type: 'namecharts:cell:select',
      share_token: ir.share_token || '',
      node_id: cell.dataset.personId || '',
      slot: cell.dataset.slot || '',
      depth: this.getAttribute('depth') || '5',
      motif: cell.dataset.motif || 'SquareCanonical',
    };
    window.postMessage(payload, '*');
    this.dispatchEvent(new CustomEvent('namecharts:cell:select', { detail: payload }));
  }

  _setStatus(text) {
    if (!this._status) return;
    this._status.textContent = text;
  }
}

if (!customElements.get('namecharts-embed')) {
  customElements.define('namecharts-embed', NamechartsEmbed);
}
