import init, { render_chart_wasm } from '/static/wasm/namecharts_core.js';

const VIEW_SIZE = 1950;
const PANE_PAD = 0.05; // 5% margin around the canvas when centered
const MIN_ZOOM = 120;
const MAX_ZOOM = 8000;
const ZOOM_STEP = 1.25;

let wasmReady = false;

const state = {
  depth: 5,
  motif: 'SquareCanonical',
  minX: 0,
  minY: 0,
  size: VIEW_SIZE,
  dragging: false,
};

const viewport = document.getElementById('chart-viewport');
const statusEl = document.getElementById('wasm-status');
let svgEl = null;

export async function setupWasm() {
  if (!wasmReady) {
    setStatus('WASM: Loading…', 'amber');
    await init({ module_or_path: '/static/wasm/namecharts_core_bg.wasm' });
    wasmReady = true;
    setStatus('WASM: Loaded', 'teal');
  }
  return wasmReady;
}

function setStatus(text, tone) {
  if (!statusEl) return;
  statusEl.textContent = text;
  statusEl.dataset.tone = tone;
}

/**
 * Sanitize a `namecharts.federated_lineage.v1` IR payload: wipe names and
 * vitals on living-projection nodes while preserving their slot structure so
 * hollow "ancestry frontier" wireframe cells render in place.
 */
function sanitizeIR(ir) {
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

function wrapPerson(node) {
  return {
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
  };
}

function applyLivingWireframe(livingSlots) {
  if (!livingSlots || livingSlots.length === 0) return;
  livingSlots.forEach((slot) => {
    svgEl.querySelectorAll(`[data-slot="${CSS.escape(slot)}"]`).forEach((cell) => {
      cell.classList.add('living-wireframe');
      cell.setAttribute('data-living-project', 'true');
    });
  });
}

function injectSvg(svg, motif) {
  viewport.innerHTML = svg;
  svgEl = viewport.querySelector('svg');
  svgEl.setAttribute('width', '100%');
  svgEl.setAttribute('height', '100%');
  svgEl.setAttribute('preserveAspectRatio', 'xMidYMid meet');
  svgEl.dataset.motif = motif;
  svgEl.addEventListener('pointerdown', onPanStart);
  viewport.style.cursor = 'grab';
  fitToViewport();
}

/**
 * Render a federated lineage IR payload. Living-projection nodes are wiped
 * (client-side redaction) then re-styled as dashed ancestry-frontier cells.
 */
export async function renderFromIR(ir, motif = 'SquareCanonical') {
  if (!wasmReady) {
    await setupWasm();
  }
  const { root, ancestors, livingSlots } = sanitizeIR(ir);
  const depth = Math.min(Math.max(Number(ir.depth) || 5, 4), 7);
  const config = {
    palette: 'default_teal',
    center_diamond_color: '#FFFFFF',
    font_family: 'sans-serif',
    motif: motif === 'circular' ? 'CircularSunbeam' : motif,
    render_mode: 'Interactive',
    focal_weight: 1.25,
  };

  let svg = '';
  try {
    svg = render_chart_wasm(
      depth,
      JSON.stringify(wrapPerson(root)),
      JSON.stringify(ancestors.filter((n) => Number(n.generation) > 1).map(wrapPerson)),
      JSON.stringify(config)
    );
  } catch (err) {
    setStatus('WASM: Render Error', 'red');
    throw err;
  }

  state.motif = config.motif;
  state.depth = depth;
  injectSvg(svg, config.motif);
  applyLivingWireframe(livingSlots);
  setStatus('WASM: Loaded', 'teal');
}

function buildBlankIR(depth) {
  const blank = (id, generation, slot) => ({
    id,
    name: '',
    generation,
    slot: String(slot),
    sex: 'U',
    birth_date: '',
    birth_place: '',
    death_date: '',
    death_place: '',
    is_collapsed: false,
    collapsed_count: null,
    has_children: generation === 1,
  });

  const root = blank('blank-root', 1, 0);
  const ancestors = [];
  let slot = 1;
  for (let gen = 2; gen <= depth; gen++) {
    const count = 1 << (gen - 1);
    for (let i = 0; i < count; i++) {
      ancestors.push(blank(`blank-${gen}-${i}`, gen, slot++));
    }
  }
  return { root, ancestors };
}

export async function renderChart() {
  if (!wasmReady) {
    await setupWasm();
  }
  const { root, ancestors } = buildBlankIR(state.depth);
  const config = {
    palette: 'default_teal',
    center_diamond_color: '#FFFFFF',
    font_family: 'sans-serif',
    motif: state.motif,
    render_mode: 'Interactive',
    focal_weight: 1.25,
  };

  let svg = '';
  try {
    svg = render_chart_wasm(
      state.depth,
      JSON.stringify(root),
      JSON.stringify(ancestors),
      JSON.stringify(config)
    );
  } catch (err) {
    setStatus('WASM: Render Error', 'red');
    throw err;
  }

  viewport.innerHTML = svg;
  svgEl = viewport.querySelector('svg');
  svgEl.setAttribute('width', '100%');
  svgEl.setAttribute('height', '100%');
  svgEl.setAttribute('preserveAspectRatio', 'xMidYMid meet');
  svgEl.addEventListener('pointerdown', onPanStart);
  viewport.style.cursor = 'grab';
  fitToViewport();
  setStatus('WASM: Loaded', 'teal');
}

function applyViewport() {
  if (!svgEl) return;
  svgEl.setAttribute('viewBox', `${state.minX} ${state.minY} ${state.size} ${state.size}`);
}

function clampViewport() {
  const slack = state.size * PANE_PAD;
  const maxX = VIEW_SIZE - state.size + slack;
  const maxY = VIEW_SIZE - state.size + slack;
  state.minX = Math.min(Math.max(state.minX, -slack), maxX);
  state.minY = Math.min(Math.max(state.minY, -slack), maxY);
  applyViewport();
}

export function fitToViewport() {
  const pad = VIEW_SIZE * PANE_PAD;
  state.size = Math.min(VIEW_SIZE + 2 * pad, MAX_ZOOM);
  state.minX = -pad;
  state.minY = -pad;
  applyViewport();
}

function zoomAt(cursorX, cursorY, factor) {
  const rect = viewport.getBoundingClientRect();
  const px = (cursorX - rect.left) / rect.width;
  const py = (cursorY - rect.top) / rect.height;
  const vx = state.minX + px * state.size;
  const vy = state.minY + py * state.size;
  const next = Math.min(Math.max(state.size * factor, MIN_ZOOM), MAX_ZOOM);
  state.minX = vx - px * next;
  state.minY = vy - py * next;
  state.size = next;
  clampViewport();
}

function zoomCenter(factor) {
  const rect = viewport.getBoundingClientRect();
  zoomAt(rect.left + rect.width / 2, rect.top + rect.height / 2, factor);
}

function onPanStart(event) {
  if (event.button !== 0) return;
  state.dragging = {
    sx: event.clientX,
    sy: event.clientY,
    startMinX: state.minX,
    startMinY: state.minY,
  };
  viewport.style.cursor = 'grabbing';
  window.addEventListener('pointermove', onPanMove);
  window.addEventListener('pointerup', onPanEnd);
}

function onPanMove(event) {
  if (!state.dragging) return;
  const rect = viewport.getBoundingClientRect();
  const dxPct = (event.clientX - state.dragging.sx) / rect.width;
  const dyPct = (event.clientY - state.dragging.sy) / rect.height;
  state.minX = state.dragging.startMinX - dxPct * state.size;
  state.minY = state.dragging.startMinY - dyPct * state.size;
  clampViewport();
}

function onPanEnd() {
  state.dragging = null;
  viewport.style.cursor = 'grab';
  window.removeEventListener('pointermove', onPanMove);
  window.removeEventListener('pointerup', onPanEnd);
}

function wireControls() {
  document.querySelectorAll('[data-depth]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const depth = Number(btn.dataset.depth);
      if (depth !== state.depth) {
        state.depth = depth;
        document.querySelectorAll('[data-depth]').forEach((b) => b.classList.toggle('is-active', b === btn));
        renderChart();
      }
    });
  });

  document.querySelectorAll('[data-motif]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const motif = btn.dataset.motif;
      if (motif !== state.motif) {
        state.motif = motif;
        document.querySelectorAll('[data-motif]').forEach((b) => b.classList.toggle('is-active', b === btn));
        renderChart();
      }
    });
  });

  document.getElementById('zoom-in')?.addEventListener('click', () => zoomCenter(ZOOM_STEP));
  document.getElementById('zoom-out')?.addEventListener('click', () => zoomCenter(1 / ZOOM_STEP));
  document.getElementById('zoom-center')?.addEventListener('click', fitToViewport);
  document.getElementById('zoom-reset')?.addEventListener('click', () => {
    fitToViewport();
    state.minX = 0;
    state.minY = 0;
    state.size = VIEW_SIZE;
    applyViewport();
  });

  viewport.addEventListener(
    'wheel',
    (event) => {
      event.preventDefault();
      const factor = Math.pow(1.0015, -event.deltaY);
      zoomAt(event.clientX, event.clientY, factor);
    },
    { passive: false }
  );

  document.addEventListener('keydown', (event) => {
    if (event.key === '=' || event.key === '+') zoomCenter(ZOOM_STEP);
    else if (event.key === '-') zoomCenter(1 / ZOOM_STEP);
  });
}

async function boot() {
  try {
    wireControls();
    await setupWasm();
    if (window.__NAMECHARTS_IR__) {
      await renderFromIR(
        window.__NAMECHARTS_IR__,
        window.__NAMECHARTS_MOTIF__ || 'SquareCanonical'
      );
    } else {
      await renderChart();
    }
  } catch (err) {
    console.error('WASM boot failed:', err);
    setStatus('WASM: Unavailable', 'red');
  }
}

boot();