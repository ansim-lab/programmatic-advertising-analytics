
'use strict';
let C, page = 0, applied = {}, account = 'All', pendingAccount = 'All', serial = 0;
const cache = new Map();
const $ = id => document.getElementById(id), el = (tag, parent, text) => {
    let e = document.createElement(tag);
    if (text !== undefined)
        e.textContent = text;
    parent.append(e);
    return e;
};
const palette = ['#818CF8', '#2CB5A5', '#A78BFA', '#629BF8', '#F7B13C'];
const ratio = (a, b) => a != null && b > 0 ? a / b : null;
const fmt = (v, k) => v == null || !Number.isFinite(v) ? (['costUSD', 'cpm', 'cpc', 'cpa', 'bidCPM',
    'winCPM', 'gap'].includes(k) ? 'N/A' : '—') : ['ctr', 'cvr', 'rate', 'coverage',
    'savings', 'retention'].includes(k) ? (100 * v).toFixed(k === 'ctr' ? 4 : 2) + '%' : ['costUSD',
    'cpm', 'cpc', 'cpa', 'bidCPM', 'winCPM', 'gap'].includes(k) ? '$' + v.toLocaleString('en-US', {
    minimumFractionDigits: k === 'costUSD' ? 2 : 4, maximumFractionDigits: k === 'costUSD' ? 2 :
    4 }) : v.toLocaleString('en-US', { maximumFractionDigits: 2 });
const daypart = h => ['Overnight', 'Morning', 'Afternoon', 'Evening'][Math.floor(Number(h) / 6)];

// ------------------------------------------------------------
// Calculate KPIs using eligible populations and denominators
// ------------------------------------------------------------
function metric(r, k) { let cost = r.cost == null ? null : r.cost / C.divisor; return ({
    costUSD:
    cost,
    cpm: ratio(cost, r.eligible_imps) == null ? null : ratio(cost, r.eligible_imps) * C.cpm,
    cpc: ratio(cost, r.eligible_clicks),
    cpa: ratio(cost, r.eligible_conv),
    ctr: ratio(r.clicks,
    r.imps),
    cvr: ratio(r.conv, r.clicked),
    rate: ratio(r.wins, r.bids),
    bidCPM: ratio(r.bid_sum,
    r.bids) == null ? null : ratio(r.bid_sum, r.bids) * C.cpm / C.divisor,
    winCPM: ratio(r.win_sum,
    r.wins) == null ? null : ratio(r.win_sum, r.wins) * C.cpm / C.divisor,
    gap: r.cost == null ?
    null : ratio((r.eligible_bid - r.cost) * C.cpm / C.divisor, r.eligible_imps),
    coverage:
    ratio(r.identified, r.imps)
})[k] ?? (Object.hasOwn(r, k) ? r[k] : null); }

// ------------------------------------------------------------
// Fetch exported data and decompress gzip chunks in the browser
// ------------------------------------------------------------
async function readChunk(f) {
    let res = await fetch('data/' + f);
    if (!res.ok)
        throw Error(f + ' HTTP ' + res.status);
    if (!f.endsWith('.gz'))
        return res.json();
    if (typeof DecompressionStream === 'undefined')
        throw Error('This browser does not support gzip decompression.');
    return new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json();
}

// ------------------------------------------------------------
// Cache table requests to reuse downloaded data across interactions
// ------------------------------------------------------------
async function load(name) {
    if (!cache.has(name)) {
        let p = (async () => {
            let chunks = [];
            for (let f of C.tables[name].files)
                chunks.push(await readChunk(f));
            return chunks;
        })();
        cache.set(name, p);
        p.catch(() => {
            if (cache.get(name) === p)
                cache.delete(name);
        });
    }
    return cache.get(name);
}

// ------------------------------------------------------------
// Decode dictionary-encoded values
// ------------------------------------------------------------
function val(chunk, k, i) { let v = chunk.columns[k]?.[i]; return chunk.dictionaries[k] ?
    chunk.dictionaries[k][v] : v; }

// ------------------------------------------------------------
// Evaluate each record against active dashboard filters
// ------------------------------------------------------------
function match(chunk, i, filters) {
    for (let [k, v] of Object.entries(filters)) {
        if (k === 'start' || k === 'end') {
            let d = val(chunk, 'date', i);
            if (d != null && ((k === 'start' && d < v) || (k === 'end' && d > v)))
                return false;
            continue;
        }
        if (!v.length)
            continue;
        let x = k === 'daypart' && !chunk.columns.daypart ? daypart(val(chunk, 'hour', i)) :
            val(chunk, k, i);
        if (!chunk.columns[k] && !(k === 'daypart' && chunk.columns.hour))
            continue;
        if (!v.includes(String(x)))
            return false;
    }
    return true;
}

// ------------------------------------------------------------
// Aggregate matching records at the requested reporting grain
// ------------------------------------------------------------
async function group(name, keys = [], filters = applied, extra = null) {
    let map = new Map();
    for (let chunk of await load(name)) {
        let dims = C.tables[name].dimensions;
        let measures = Object.keys(chunk.columns).filter(k => !dims.includes(k) &&
            !keys.includes(k));
        for (let i = 0; i < chunk.rows; i++) {
            if (!match(chunk, i, filters))
                continue;
            let get = k => val(chunk, k, i);
            if (extra && !extra(get))
                continue;
            let values = keys.map(get), id = JSON.stringify(values);
            let r = map.get(id);
            if (!r) {
                r = Object.fromEntries(keys.map((k, j) => [k, values[j]]));
                map.set(id, r);
            }
            for (let m of measures) {
                let v = get(m);
                if (typeof v === 'number' && Number.isFinite(v))
                    r[m] = (r[m] ?? 0) + v;
            }
        }
    }
    return [...map.values()];
}

// ------------------------------------------------------------
// Read scenario records for analyses requiring their original grain
// ------------------------------------------------------------
async function raw(name) {
    let rows = [];
    for (let c of await load(name))
        for (let i = 0; i < c.rows; i++)
            rows.push(Object.fromEntries(Object.keys(c.columns).map(k => [k, val(c, k, i)])));
    return rows;
}
const sum = rows => {
    let r = {};
    for (let row of rows)
        for (let [k, v] of Object.entries(row))
            if (typeof v === 'number')
                r[k] = (r[k] ?? 0) + v;
    return r;
};
const sort = (rows, k) => rows.sort((a, b) => String(a[k]).localeCompare(String(b[k]), undefined, {
    numeric: true }));

// ------------------------------------------------------------
// Build reusable KPI panels with consistent styling
// ------------------------------------------------------------
function panel(parent, title, items, color = '#4F46E5', bg = '#F5F5FF') {
    let p = el('section', parent);
    p.className = 'panel';
    p.style.setProperty('--bg', bg);
    p.style.setProperty('--accent', color);
    el('h3', p, title);
    let grid = el('div', p);
    grid.className = 'kpis';
    grid.style.setProperty('--count', items.length);
    for (let [label, value, annotation] of items) {
        let c = el('div', grid);
        c.className = 'card';
        c.style.setProperty('--accent', color);
        c.style.setProperty('--bg', bg);
        el('label', c, label);
        const number = el('div', c, value);
        number.className = 'value';
        const fit = () => {
            number.style.fontSize = '';
            const size = parseFloat(getComputedStyle(number).fontSize);
            if (number.scrollWidth > number.clientWidth && number.clientWidth > 0)
                number.style.fontSize = Math.max(10, size * number.clientWidth /
                    number.scrollWidth * .97) + 'px';
        };
        const observer = new ResizeObserver(() => {
            if (!c.isConnected) observer.disconnect(); else fit();
        });
        observer.observe(c);
        requestAnimationFrame(fit);
        if (annotation) el('small', c, annotation);
    }
    return p;
}

// ------------------------------------------------------------
// Map metrics into KPI cards
// ------------------------------------------------------------
function cardValue(r, k) {
    const v = metric(r, k);
    return v == null || !Number.isFinite(v) ? 'N/A' : fmt(v, k);
}
function cards(parent, title, r, items, color, bg) { return panel(parent, title, items.map(([l,
    k]) => [l, cardValue(r, k)]), color, bg); }

// ------------------------------------------------------------
// Create a chart grid
// ------------------------------------------------------------
function grid(parent) { let g = el('div', parent); g.className = 'charts'; return g; }

// ------------------------------------------------------------
// Apply shared Plotly chart defaults
// ------------------------------------------------------------
// ------------------------------------------------------------
// Shared pre-render layout engine
// ------------------------------------------------------------
const chartSpecs = new WeakMap();
const pendingCharts = new Set();
let layoutFrame = 0;
function registerChart(node, traces, config, wide) {
    chartSpecs.set(node, {node, traces, config, wide, rendered:false});
    pendingCharts.add(node);
    if (!layoutFrame) layoutFrame = requestAnimationFrame(() => {
        layoutFrame = 0;
        constructCharts();
    });
}
function chartRow(spec) {
    const grid = spec.wide ? null : spec.node.closest('.charts');
    if (!grid) return [spec];
    let item = spec.node;
    while (item.parentElement !== grid) item = item.parentElement;
    const top = item.getBoundingClientRect().top;
    return [...grid.children].filter(child =>
        Math.abs(child.getBoundingClientRect().top - top) <= 2
    ).flatMap(child => {
        const nodes = [child, ...child.querySelectorAll('.chart, .chart-plot')];
        return nodes.filter(node => node.closest('.charts') === grid)
            .map(node => chartSpecs.get(node)).filter(Boolean);
    });
}
// Reserve horizontal label space before calculating legend and row geometry.
function reserveHorizontal(spec) {
    const {config:c, traces} = spec;
    const ctx = document.createElement('canvas').getContext('2d');
    const width = (value, font) => {
        ctx.font = `${font?.size || c.font?.size || 13}px ${font?.family ||
            c.font?.family || 'Arial'}`;
        return Math.max(0, ...String(value).split(/<br\s*\/?\s*>/i)
            .map(t => ctx.measureText(t.replace(/<[^>]*>/g, '')).width));
    };
    const m = {...c.margin};
    for (const [key, axis] of Object.entries(c)) {
        if (!/^yaxis\d*$/.test(key) || axis.visible === false) continue;
        const ref = key.replace('axis', '');
        const labels = axis.ticktext || (axis.showticklabels === false ? [] :
            traces.filter(t => (t.yaxis || 'y') === ref)
                .flatMap(t => Array.from(t.y || []).filter(v => typeof v === 'string')));
        const labelWidth = Math.max(0, ...Array.from(labels, v => width(v, axis.tickfont)));
        const title = axis.title?.text || axis.title;
        const titleSpace = title ? (axis.title?.font?.size || 15) +
            (axis.title?.standoff || 12) + 8 : 0;
        const side = axis.side === 'right' ? 'r' : 'l';
        m[side] = Math.max(m[side] || 0, Math.ceil(labelWidth + titleSpace +
            (axis.ticklen || 5) + 12));
    }
    // Color scales occupy horizontal space outside the plotting rectangle.
    if (traces.some(t => t.showscale !== false &&
        (t.type === 'heatmap' || t.colorbar || t.marker?.showscale))) {
        m.r = Math.max(m.r || 0, 62);
    }
    c.margin = m;
}
// Layout profiles are resolved before the initial Plotly render.
function layoutProfile(spec) {
    const {traces, config} = spec;
    if (traces.some(t => t.type === 'heatmap')) return {height:290, kind:'heatmap'};
    if (traces.some(t => t.type === 'treemap')) return {height:290, kind:'treemap'};
    if (traces.some(t => t.type === 'pie')) return {height:280, kind:'pie'};
    if (config.yaxis2) return {height:280, kind:'dual'};
    if (traces.some(t => t.type === 'bar' && t.orientation === 'h'))
        return {height:280, kind:'bar'};
    if (traces.some(t => t.type === 'scatter' && t.mode?.includes('markers') &&
        !t.mode.includes('lines'))) return {height:280, kind:'bubble'};
    return {height:260, kind:'standard'};
}
function legendSpace(spec) {
    const {config, traces, node} = spec;
    if (config.showlegend === false) return 0;
    const entries = traces.filter(t => t.showlegend !== false && t.name);
    if (entries.length < 2 && config.showlegend !== true && config.barmode !== 'stack') return 0;
    if (traces.some(t => t.type === 'treemap')) return 0;
    const pie = traces.find(t => t.type === 'pie');
    if (pie && config.showlegend !== true) return 0;
    const names = pie ? pie.labels : entries.map(t => t.name);
    const available = Math.max(100, node.clientWidth - 16);
    const ctx = document.createElement('canvas').getContext('2d');
    ctx.font = `${config.legend?.font?.size || 11}px Segoe UI, Arial`;
    let rows = 1, used = 0;
    for (const name of names) {
        const w = (pie || spec.traces.some(t => t.type === 'bar') &&
            config.barmode === 'stack' ? 56 : 42) + ctx.measureText(String(name)).width;
        if (used && used + w > available) { rows++; used = 0; }
        used += w;
    }
    return pie || config.barmode === 'stack' ? 18 + 26 * rows : 8 + 23 * rows;
}
function constructCharts() {
    for (const node of [...pendingCharts]) {
        if (!node.isConnected) continue;
        const spec = chartSpecs.get(node);
        if (!spec || spec.rendered) { pendingCharts.delete(node); continue; }
        const row = chartRow(spec);
        const paired = row.length > 1;
        row.forEach(reserveHorizontal);
        const header = s => {
            const grid = s.node.closest('.charts');
            if (!grid || s.wide) return 0;
            let item = s.node;
            while (item.parentElement !== grid) item = item.parentElement;
            return s.node.getBoundingClientRect().top - item.getBoundingClientRect().top;
        };
        const geometry = row.map(s => ({s, header:header(s), legend:legendSpace(s),
            profile:layoutProfile(s)}));
        const start = Math.max(...geometry.map(g => g.header + g.legend + 8));
        const bottom = paired ? Math.max(64, ...row.map(s => s.config.margin?.b || 0)) :
            (spec.config.margin?.b ?? 65);
        const plotHeight = paired ? Math.max(...geometry.map(g => g.profile.height)) :
            Math.max(120, spec.config.height - (spec.config.margin?.t || 0) - bottom);
        for (const g of geometry) {
            const {s, profile} = g;
            if (s.rendered) continue;
            const c = s.config;
            const annotationSpace = c.annotations?.some(a => a.text === 'Original bid' ||
                a.text === 'Original = Reduced bid') ? 28 : 8;
            const top = profile.kind === 'treemap' ? 8 :
                Math.max(annotationSpace, start - g.header);
            const extra = profile.kind === 'treemap' ? Math.max(0,start-g.header-top) : 0;
            c.height = plotHeight + top + bottom + extra;
            c.margin = {...c.margin, t:top, b:bottom, autoexpand:false};
            if (g.legend) c.legend = {...c.legend, orientation:'h', x:0,
                xref:'container', xanchor:'left', y:1-4/c.height,
                yref:'container', yanchor:'top'};
            for (const k of Object.keys(c).filter(k => /^[xy]axis\d*$/.test(k)))
                c[k] = {...c[k], automargin:false};
            s.rendered = true;
            pendingCharts.delete(s.node);
            Plotly.newPlot(s.node, s.traces, c, {responsive:true, displaylogo:false,
                scrollZoom:false});
        }
    }
}

function plot(parent, title, traces, layout = {}, wide = false) {
    // Remove color-scale outlines without changing gradients or ticks.
    for (let t of traces) {
        if (t.colorbar) t.colorbar = { ...t.colorbar, outlinewidth: 0,
            tickfont: {...t.colorbar.tickfont, size: 11} };
        if (t.marker?.colorbar) {
            t.marker.colorbar = { ...t.marker.colorbar, outlinewidth: 0 };
        }
        if (t.type === 'scatter' && t.mode === 'lines+markers') {
            t.line = { width: 1.7, ...t.line };
            t.marker = { size: 5, ...t.marker };
        }
    }

    // Create the chart container.
    let d = el('div', parent);
    d.className = 'chart' + (wide ? ' wide' : '');
    let base = {
        title: {
        text: '<b>' + title + '</b>',
        x: 0,
        font: { size: 14 }
    },
        font: {
        family:
        'Segoe UI, Arial',
        size: 13,
        color: '#1F2937'
    },
        paper_bgcolor: 'white',
        plot_bgcolor: 'white',
        height: 380,
        margin: {
            l: 65,
            r: 55,
            t: 65,
            b: 65
        },
        legend: {
            orientation: 'h',
            y: 1.08,
            x:
        1,
            xanchor: 'right',
            font: { size: 11 }
        },
        xaxis: { automargin: true },
        yaxis: { gridcolor:
        '#E5E7EB', automargin: true },
        colorway: palette
    };
    const config = { ...base, ...layout };
    // Keep compact axis ticks independent of full-precision hover labels.
    for (const key of Object.keys(config).filter(k => /^[xy]axis\d*$/.test(k))) {
        const axis = config[key];
        const title = String(axis.title?.text || axis.title || '');
        const count = new RegExp(
            '^(?:Total |Submitted |Winning |Non-winning |Clicked |Converted |Reached )?' +
            '(?:Bids|Impressions|Clicks|Conversions|User IDs)' +
            String.raw`(?:\s*\(log scale\))?$`, 'i').test(title);
        if (count && axis.hoverformat == null)
            config[key] = {...axis, hoverformat: ',.0f'};
    }
    // HTML headings are independent of the plotting rectangle.
    const headingText = config.title?.text || '';
    if (title) {
        const wrapper = document.createElement('div');
        wrapper.className = 'chart' + (wide ? ' wide' : '');
        d.before(wrapper);
        const heading = el('div', wrapper);
        heading.className = 'chart-heading';
        heading.innerHTML = headingText;
        wrapper.append(d);
        d.className = 'chart-plot';
    }
    delete config.title;
    const paired = !wide && !!parent.closest('.charts');
    for (const t of traces.filter(t => t.type === 'pie')) {
        const positive = (t.values || []).filter(v => v > 0);
        if (positive.length === 1 && !title.includes('Media Cost Share')) {
            t.text = t.labels.map((v,i) => t.values[i] > 0 ?
                String(v).replace(/ — 100(?:\.0+)?%$/, '') + '<br>100%' : '');
            t.texttemplate = '%{text}';
            t.textinfo = 'text';
        }
    }
    // Limit bar thickness when filtering leaves only a few categories.
    for (const t of traces.filter(t => t.type === 'bar' && t.orientation === 'h')) {
        const count = new Set(t.y || []).size;
        if (count <= 2) t.width = Math.min(typeof t.width === 'number' ? t.width : .8,
            config.barmode === 'group' ? .22 : .38);
    }
    if (title.includes('Retained vs Removed')) config.height = 245;
    if (title.includes('Candidate Cost vs Conversion Share')) config.height = 235;
    if (title.includes('Audience Exposure Concentration')) {
        for (const t of traces) t.textfont = { ...t.textfont, size: 10 };
        config.bargap = .25;
    }
    if (title.includes('Media Cost Share')) config.uniformtext = {minsize: 11, mode: 'hide'};
    
    if (title.includes('CPM vs. CTR by Advertiser')) {
        config.yaxis = {...config.yaxis, tickformat: '.3~%'};
        config.xaxis = {...config.xaxis, tickformat: '$.4~f'};
    }
    if (title.includes('by Hour of Day')) config.xaxis = {...config.xaxis,
        range: [-.5,24.3], tickmode:'array', tickvals:Array.from({length:13},(_,i)=>2*i)};

    // Keep stacked-bar labels at their intended size; hide labels that do not fit.
    if (config.barmode === 'stack' || config.barmode === 'relative') {
        const labels = traces.filter(t => t.type === 'bar' && t.textposition === 'inside');
        if (labels.length) {
            const size = Math.max(...labels.map(t => t.textfont?.size ?? base.font.size));
            for (const t of labels) t.textfont = { ...t.textfont, size };
            config.uniformtext = { minsize: size, mode: 'hide' };
        }
    }

    // Normalize axis titles and numeric formatting.
    for (const key of Object.keys(config).filter(k => /^[xy]axis\d*$/.test(k))) {
        config[key] = {
            ...base[key],
            ...config[key],
            automargin: paired ? false : true
        };
        if (key.startsWith('x') && !['date','category','multicategory',
            'log'].includes(config[key].type)) {
            config[key].separatethousands = true;
        }
        if (typeof config[key].title === 'string') {
            config[key].title = { text: config[key].title, standoff: 12 };
        }
    }

    const trim = v => typeof v === 'string' ? v.replace(
        /(-?\d+\.\d*?[1-9])0+(?=%|$|<br>)/g, '$1').replace(
        /(-?\d+)\.0+(?=%|$|<br>)/g, '$1') : v;
    const trimArray = v => Array.isArray(v) ? v.map(trimArray) : trim(v);
    for (const t of traces) {
        if (t.text) t.text = trimArray(t.text);
        if (t.labels) t.labels = trimArray(t.labels);
    }
    for (const a of config.annotations || []) a.text = trim(a.text);
    // Explicit vertical hover labels for traces without a custom template.
    for (const t of traces) {
        if (t.hovertemplate || t.hoverinfo === 'skip' || t.hoverinfo === 'none') continue;
        const axisLabel = (axis, fallback) => axis?.title?.text || axis?.title || fallback;
        const xa = config.xaxis, ya = config[t.yaxis === 'y2' ? 'yaxis2' : 'yaxis'];
        const format = axis => axis?.hoverformat || axis?.tickformat || '';
        const token = (key, axis) => '%{' + key + (format(axis) ? ':' + format(axis) : '') + '}';
        if (t.type === 'heatmap') t.hovertemplate = axisLabel(ya,'Category') + ': %{y}<br>' +
            axisLabel(xa,'Group') + ': %{x}<br>Value: %{text}<extra></extra>';
        else if (t.type === 'pie' || t.type === 'treemap') t.hovertemplate =
            'Category: %{label}<br>Value: %{value:,.0f}<extra></extra>';
        else if (t.type === 'bar' || t.type === 'scatter') t.hovertemplate =
            axisLabel(t.orientation === 'h' ? ya : xa,'Category') + ': ' +
            token(t.orientation === 'h' ? 'y' : 'x',t.orientation === 'h' ? ya : xa) + '<br>' +
            (t.name || axisLabel(t.orientation === 'h' ? xa : ya,'Value')) + ': ' +
            token(t.orientation === 'h' ? 'x' : 'y', t.orientation === 'h' ? xa : ya) +
            '<extra></extra>';
    }
    // Register the chart; construct its row geometry before Plotly.newPlot.
    registerChart(d, traces, config, wide);
    return d;
}
const bar = (x, y, name, color = palette[0]) => ({
    type: 'bar',
    x,
    y,
    name,
    marker: { color }
});
const line = (x, y, name, color = palette[0]) => ({
    type: 'scatter',
    mode: 'lines+markers',
    x,
    y,
    name,
    line: { color },
    connectgaps: false
});
const scatter = (x, y, text, color = palette[0]) => ({
    type: 'scatter',
    mode: 'markers',
    x,
    y,
    text,
    marker: { color, size: 11 },
    hovertemplate: '%{text}<br>%{x}<br>%{y}<extra></extra>'
});

// ------------------------------------------------------------
// Create a selection control and bind its callback
// ------------------------------------------------------------
function select(parent, label, options, value, callback) {
    let w = el('div', parent);
    w.className = 'control';
    el('label', w, label);
    let s = el('select', w);
    for (let o of options) {
        let a = el('option', s, Array.isArray(o) ? o[1] : cleanAdvertiser(o));
        a.value = Array.isArray(o) ? o[0] : o;
    }
    s.value = value;
    s.onchange = () => callback(s.value);
    return s;
}

// ------------------------------------------------------------
// Render a ranked metric chart
// ------------------------------------------------------------
function chartMetric(parent, title, rows, dim, k, limit = 0) { let r = limit ? [...rows].sort((a,
    b) => (b.imps ?? 0) - (a.imps ?? 0)).slice(0, limit) : sort(rows, dim); return plot(parent,
    title, [bar(r.map(x => x[dim]), r.map(x => metric(x, k)), k)], { yaxis: { tickformat: ['ctr',
    'cvr', 'rate'].includes(k) ? '.2~%' : undefined, automargin: true } }); }

// ------------------------------------------------------------
// Build a two-dimensional metric heatmap
// ------------------------------------------------------------
function heat(parent, title, rows, x, y, k) { let xs = [...new Set(rows.map(r => r[x]))],
    ys = [...new Set(rows.map(r => r[y]))]; let m = new Map(rows.map(r => [JSON.stringify([r[x],
    r[y]]), metric(r, k)])); plot(parent, title, [{
        type: 'heatmap',
        x: xs,
        y: ys,
        z:
    ys.map(a => xs.map(b => m.get(JSON.stringify([b, a])) ?? null)),
        colorscale: k === 'cpm' ? [[0,
    '#EFF6FF'], [1, '#2563EB']] : k === 'ctr' ? [[0, '#F0FDFA'], [1, '#65B3A6']] : [[0, '#E8FAF6'],
    [1, '#0D9488']],
        zmin: k === 'rate' ? 0 : undefined,
        zmax: k === 'rate' ? 1 : undefined,
        text:
    ys.map(a => xs.map(b => fmt(m.get(JSON.stringify([b, a])), k))),
        texttemplate: '%{text}',
        colorbar: { tickformat: k === 'cpm' ? '$.3~f' : '.0~%' },
        hoverongaps: false
    }], { yaxis: {
    automargin: true } }); }
const delivery = [['Total Bids', 'bids'], ['Total Impressions', 'imps']], engagement = [['Clicks',
    'clicks'], ['CTR', 'ctr'], ['Clicked Impressions', 'clicked'], ['Conversions', 'conv'], ['CVR',
    'cvr']], media = [['Media Cost', 'costUSD'], ['CPC', 'cpc'], ['CPA', 'cpa']],
    eff = [['Avg. Submitted Bid CPM', 'bidCPM'], ['Avg. Winning Bid CPM', 'winCPM'], ['Media CPM',
    'cpm'], ['Bid-to-Media CPM Gap', 'gap']];

// ------------------------------------------------------------
// Combine aggregates using shared dimension keys
// ------------------------------------------------------------
function merge(a, b, keys) {
    let m = new Map();
    for (let r of [...a, ...b]) {
        let k = JSON.stringify(keys.map(x => r[x]));
        m.set(k, { ...m.get(k), ...r });
    }
    return [...m.values()];
}

// ------------------------------------------------------------
// Combine hourly bidding and impression data
// ------------------------------------------------------------
async function hourly() { let b = await group('bid_hour', ['date', 'hour']),
    i = await group('imp_hour', ['date', 'hour']); return merge(b, i, ['date', 'hour']).sort((a,
    b) => a.date.localeCompare(b.date) || Number(a.hour) - Number(b.hour)); }
const ts = r => r.date + 'T' + String(r.hour).padStart(2, '0') + ':00:00';

// ------------------------------------------------------------
// Represent missing hourly observations
// ------------------------------------------------------------
function hourlyGaps(observed) {
    const h = [];
    for (const r of observed) {
        const prev = h.at(-1);
        if (prev && Date.parse(ts(r) + 'Z') - Date.parse(ts(prev) + 'Z') > 3600000) {
            const gap = new Date(Date.parse(ts(prev) + 'Z') + 3600000);
            h.push({
                date: gap.toISOString().slice(0, 10),
                hour: gap.getUTCHours(),
                gap: true
            });
        }
        h.push(r);
    }
    return h;
}
const cleanAdvertiser = v => String(v).replace(/(\(\d+\)) \(\d+\)$/, '$1');
const metricNames = {
    bids: 'Submitted Bids',
    wins: 'Winning Bids',
    rate: 'Win Rate',
    costUSD: 'Media Cost',
    imps: 'Impressions',
    clicks: 'Clicks',
    clicked: 'Clicked Impressions',
    conv: 'Conversions',
    ctr: 'CTR',
    cvr: 'CVR',
    cpc: 'CPC',
    cpa: 'CPA',
    bidCPM: 'Avg. Submitted Bid CPM',
    winCPM: 'Avg. Winning Bid CPM',
    cpm: 'Media CPM'
};
const note = (p, text) => { el('p', p, text).className = 'notice'; };
function emptyNotice(p, message = 'No records match the selected filters.') {
    const box = el('div', p);
    box.className = 'scope-notice';
    box.setAttribute('role', 'status');
    el('strong', box, message);
    el('div', box, 'Adjust your filters to view analytical results.');
}
function emptyCounts(r, keys) {
    if (!Object.keys(r).length) return Object.fromEntries(keys.map(k => [k, 0]));
    return r;
}

// ------------------------------------------------------------
// Page 1 — Executive Overview and performance trends
// ------------------------------------------------------------
async function executive(p) {
    const b = emptyCounts(sum(await group('bid_hour')), ['bids', 'wins']);
    const i = emptyCounts(sum(await group('imp_hour')),
        ['imps', 'clicks', 'clicked', 'conv', 'cost']);
    const r = { ...b, ...i };
    if (!b.bids && !i.imps) emptyNotice(p);
    else if (!i.imps) emptyNotice(p, 'No impressions match the selected filters.');
    else if (!b.bids) emptyNotice(p, 'No bids match the selected filters.');
    const value = k => cardValue(r, k);
    const totalCost = metric(r, 'costUSD');
    const roundedCost = totalCost == null || !Number.isFinite(totalCost) ? 'N/A' :
        '$' + totalCost.toLocaleString('en-US', { maximumFractionDigits: 0 });
    const impressionOnly = ['gender', 'interest_type', 'landing_page'];
    if (impressionOnly.some(k => applied[k]?.length)) {
        const message = ('Landing page and audience filters apply only to ' +
                        'impression-based ') +
            ('metrics. Total Bids, Win Rate, Average Submitted Bid ' +
            'CPM and Average Winning ') +
            'Bid CPM use shared filters only.';
        el('p', p, message).className = 'scope-notice';
    }
    const kp = el('div', p);
    kp.className = 'executive-panels';
    panel(kp, 'Bidding & Delivery', [
        ['Total Bids', value('bids'), 'Submitted auction bids'],
        ['Total Impressions', value('imps'), 'Win Rate: ' + value('rate')]
    ]);
    panel(kp, 'Engagement & Conversion', [
        ['Clicks', value('clicks'),
            'CTR (Click-Through Rate): ' + value('ctr')],
        ['Clicked Impressions', value('clicked'), 'Impressions with at least one click'],
        ['Conversions', value('conv'), 'CVR (Conversion Rate): ' + value('cvr')]
    ], '#0D9488', '#F0FDFA');
    panel(kp, 'Media Cost Efficiency', [
        ['Total Media Cost', roundedCost, 'USD media investment'],
        ['CPC', value('cpc'), 'Cost per Click'],
        ['CPA', value('cpa'), 'Cost per Acquisition']
    ], '#2563EB', '#EFF6FF');
    panel(kp, 'Bidding & Pricing Efficiency', [
        ['Avg. Submitted Bid CPM', value('bidCPM'), 'Average submitted bid price'],
        ['Avg. Winning Bid CPM', value('winCPM'), 'Average winning bid price'],
        ['Media CPM', value('cpm'), 'Media cost per 1,000 eligible impressions'],
        ['Bid-to-Media CPM Gap', value('gap'), 'Bid minus media CPM on eligible impressions']
    ], '#7C3AED', '#F8F5FF');
    const trendSection = el('section', p);
    trendSection.className = 'trend-section';
    el('h2', trendSection, 'Performance Trends');
    const observed = await hourly(), daily = new Map();
    const h = hourlyGaps(observed);
    for (const d of new Set(observed.map(r => r.date))) {
        daily.set(d, sum(observed.filter(r => r.date === d)));
    }
    const options = {
        'Bids & Wins': ['bids', 'wins'],
        'Win Rate': ['rate'],
        'Media Cost & Impressions': ['costUSD', 'imps'],
        'Clicks & Clicked Impressions': ['clicks', 'clicked'],
        'CTR & CPC': ['ctr', 'cpc'],
        'CPM Comparison': ['bidCPM', 'winCPM', 'cpm']
    };
    const toolbar = el('div', trendSection);
    toolbar.className = 'trend-controls';
    const legend = el('div', toolbar), slot = el('div', toolbar);
    legend.className = 'trend-legend';
    const target = el('div', trendSection);
    target.className = 'trend-plot';
    const trendColors = ['#6366F1', '#0D9488', '#7C3AED'];
    const axis = m => ({
        title: { text: metricNames[m], standoff: 18 },
        automargin: true,
        tickformat: ['ctr', 'cvr', 'rate'].includes(m) ? '.2~%' :
            m === 'costUSD' ? '$,.2~f' :
            ['cpc', 'cpa', 'bidCPM', 'winCPM', 'cpm'].includes(m) ? '$,.4~f' : '~s'
    });

    // ------------------------------------------------------------
    // Update the selected trend metric
    // ------------------------------------------------------------
    function trend(k) {
        target.querySelectorAll('.js-plotly-plot').forEach(d => Plotly.purge(d));
        target.replaceChildren();
        const ms = options[k];
        legend.replaceChildren();
        ms.forEach((m, j) => {
            const item = el('span', legend, '● ' + metricNames[m]);
            item.style.color = trendColors[j];
        });
        if (!observed.length || !ms.some(m => observed.some(r =>
            Number.isFinite(metric(r, m))))) {
            emptyNotice(target, 'No matching data for the selected performance metric.');
            return;
        }
        const dual = ['Media Cost & Impressions', 'CTR & CPC'].includes(k);
        const traces = ms.map((m, j) => ({
            ...line(h.map(ts), h.map(r => r.gap ? null : metric(r, m)), metricNames[m],
                trendColors[j]),
            yaxis: dual && j === ms.length - 1 ? 'y2' : 'y',
            customdata: h.map(r => r.gap ? [] : [fmt(metric(r, m), m),
                fmt(metric(daily.get(r.date), m), m)]),
            hovertemplate: '%{x}<br>Hourly: %{customdata[0]}<br>Daily: %{customdata[1]}' +
                '<extra>%{fullData.name}</extra>'
        }));
        plot(target, '', traces, {
            height: 300,
            margin: {
                l: 90,
                r: 90,
                t: 12,
                b: 45
            },
            title: { text: '' },
            showlegend: false,
            xaxis: {
                type: 'date',
                tickformat: '%b %d',
                dtick: 86400000,
                showgrid: true,
                gridcolor: '#CBD5E1',
                griddash: 'dash'
            },
            yaxis: {...axis(ms[0]), rangemode: 'tozero',
                ...(k === 'Clicks & Clicked Impressions' ?
                    {title: {text: 'Clicks / Clicked Impressions', standoff: 18}} : {})},
            yaxis2: {
                ...axis(ms.at(-1)),
                overlaying: 'y',
                side: 'right',
                visible: dual,
                rangemode: 'tozero',
                range: dual ? [0, Math.max(k === 'CTR & CPC' ? 0.01 : 1,
                    ...h.map(r => r.gap ? 0 : (metric(r, ms.at(-1)) || 0))) * 1.1] : undefined,
                showgrid: false
            }
        });
    }
    const metricSelect = select(slot, 'Performance metric', Object.keys(options),
        'Bids & Wins', trend);
    metricSelect.setAttribute('aria-label', 'Performance metric');
    trend('Bids & Wins');
    note(p, ('Hourly values · Actual aggregates for selected filters. ' +
            'Undefined ratios are omitted.'));
    note(p, ('Winning bids use bidding timestamps; impression counts ' +
            'may differ by hour or filter.'));
    el('h2', p, 'Advertiser Performance Comparison');
    const a = merge(await group('bid_hour', ['advertiser']),
        await group('imp_hour', ['advertiser']), ['advertiser']);
    a.sort((x, y) => (y.bids ?? 0) - (x.bids ?? 0));
    const maxB = Math.max(1, ...a.map(r => r.bids ?? 0));
    const maxC = Math.max(1e-15, ...a.flatMap(r => [metric(r, 'winCPM'), metric(r, 'cpm')]));
    const traces = ['bids', 'wins', 'winCPM', 'cpm'].map((k, j) => ({
        type: 'bar',
        orientation: 'h',
        width: 0.29,
        y: a.map((r, i) => i + (j % 2 ? 0.17 : -0.17)),
        x: a.map(r => metric(r, k) == null ? null : metric(r, k) / (j < 2 ? -maxB : maxC)),
        text: a.map(r => fmt(metric(r, k), k)),
        textposition: 'outside',
        cliponaxis: false,
        customdata: a.map(r => cleanAdvertiser(r.advertiser)),
        name: ['Total Bids', 'Winning Bids', 'Avg. Winning Bid CPM', 'Media CPM'][j],
        marker: { color: ['#4F46E5', '#A5B4FC', '#7C3AED', '#C4B5FD'][j] },
        hovertemplate: 'Advertiser: %{customdata}<br>%{fullData.name}: %{text}<extra></extra>'
    }));
    if (!a.length) {
        el('h4', p, 'Bidding Volume & Media Pricing');
        emptyNotice(p);
    } else plot(p, 'Bidding Volume & Media Pricing', traces, {
        barmode: 'overlay',
        height: Math.max(230, 70 * a.length + 100),
        margin: {
            l: 15,
            r: 35,
            t: 85,
            b: 25
        },
        legend: {
            orientation: 'h',
            x: 1,
            xanchor: 'right',
            y: 1.06,
            yanchor: 'bottom',
            font: { size: 11 }
        },
        xaxis: {
            range: [-1.35, 1.3],
            showticklabels: false,
            showgrid: false,
            zeroline: true
        },
        yaxis: {
            tickmode: 'array',
            tickvals: a.map((r, i) => i),
            ticktext: a.map(r => cleanAdvertiser(r.advertiser)),
            autorange: false,
            automargin: true,
            showgrid: false,
            range: [Math.max(1.25, a.length - 0.5), -0.5]
        }
    });
    note(p, ('Winning bids are a subset of total bids. Both CPM ' +
            'measures share a scale. ') +
        ('Bid counts and CPM use separate scales. Bidding metrics ' +
        'use shared filters only.'));
    el('h2', p, 'Reach & Frequency');
    note(p, ('Full observation period. Independent advertiser ' +
            'selection; other filters do not apply.'));
    const content = el('div', p);
    await reachBlock(content, 'All', true);
    const d = el('details', p);
    d.className = 'measurement';
    el('summary', d, 'Measurement Coverage & KPI Definitions');
    // Measurement coverage for the selected impression population.
    el('h4', d, 'Measurement Populations');
    const populations = el('ul', d);
    [
        'Identified impressions: ' + fmt(i.identified),
        'Cost-eligible impressions: ' + fmt(i.eligible_imps),
        'Impressions with missing paying price: ' + fmt(i.missing),
        'Reconstructed impressions: ' + fmt(i.reconstructed)
    ].forEach(text => el('li', populations, text));

    el('h4', d, 'KPI Definitions');
    const definitions = el('ul', d);
    [
        'Win Rate: Winning bids / submitted bids × 100%.',
        'Submitted / Winning Bid CPM: Average offered CPM for all / winning bids.',
        'Media Cost: Total recorded paying prices.',
        'Media CPM: Media cost / eligible impressions × 1,000.',
        'CTR: Click events / impressions × 100%.',
        'CPC: Media cost / eligible click events.',
        'CVR: Converted impressions / clicked impressions × 100%.',
        'CPA: Media cost / eligible converted impressions.'
    ].forEach(text => el('li', definitions, text));

    el('h4', d, 'Interpretation Notes');
    const interpretation = el('ul', d);
    [
        'Bidding metrics use shared filters; impression metrics use all applicable filters.',
        'Cost efficiency metrics use matched cost-eligible populations.',
        'Bid CPM reflects offered prices; differences between bid CPMs are not savings.',
        'User IDs are not necessarily individuals; ' +
        'observed conversions do not establish causality.',
        'All monetary values are in USD. N/A or a dash indicates an undefined metric.'
    ].forEach(text => el('li', interpretation, text));
}

// ------------------------------------------------------------
// Page 2 — Bidding Efficiency and auction performance
// ------------------------------------------------------------
async function bidding(p) {
    const indigo = '#4F46E5', teal = '#0D9488', violet = '#7C3AED';
    const filters = Object.fromEntries(Object.entries(applied).filter(([k]) =>
        !['gender', 'interest_type', 'landing_page'].includes(k)));
    const r = emptyCounts(sum(await group('bid_hour', [], filters)), ['bids', 'wins']);
    cards(p, 'Bidding & Delivery', r, [['Total Bids', 'bids'], ['Winning Bids', 'wins'],
        ['Win Rate', 'rate'], ['Avg. Submitted Bid CPM', 'bidCPM'],
        ['Avg. Winning Bid CPM', 'winCPM']]);
    if (!r.bids) { emptyNotice(p); return; }
    const h = hourlyGaps((await group('bid_hour', ['date', 'hour'], filters)).sort((a, b) =>
        ts(a).localeCompare(ts(b))));
    el('h4', p, 'Bidding Activity & Win Rate');
    const legend = {
        orientation: 'h',
        x: 1,
        xanchor: 'right',
        y: 1.08,
        yanchor: 'bottom',
        font: { size: 11 },
        traceorder: 'normal'
    };
    const secondary = {
        title: 'Win Rate',
        overlaying: 'y',
        side: 'right',
        tickformat: '.0~%',
        showgrid: false,
        rangemode: 'tozero'
    };
    plot(p, '', [line(h.map(ts), h.map(r => r.gap ? null : r.bids), 'Total Bids', indigo), {
        ...line(h.map(ts), h.map(r => r.gap ? null : metric(r, 'rate')), 'Win Rate', teal),
            yaxis: 'y2' }], {
                title: { text: '' },
                height: 300,
                margin: {
            l: 70,
            r: 75,
            t: 40,
            b: 45
        },
                legend,
                xaxis: { tickformat: '%b %d', dtick: 86400000 },
                yaxis: {
            title: 'Total Bids',
            tickformat: '~s',
            rangemode: 'tozero'
        },
                yaxis2: secondary
            });
    const g = grid(p), rows = await group('bid_hour', ['advertiser', 'exchange'], filters);
    const xs = [...new Set(rows.map(r => r.exchange))].sort();
    const ys = [...new Set(rows.map(r => r.advertiser))].sort((a, b) =>
        cleanAdvertiser(a).localeCompare(cleanAdvertiser(b)));
    const m = new Map(rows.map(r => [JSON.stringify([r.exchange, r.advertiser]), metric(r,
        'rate')]));
    const z = ys.map(y => xs.map(x => m.get(JSON.stringify([x, y])) ?? null));
    const compact = {
        height: 300,
        margin: {
        l: 70,
        r: 65,
        t: 55,
        b: 55
    },
        legend
    };
    plot(g, 'Win Rate by Advertiser & Exchange', [{
        type: 'heatmap',
        x: xs.map(x => String(x).replace(/(?: \(\d+\))+$/, '')),
        y: ys.map(cleanAdvertiser),
        z,
        zmin: 0,
        zmax: 1,
        colorscale: [[0, '#E8FAF6'], [1, teal]],
        hoverongaps: false,
        text: z.map(row => row.map(v => v == null ? '' : (v * 100).toFixed(1) + '%')),
        texttemplate: '%{text}',
        colorbar: { tickformat: '.0~%', thickness: 16 },
        hovertemplate: '%{y}<br>%{x}<br>%{z:.2%}<extra></extra>'
    }], {
        ...compact, yaxis: { autorange: 'reversed', automargin: true } });
    const observedHours = await group('bid_hour', ['hour'], filters);
    const byHour = new Map(observedHours.map(r => [Number(r.hour), r]));
    const hrs = Array.from({ length: 24 }, (_, hour) => byHour.get(hour) ?? { hour });
    plot(g, 'Impressions & Win Rate by Hour of Day', [bar(hrs.map(r => r.hour),
        hrs.map(r => r.wins ?? null), 'Impressions', '#AEDDD4'), { ...line(hrs.map(r => r.hour),
        hrs.map(r => metric(r, 'rate')), 'Win Rate', teal), yaxis: 'y2' }], {
            ...compact,
            margin: { ...compact.margin, t: 78 },
            legend: { ...legend, x: 0, xanchor: 'left', y: 1.03 },
            xaxis: {
            title: 'Hour of Day',
            dtick: 2,
            range: [-.5, 23.5]
        },
            yaxis: {
            title: 'Impressions',
            tickformat: '~s',
            rangemode: 'tozero'
        },
            yaxis2: {
            ...secondary,
            rangemode: 'tozero',
            tickfont: { color: teal },
            title: { text: 'Win Rate', font: { color: teal } }
        }
        });
    const prices = sort(await group('bid_price', ['bid_price'], filters), 'bid_price');
    const x = prices.map(r => Number(r.bid_price) * C.cpm / C.divisor);
    const labels = x.map(v => '$' + v.toFixed(4));
    const priceBar = (values, name, color, textColor) => ({
        ...bar(values, labels, name, color),
        orientation: 'h',
        text: values,
        texttemplate: '%{text:.3s}',
        textposition: 'inside',
        insidetextanchor: 'middle',
        textangle: 0,
        constraintext: 'inside',
        textfont: { size: 11, color: textColor },
        hovertemplate: '%{y}<br>' + name + ': %{x:,.0f}<extra></extra>'
    });
    plot(g, 'Bid Price Distribution', [priceBar(prices.map(r => r.wins), 'Winning Bids',
        '#A5B4FC', '#374151'), priceBar(prices.map(r => r.bids - r.wins),
        'Non-winning Bids', indigo, 'white')], {
            ...compact,
            margin: {
            ...compact.margin,
            l: 65,
            r: 25
        },
            barmode: 'stack',
            bargap: .25,
            uniformtext: { minsize: 11, mode: 'hide' },
            xaxis: { title: 'Total Bids',
            tickformat: '~s' },
            yaxis: {
            title: 'Submitted Bid CPM (USD)',
            type: 'category',
            autorange: 'reversed',
            showgrid: false
        }
        });
    const rates = prices.map(r => metric(r, 'rate'));
    const wins = prices.map(r => r.wins || 0);
    const maxRate = Math.max(0, ...rates.filter(Number.isFinite));
    const span = x.length ? Math.max(...x) - Math.min(...x) : 0;
    const pad = Math.max(.003, span * .09);
    const priceTick = span > .08 ? .02 : span > .03 ? .01 : .005;
    const rateTick = maxRate + .10 > .70 ? .2 : .1;
    plot(g, 'Win Rate vs. Bid Price', [{
        type: 'scatter',
        x,
        y: rates,
        mode: 'markers+text',
        text: wins,
        texttemplate: '%{text:,.0f}',
        textposition: x.map((_, i) => i % 2 ? 'bottom center' : 'top center'),
        textfont: { size: 11, color: '#374151' },
        cliponaxis: false,
        marker: {
            color: violet,
            size: wins,
            sizemode: 'area',
            sizeref: Math.max(2 * Math.max(0, ...wins) / 45**2, 1),
            sizemin: 5,
            opacity: .75,
            line: { color: 'white', width: 1 }
        },
        customdata: prices.map(r => [r.bids, r.wins]),
        hovertemplate: 'Bid CPM: $%{x:.4f}<br>Win Rate: %{y:.2%}<br>' +
            ('Bids: %{customdata[0]:,.0f}<br>Impressions: ' +
            '%{customdata[1]:,.0f}<extra></extra>')
    }], {
        ...compact,
        annotations: [{
            text: 'Bubble size and labels represent impressions',
            xref: 'paper',
            yref: 'paper',
            x: 0,
            y: 1.16,
            xshift: -50,
            xanchor: 'left',
            showarrow: false,
            font: { size: 12, color: '#64748b' }
        }],
        margin: {
            ...compact.margin,
            l: 65,
            r: 25
        },
                xaxis: {
            title: 'Submitted Bid CPM (USD)',
            tickformat: '$.4~f',
            ...(x.length === 1 ? {tickmode:'array', tickvals:x} : {}),
            range: x.length ? [Math.min(...x) - pad, Math.max(...x) + pad] : undefined,
            nticks: 5, ticks:'outside', ticklen:6,
            showgrid: false
        },
                yaxis: {
                title: 'Win Rate',
                tickformat: '.0~%',
                range: [0, Math.min(1.12, maxRate + .12)],
                dtick: rateTick
            }
            });
    note(p, ('Win rates are weighted by submitted bids. Missing ' +
            'combinations are undefined. ') +
        ('Price relationships are observed associations, not ' +
        'causal effects. All prices are in USD; ') +
        'only bidding-compatible filters apply.');
}

// ------------------------------------------------------------
// Page 3 — Media Cost Efficiency and price relationships
// ------------------------------------------------------------
async function cost(p) {
    const total = emptyCounts(sum(await group('imp_hour')), ['imps', 'cost']);
    cards(p, 'Media Cost Efficiency', total, [['Media Cost', 'costUSD'], ['CPM', 'cpm'],
        ['CPC', 'cpc'], ['CPA', 'cpa']], '#2563EB', '#EFF6FF');
    if (!total.imps) { emptyNotice(p); return; }
    const blue = '#2563EB', light = '#BFDBFE';
    const short = v => cleanAdvertiser(v).replace(/(?: \(\d+\))+$/, '')
        .replace('Chinese vertical e-commerce', 'Chinese vertical')
        .replace('International e-commerce', 'International');
    const colors = {
        'Chinese vertical': '#8285F4',
        International: '#3DA99F',
        Oil: '#F7B13C',
        Software: '#A27CF8',
        Tire: '#629BF8'
    };
    const a = (await group('imp_hour', ['advertiser'])).sort((x, y) =>
        short(x.advertiser).localeCompare(short(y.advertiser)));
    const d = await group('imp_hour', ['date', 'advertiser']);
    const dates = [...new Set(d.map(r => r.date))].sort();
    const g = grid(p), compact = { height: 320, margin: {
        l: 65,
        r: 30,
        t: 55,
        b: 50
    } };
    const money = (v, n) => v == null ? '' : '$' + v.toLocaleString('en-US', {
        minimumFractionDigits: n, maximumFractionDigits: n });
    const daily = dates.map(date => metric(sum(d.filter(r => r.date === date)), 'costUSD'));
    const peak = Math.max(0, ...daily.filter(Number.isFinite));
    const stacks = a.map(r => {
        const q = new Map(d.filter(x => x.advertiser === r.advertiser).map(x =>
            [x.date, metric(x, 'costUSD')]));
        const y = dates.map(date => q.get(date) ?? null);
        return {
            ...bar(dates, y, short(r.advertiser), colors[short(r.advertiser)]),
            text: y.map(v => a.length === 1 ? '' : money(v, 2)),
            textposition: 'inside',
            textangle: 0,
            textfont: { color: '#F1F5F9', size: 11 },
            constraintext: 'inside',
            hovertemplate: '%{x}<br>$%{y:,.2f}<extra></extra>'
        };
    });
    stacks.push({
        type: 'scatter',
        mode: 'text',
        x: dates,
        y: daily.map(v => v == null ? null : v + peak * .025),
        text: daily.map(v => '<b>' + money(v, 2) + '</b>'),
        textposition: 'top center',
        textfont: { color: '#64748B', size: 12 },
        showlegend: false,
        hoverinfo: 'skip'
    });
    plot(g, 'Media Cost Trends by Advertiser', stacks, {
        ...compact,
        barmode: 'stack',
        showlegend: true,
        margin: {
            l: 70,
            r: 15,
            t: 50,
            b: 85
        },
        uniformtext: { minsize: 9, mode: 'hide' },
        legend: {
            orientation: 'h',
            traceorder: 'normal',
            x: 0,
            y: 1.04,
            yanchor: 'bottom',
            font: { size: 10 }
        },
        xaxis: {
            type: 'date',
            dtick: 86400000,
            tickformat: '%b %d'
        },
        yaxis: {
            title: 'Media Cost (USD)',
            tickformat: '$,.2~f',
            range: [0, peak * 1.2 || 1]
        }
    });
    const share = a.filter(r => metric(r, 'costUSD') != null);
    plot(g, 'Media Cost Share by Advertiser', [{
        type: 'pie',
        hole: .55,
        sort: false,
        labels: share.map(r => short(r.advertiser)),
        values: share.map(r => metric(r, 'costUSD')),
        marker: { colors: share.map(r => colors[short(r.advertiser)]) },
        texttemplate: '%{percent:.1~%}',
        textposition: 'inside',
        insidetextorientation: 'horizontal',
        textfont: { size: 13, color: '#F1F5F9' },
        hovertemplate: 'Advertiser: %{label}<br>Media cost: $%{value:,.2f}<br>' +
            'Share: %{percent:.1~%}<extra></extra>'
    }],
        {
            ...compact,
            showlegend: true,
            legend: {orientation: 'h', font: {size: 10}},
            margin: {
            l: 20,
            r: 20,
            t: 45,
            b: 25
        }
        });
    const ex = await group('imp_hour', ['advertiser', 'exchange']);
    const xs = [...new Set(ex.map(r => r.exchange))].sort();
    const ys = a.map(r => r.advertiser);
    const lookup = new Map(ex.map(r => [JSON.stringify([r.advertiser, r.exchange]), r]));
    const matrix = ys.map(y => xs.map(x => lookup.get(JSON.stringify([y, x])) ?? {}));
    const z = matrix.map(row => row.map(r => metric(r, 'cpm')));
    plot(g, 'CPM by Advertiser & Exchange', [{
        type: 'heatmap',
        z,
        x: xs.map(x => String(x).replace(/(?: \(\d+\))+$/, '')),
        y: ys.map(cleanAdvertiser),
        colorscale: [[0, '#EFF6FF'], [1, blue]],
        colorbar: { tickformat: '$.3~f', thickness: 12, xpad: 4 },
        textfont: {size: 11},
        text: z.map(row => row.map(v => money(v, 4))),
        texttemplate: '%{text}',
        hoverongaps: false,
        customdata: matrix.map(row => row.map(r => r.eligible_imps ?? null)),
        hovertemplate: '%{y} · %{x}<br>CPM: $%{z:.4f}<br>Cost-eligible impressions: ' +
            '%{customdata:,.0f}<extra></extra>'
    }], { ...compact,
        yaxis: {
            autorange: 'reversed',
            showgrid: false,
            automargin: true
        } });
    const observed = new Map((await group('imp_hour', ['hour'])).map(r => [Number(r.hour), r]));
    const h = Array.from({ length: 24 }, (_, hour) => observed.get(hour) ?? { hour });
    plot(g, 'Impressions & CPM by Hour of Day', [bar(h.map(r => r.hour),
        h.map(r => r.imps ?? null), 'Impressions', light), { ...line(h.map(r => r.hour),
        h.map(r => metric(r, 'cpm')), 'CPM', blue), yaxis: 'y2' }], {
            ...compact,
            margin: {
            l: 65,
            r: 75,
            t: 82,
            b: 50
        },
            legend: {
            orientation: 'h',
            x: 1,
            xanchor: 'right',
            y: 1.12,
            yanchor: 'bottom',
            font: { size: 11 }
        },
            xaxis: {
            title: 'Hour of Day',
            dtick: 2,
            range: [-.5, 24]
        },
            yaxis: {
            title: 'Impressions',
            tickformat: '~s',
            rangemode: 'tozero'
        },
            yaxis2: {
            title: 'CPM (USD)',
            overlaying: 'y',
            side: 'right',
            tickformat: '$.4~f',
            showgrid: false,
            rangemode: 'tozero',
            tickfont: { color: blue }
        }
        });
    const points = a.filter(r => metric(r, 'cpm') != null && metric(r, 'ctr') != null);
    const px = points.map(r => metric(r, 'cpm')), py = points.map(r => metric(r, 'ctr'));
    const bx = metric(total, 'cpm'), by = metric(total, 'ctr');
    const xaxis = { title: 'CPM (USD)', tickformat: '$.3~f' };
    const yaxis = { title: 'CTR', tickformat: '.2~%' }, shapes = [];
    if (points.length && bx != null && by != null) {
        const lo = Math.min(bx, ...px), hi = Math.max(bx, ...px);
        const low = Math.min(by, ...py), high = Math.max(by, ...py);
        const dx = Math.max((hi - lo) * .28, .001), dy = Math.max((high - low) * .28, .0001);
        xaxis.range = [Math.max(0, lo - dx), hi + dx];
        yaxis.range = [Math.max(0, low - dy), high + dy];
        const rect = (x0, x1, y0, y1, fillcolor) => ({
            type: 'rect',
            x0,
            x1,
            y0,
            y1,
            fillcolor,
            line: { width: 0 },
            layer: 'below'
        });
        shapes.push(rect(xaxis.range[0], bx, by, yaxis.range[1], '#D1FAE5'),
            rect(bx, xaxis.range[1], yaxis.range[0], by, '#FEE2E2'),
            {
                type: 'line',
                x0: bx,
                x1: bx,
                y0: yaxis.range[0],
                y1: yaxis.range[1],
                line: { dash: 'dot', color: '#64748B' }
            },
            {
                type: 'line',
                x0: xaxis.range[0],
                x1: xaxis.range[1],
                y0: by,
                y1: by,
                line: { dash: 'dot', color: '#64748B' }
            });
    }
    plot(g, 'CPM vs. CTR by Advertiser', [{
        type: 'scatter',
        mode: 'markers+text',
        x: px,
        y: py,
        text: points.map(r => short(r.advertiser)),
        textposition: points.map((r, i) =>
            i % 2 ? 'bottom center' : 'top center'),
        textfont: { size: 12 },
        cliponaxis: false,
        marker: {
            color: blue,
            size: points.map(r => r.imps),
            sizemode: 'area',
            sizeref: Math.max(1, 2 * Math.max(0, ...points.map(r => r.imps)) / 35**2),
            sizemin: 5,
            opacity: .7
        },
        customdata: points.map(r => r.imps),
        hovertemplate: '%{text}<br>CPM: $%{x:.4f}<br>CTR: %{y:.2%}<br>' +
            'Impressions: %{customdata:,.0f}<extra></extra>'
    }], {
                ...compact,
                xaxis,
                yaxis,
                shapes,
                title: {
            text: '<b>CPM vs. CTR by Advertiser</b><br>' +
            ('<span style="font-size:12px;color:#64748B">Bubble size ' +
            'represents total impressions.</span>'),
            x: 0,
            xanchor: 'left',
            xref: 'container',
            font: { size: 14 }
        },
                margin: {
            l: 65,
            r: 25,
            t: 75,
            b: 55
        }
            });
    const rows = a.map((r, i) => i), traces = [];
    for (const [k, color, offset] of [['cpm', '#93B5F5', -.20], ['cpc', blue, .20],
        ['cpa', '#7C3AED', 0]]) {
        const right = k === 'cpa', values = a.map(r => metric(r, k));
        traces.push({
            type: 'bar',
            orientation: 'h',
            x: values,
            y: rows.map(i => i + offset),
            xaxis: right ? 'x3' : 'x',
            width: right ? .72 : .38,
            name: k.toUpperCase(),
            marker: { color },
            text: values.map(v => money(v, right ? 2 : 3)),
            textposition: 'outside',
            textangle: 0,
            cliponaxis: false,
            textfont: { size: 11 },
            customdata: a.map(r => short(r.advertiser)),
            hovertemplate: '%{customdata}<br>' + k.toUpperCase() + ': $%{x:.4f}<extra></extra>'
        });
    }
    traces.push({
        type: 'scatter',
        mode: 'text',
        xaxis: 'x2',
        x: rows.map(() => .5),
        y: rows,
        text: a.map(r => '<b>' + short(r.advertiser) + '</b>'),
        textfont: { size: 11 },
        showlegend: false,
        hoverinfo: 'skip'
    });
    const limit = keys => Math.max(0, ...a.flatMap(r => keys.map(k => metric(r,
        k) ?? 0))) * 1.5 || 1;
    plot(g, 'Cost Efficiency by Advertiser', traces, {
        ...compact,
        barmode: 'overlay',
        margin: {
            l: 10,
            r: 15,
            t: 82,
            b: 55
        },
        legend: {
            orientation: 'h',
            x: 1,
            xanchor: 'right',
            y: 1.12,
            yanchor: 'bottom',
            font: { size: 11 }
        },
        xaxis: {
            domain: [0, .36],
            range: [limit(['cpm', 'cpc']), 0],
            title: 'CPM / CPC (USD)',
            tickformat: '$.3~f',
            showgrid: false,
            nticks: 4
        },
        xaxis2: {
            domain: [.36, .64],
            range: [0, 1],
            visible: false
        },
        xaxis3: {
            domain: [.64, 1],
            range: [0, limit(['cpa'])],
            title: 'CPA (USD)',
            showticklabels: a.some(r => metric(r, 'cpa') != null),
            tickformat: '$.2~f',
            showgrid: false,
            nticks: 3
        },
        yaxis: {
            range: [rows.length - .5, -.5],
            showticklabels: false,
            showgrid: false
        },
        annotations: rows.filter(i => metric(a[i], 'cpa') == null).map(i => ({
            x: 0,
            y: i,
            xref: 'x3',
            yref: 'y',
            text: 'N/A',
            showarrow: false,
            xanchor: 'left',
            xshift: 4
        }))
    });
    note(p, ('Cost metrics use matched cost-eligible populations. ' +
            'Undefined costs are omitted. ') +
        ('CTR and impression volumes use all selected ' +
        'impressions. All monetary values are USD. ') +
        ('Quadrant benchmarks use the overall selected CPM and ' +
        'CTR; associations are not causal. ') +
        'Butterfly chart sides use independent dollar scales. Each side is scaled ' +
        'to its own displayed cost values; tick positions do not imply equivalence.');
}

// ------------------------------------------------------------
// Page 4 — Inventory and Commercial Performance
// ------------------------------------------------------------
async function inventory(p) {
    const r = emptyCounts(sum(await group('inventory_placement')), ['imps', 'cost']);
    cards(p, 'Media Cost Efficiency', r, [['Impressions', 'imps'], ['Media Cost', 'costUSD'],
        ['CTR', 'ctr'], ['CPM', 'cpm']], '#2563EB', '#EFF6FF');
    if (!r.imps) { emptyNotice(p); return; }
    const g = grid(p), ex = el('div', g), controls = el('div', ex);
    ex.className = 'exchange-controlled-chart';
    const heading = (parent, title) => {
        const h = el('div', parent, title);
        h.className = 'chart-heading';
        h.style.fontWeight = '700';
        return h;
    };
    const clean = v => String(v).replace(/(?: \(\d+\))+$/, '');
    const subtitle = (title, text) => ({
        text: '<b>' + title + '</b><br>' +
        '<span style="font-size:12px;color:#64748B">' + text + '</span>',
        x: 0,
        xanchor: 'left',
        xref: 'container',
        font: { size: 14 }
    });
    ex.insertBefore(heading(ex, 'Impression Share by Exchange'), controls);
    controls.className = 'selector-row';
    const chart = el('div', ex);
    let adv = 'All', size = 'All';
    const detail = await group('inventory_placement', ['advertiser', 'exchange', 'slot_size']);
    function draw() {
        chart.querySelectorAll('.js-plotly-plot').forEach(d => Plotly.purge(d));
        chart.replaceChildren();
        const m = new Map();
        for (const x of detail.filter(r => (adv === 'All' || r.advertiser === adv) &&
            (size === 'All' || r.slot_size === size)))
            m.set(clean(x.exchange), (m.get(clean(x.exchange)) || 0) + x.imps);
        const labels = [...m.keys()].sort((a, b) => m.get(b) - m.get(a));
        const colors = {
            Tencent: '#F7B13C',
            Adx: '#818CF8',
            Tanx: '#36A59B'
        };
        plot(chart, '', [{
            type: 'pie',
            hole: .55,
            labels,
            values: labels.map(k => m.get(k)),
            sort: false,
            marker: { colors: labels.map(k => colors[k] || '#A78BFA') },
            textinfo: 'label+percent',
            textposition: 'inside',
            insidetextorientation: 'horizontal',
            textfont: { color: '#FFFFFF', size: 13 },
            domain: { x: [.20, .95] },
            hovertemplate: '%{label}<br>%{value:,.0f} impressions<extra></extra>'
        }], {
                height: 290,
                margin: {
                l: 5,
                r: 5,
                t: 10,
                b: 10
            },
                showlegend: true,
                legend: {
                orientation: 'v',
                x: 0,
                y: .5,
                yanchor: 'middle',
                font: { size: 11 }
            }
            });
    }
    select(controls, 'Advertiser', [['All', 'All advertisers'], ...new Set(detail.map(r =>
        r.advertiser))], adv, v => { adv = v; draw(); });
    select(controls, 'Slot Size', [['All', 'All slot sizes'], ...new Set(detail.map(r =>
        r.slot_size))], size, v => { size = v; draw(); });
    draw();
    const sizes = await group('inventory_placement', ['slot_size']);
    const topSizes = [...sizes].sort((a, b) => b.imps - a.imps).slice(0, 10);
    plot(g, 'Top 10 Slot Sizes by Impressions', [{
        type: 'treemap',
        labels: ['', ...topSizes.map(r => r.slot_size)],
        ids: ['root', ...topSizes.map((_, i) => 'slot_' + i)],
        parents: ['', ...topSizes.map(() => 'root')],
        branchvalues: 'total',
        values: [topSizes.reduce((s, r) => s + r.imps, 0), ...topSizes.map(r => r.imps)],
        root: { color: '#F5F3FF' },
        pathbar: { visible: false },
        texttemplate: ['', ...topSizes.map(() => '%{label}<br>%{value:,.0f}')],
        textfont: {size: 12},
        marker: { colors: ['#F5F3FF', ...topSizes.map((_, i) => i < 2 ? '#A78BFA' :
            i < 4 ? '#C4B5FD' : '#DDD6FE')], line: { color: '#FFFFFF', width: 1 } },
        hovertemplate: '%{label}<br>%{value:,.0f} impressions<extra></extra>'
    }], {
        height: 380, uniformtext: {minsize: 11, mode: 'hide'}, margin: {
            l: 5,
            r: 5,
            t: 45,
            b: 10
        } });
    const domains = await group('inventory_domain', ['domain']);
    const topCost = rows => rows.filter(q => metric(q, 'costUSD') != null &&
        metric(q, 'ctr') != null).sort((a, b) => metric(b, 'costUSD') -
        metric(a, 'costUSD')).slice(0, 5);
    const a = topCost(sizes), b = topCost(domains), ctr = metric(r, 'ctr');
    const ymax = Math.max(.0001, 1.25 * Math.max(0, ctr ?? 0,
        ...[...a, ...b].map(q => metric(q, 'ctr'))));
    quadrant(g, 'Media Cost vs. CTR — Top 5 Slot Sizes', a, 'slot_size', r, ymax);
    quadrant(g, 'Media Cost vs. CTR — Top 5 Domains', b, 'domain', r, ymax);
    // ------------------------------------------------------------
    // Compare slot shapes across device types
    // ------------------------------------------------------------
    const place = el('div', g);
    place.className = 'controlled-chart';
    const heatTitle = heading(place, 'CTR by Slot Shape and Device Type');
    const rows = await group('inventory_placement', ['slot_shape', 'device_type']);
    const slot = document.createElement('div');

    // Prepare the filtered device and shape matrix.
    const xs = [...new Set(rows.map(q => q.device_type))].sort();
    const ys = [...new Set(rows.map(q => q.slot_shape))].sort().reverse();
    const lookup = new Map(rows.map(q => [JSON.stringify([q.slot_shape, q.device_type]), q]));
    const matrix = ys.map(y => xs.map(x => lookup.get(JSON.stringify([y, x]))));
    const metricNames = {
        ctr: 'CTR',
        cpm: 'CPM',
        cpc: 'CPC'
    };

    // Redraw from the same aggregated rows when the metric changes.
    function drawHeat(k) {
        heatTitle.textContent = metricNames[k] + ' by Slot Shape and Device Type';
        slot.querySelectorAll('.js-plotly-plot').forEach(d => Plotly.purge(d));
        slot.replaceChildren();

        // Calculate rates from aggregated numerators and eligible denominators.
        const z = matrix.map(row => row.map(q => q ? metric(q, k) : null));
        const labels = z.map(row => row.map(v => v == null ? '' : fmt(v, k)));
        const hover = matrix.map(row => row.map(q => q ? [
            fmt(q.imps, 'count'), fmt(q.clicks, 'count'), fmt(metric(q, 'costUSD'), 'costUSD'),
            fmt(metric(q, 'ctr'), 'ctr'), fmt(metric(q, 'cpm'), 'cpm'),
            fmt(metric(q, 'cpc'), 'cpc')
        ] : []));

        // Keep the existing lavender scale and leave undefined cells blank.
        plot(slot, '', [{
            type: 'heatmap',
            x: xs,
            y: ys,
            z,
            colorscale: [[0, '#F5F0FF'], [1, '#A78BFA']],
            colorbar: {
                tickformat: k === 'ctr' ? '.2~%' : '$.4~f',
                thickness: 18,
                xpad: 8,
                outlinewidth: 0
            },
            text: labels,
            texttemplate: '%{text}',
            textfont: { size: 10 },
            hoverongaps: false,
            customdata: hover,
            hovertemplate: '%{y} · %{x}<br>Impressions: %{customdata[0]}' +
                '<br>Clicks: %{customdata[1]}<br>Media Spend: %{customdata[2]}' +
                '<br>CTR: %{customdata[3]}<br>CPM: %{customdata[4]}' +
                '<br>CPC: %{customdata[5]}<extra></extra>'
        }], {
                    height: 315,
                    margin: {
                l: 105,
                r: 55,
                t: 10,
                b: 65
            },
                    xaxis: {
                title: 'Device Type',
                showgrid: false,
                type: 'category',
                categoryorder: 'array',
                categoryarray: xs
            },
                    yaxis: {
                title: 'Slot Shape',
                showgrid: false,
                type: 'category',
                categoryorder: 'array',
                categoryarray: ys
            }
                });
    }

    // Default to CTR; the selector does not require another data request.
    select(place, 'Metric', Object.entries(metricNames), 'ctr', drawHeat);
    place.append(slot);
    drawHeat('ctr');
    note(place, 'Rates based on small impression or click counts may be unstable. ' +
        'Hover to inspect the underlying volumes. Blank cells indicate undefined metrics.');

    // Retain the existing slot-shape scatter chart.
    const shapes = (await group('inventory_placement', ['slot_shape'])).filter(q =>
        metric(q, 'ctr') != null);
    const cpms = shapes.map(q => metric(q, 'cpm'));
    const shapeSizeRef = Math.max(.000001, 2 * Math.max(0, ...cpms) / 35**2);
    const shapeLabels = shapes.map((q, i) => {
        const xmax = Math.max(1, ...shapes.map(r => r.imps)) * 1.40;
        const ymax = Math.max(.0001, 1.42 * Math.max(0, ctr ?? 0,
            ...shapes.map(r => metric(r, 'ctr'))));
        const x = q.imps / xmax, y = metric(q, 'ctr') / ymax;
        const right = x <= .60;
        const above = y <= .80;
        const radius = Math.max(5, Math.sqrt(Math.max(0, cpms[i] ?? 0) /
            (2 * shapeSizeRef)));
        const offset = Math.ceil(radius * .71 + 1);
        return { x: q.imps, y: metric(q, 'ctr'), xref: 'x', yref: 'y',
            text: q.slot_shape + '<br>CPM: ' + fmt(cpms[i], 'cpm'),
            showarrow: false, xanchor: right ? 'left' : 'right',
            yanchor: above ? 'bottom' : 'top',
            xshift: right ? offset : -offset, yshift: above ? offset : -offset,
            align: right ? 'left' : 'right', font: { size: 13 } };
    });
    plot(g, 'CTR vs. Impressions by Slot Shape', [{
        type: 'scatter',
        mode: 'markers',
        x: shapes.map(q => q.imps),
        y: shapes.map(q => metric(q, 'ctr')),
        text: shapes.map((q, i) => q.slot_shape + '<br>CPM: ' + fmt(cpms[i], 'cpm')),
        cliponaxis: false,
        marker: {
            color: '#36A59B',
            opacity: .8,
            size: cpms.map(v => Math.max(0,
            v ?? 0)),
            sizemode: 'area',
            sizemin: 5,
            sizeref: shapeSizeRef
        },
        hovertemplate: ('%{text}<br>Impressions: %{x:,.0f}<br>CTR: ' +
                       '%{y:.4%}<extra></extra>')
    }], {
                           title: subtitle(
                               'CTR vs. Impressions by Slot Shape', 'Bubble size represents CPM.'),
                           height: 350,
                           margin: {
            l: 85,
            r: 35,
            t: 95,
            b: 60
        },
                           xaxis: {
            title: 'Impressions',
            tickformat: '~s',
            range: [0,
            Math.max(1, ...shapes.map(q => q.imps)) * 1.40]
        },
                           yaxis: {
            title: { text: 'CTR', standoff: 18 },
            tickformat: '.2~%',
            ticks: 'outside',
            ticklen: 18,
            tickcolor: 'rgba(0,0,0,0)',
            automargin: true,
            range: [0,
                Math.max(.0001,
            1.42 * Math.max(0, ctr ?? 0, ...shapes.map(q => metric(q, 'ctr'))))]
        },
                           shapes: ctr == null ? [] : [{
            type: 'line',
            xref: 'paper',
            x0: 0,
            x1: 1,
            y0: ctr,
            y1: ctr,
            line: { dash: 'dot', color: '#64748B' }
        }],
                           annotations: [...shapeLabels, ...(ctr == null ? [] : [{
            xref: 'paper',
            x: 0,
            yref: 'y',
            y: ctr,
            x: .98,
            xanchor: 'right',
            yanchor: 'bottom',
            yshift: 4,
            showarrow: false,
            text: 'Overall CTR',
            font: { color: '#64748B' }
        }])]
                       });
    note(p, ('Shaded quadrants indicate relative media spend and ' +
            'engagement performance, ') +
        ('not cost efficiency or causality. CTR benchmarks ' +
        'reflect the selected data.'));
}

// ------------------------------------------------------------
// Page 5 — Targeting Performance: geography, devices and audiences
// ------------------------------------------------------------
async function targeting(p) {
    const r = emptyCounts(sum(await group('technology')), ['imps', 'clicks']);
    cards(p,
    'Engagement & Conversion', r, [['Impressions', 'imps'], ['Clicks', 'clicks'], ['CTR', 'ctr'],
    ['CVR', 'cvr']], '#0D9488', '#F0FDFA');
    if (!r.imps) { emptyNotice(p); return; }
    const g = grid(p);
    const targetPlot = (parent, title, traces, layout={}) => {
        const heading = layout.title || {text:'<b>'+title+'</b>',font:{size:14}};
        layout.title = heading;
        for (const key of ['xaxis','yaxis']) {
            if (!layout[key]) continue;
            const axis = layout[key];
            axis.ticks = 'outside'; axis.ticklen = 7; axis.tickcolor = '#D1D5DB';
            if (typeof axis.title === 'string') axis.title = {text:axis.title,standoff:22};
        }
        const trace = traces.find(q=>q.type==='scatter' && q.mode==='markers+text'
            && q.marker?.sizemode==='area');
        if (trace) trace.mode='markers';
        const d = plot(parent,title,traces,layout);
        if (trace) {
            const baseAnnotations = [...(layout.annotations || [])];
            let lastWidth = 0;
            const place = () => {
                if (!d.isConnected || !d._fullLayout || d.clientWidth===lastWidth) return;
                lastWidth=d.clientWidth;
                const ax=d._fullLayout.xaxis, ay=d._fullLayout.yaxis;
                const w=ax._length,h=ay._length;
                const px=trace.x.map(v=>ax.type==='log'?ax.l2p(Math.log10(v)):ax.d2p(v)),
                    py=trace.y.map(v=>ay.d2p(v));
                const ctx=document.createElement('canvas').getContext('2d');
                    ctx.font='12px Segoe UI, Arial';
                const points=[...d.querySelectorAll('.scatterlayer .point')];
                const radii=px.map((_,i)=>Math.max(5,(points[i]?.getBBox().width || 20)/2));
                const boxes=px.map((x,i)=>({
                    l:x-radii[i]-2,
                    r:x+radii[i]+2,
                    t:py[i]-radii[i]-2,
                    b:py[i]+radii[i]+2
                }));
                for (const a of baseAnnotations) if (String(a.text).startsWith('Overall CTR')) {
                    const y = ay.d2p(a.y);
                    boxes.push({
                        l:w-ctx.measureText(a.text).width-12,
                        r:w,
                        t:y-20,
                        b:y+2
                    }); }
                const overlap=(a,b)=>a.l<b.r && a.r>b.l && a.t<b.b && a.b>b.t;
                const annotations=[];
                const candidatesFor = (label,i) => {
                    const lines=label.split('<br>'),
                        bw=Math.max(...lines.map(v=>ctx.measureText(v).width))+6,
                        bh=lines.length*14+2;
                    const candidates=[];
                    for(let extra=0;extra<=72;extra+=4) {
                        for(const sign of [-1,1]) for(const shift of [0,-6,6,-12,12,-20,20,-32,32,
                            -48,48]) {
                            const dx=shift,dy=sign*(radii[i]+3+bh/2+extra);
                            const x=px[i]+dx,y=py[i]+dy,box={
                                l:x-bw/2,
                                r:x+bw/2,
                                t:y-bh/2,
                                b:y+bh/2
                            };
                            if(box.l<1||box.r>w-1||box.t<1||box.b>h-1||boxes.some(b=>overlap(box,
                                b))) continue;
                            candidates.push({
                                dx,
                                dy,
                                box,
                                score:extra*2+Math.abs(dx)*1.5+(sign===1?.1:0)
                            });
                        }
                    }
                    return candidates.sort((a,b)=>a.score-b.score);
                };
                const options=trace.text.map((label,i)=>candidatesFor(label,i));
                const order=options.map((_,i)=>i).sort((a,b)=>options[a].length-options[b].length);
                let bestCost=Infinity,bestPlan=[],visits=0;
                const search=(depth,plan,cost)=>{
                    if(++visits>60000||cost>=bestCost) return;
                    if(depth===order.length){bestCost=cost;bestPlan=plan.slice();return;}
                    const i=order[depth];
                    for(const q of options[i]) {
                        if(plan.some(v=>v.q&&overlap(v.q.box,q.box))) continue;
                        plan.push({i,q});search(depth+1,plan,cost+q.score);plan.pop();
                    }
                    plan.push({i,q:null});search(depth+1,plan,cost+1000);plan.pop();
                };
                search(0,[],0);
                for(const {i,q:best} of bestPlan) {
                    if(!best) continue;
                    const direct=Math.abs(best.dx)<=12 && best.score<24;
                    annotations.push({
                        x:ax.type==='log'?Math.log10(trace.x[i]):trace.x[i],
                        y:trace.y[i],
                        text:trace.text[i],
                        showarrow:!direct,
                        ...(direct?{xshift:best.dx,yshift:-best.dy}:{
                            ax:best.dx,
                            ay:best.dy,
                            axref:'pixel',
                            ayref:'pixel',
                            arrowhead:0,
                            arrowwidth:.6,
                            arrowcolor:'#94A3B8',
                            standoff:radii[i]
                        }),
                        xanchor:'center',
                        yanchor:'middle',
                        borderpad:0,
                        font:{size:12},
                        align:'center'
                    });
                }
                Plotly.relayout(d,{annotations:[...baseAnnotations,...annotations]});
            };
            const observer=new ResizeObserver(()=>{if(!d.isConnected){observer.disconnect();return;
                } requestAnimationFrame(place);});
            observer.observe(d); requestAnimationFrame(place);
        }
        return d;
    };
    const regions = (await group('geography', ['region'])).sort((a,b) => b.imps-a.imps).slice(0,10);
    targetPlot(g, 'Top 10 Regions by Impressions', [{
        type:'bar',
        orientation:'h',
        x:regions.map(r=>r.imps),
        y:regions.map(r=>r.region),
        marker:{color:'#65B4A7'},
        text:regions.map(r=>fmt(r.imps)),
        textposition:'outside',
        cliponaxis:false,
        hovertemplate:'%{y}<br>Impressions: %{x:,}<extra></extra>'
    }], {
            margin:{
            l:120,
            r:45,
            t:65,
            b:75
        },
            xaxis:{title:'Impressions',range:[0,Math.max(1,...regions.map(r=>r.imps))*1.25]},
            yaxis:{
            autorange:'reversed',
            categoryorder:'array',
            categoryarray:regions.map(r=>r.region)
        }
        });
    const city = (await group('geography', ['region','city'])).sort((a,b)=>b.imps-a.imps).slice(0,
        10);
    const cpm = city.map(q=>Math.max(0,metric(q,'cpm') ?? 0));
    const ctr = metric(r,'ctr');
    const cityRates = [...city.map(q=>metric(q,'ctr')),ctr].filter(v=>Number.isFinite(v));
    const cityLow = cityRates.length ? Math.min(...cityRates) : 0;
    const cityHigh = cityRates.length ? Math.max(...cityRates) : .001;
    const cityPad = Math.max((cityHigh-cityLow)*.28,cityHigh*.08,.00002);
    targetPlot(g,'CTR vs. Impressions — Top 10 Cities',[{
        type:'scatter',
        mode:'markers+text',
        x:city.map(q=>q.imps),
        y:city.map(q=>metric(q,'ctr')),
        text:city.map(q=>q.city.replace('Suzhou_Jiangsu','Suzhou (Jiangsu)')),
        textposition:city.map(q=>['Xian','Chengdu','Chongqing',
            'Guangzhou'].includes(q.city)?'bottom center':'top center'),
        textfont:{size:11},
        marker:{
            color:'#A78BFA',
            opacity:.8,
            size:cpm,
            sizemode:'area',
            sizeref:Math.max(1e-9,2*Math.max(0,...cpm)/24**2),
            sizemin:5,
            line:{color:'white',
                width:.5}
        },
        customdata:city.map(q=>[q.region,q.clicks,fmt(metric(q,'cpm'),'cpm')]),
        hovertemplate:('%{text} · %{customdata[0]}<br>Impressions: ' +
                      '%{x:,}<br>Clicks: %{customdata[1]:,}<br>CTR: ' +
                      '%{y:.4%}<br>CPM: %{customdata[2]}<extra></extra>')
    }],
            {
                title:{
            text:('<b>CTR vs. Impressions — Top 10 Cities</b><br><span ' +
                 'style="font-size:12px;color:#64748B">Bubble size ' +
                 'represents CPM.</span>'),
            x:0,
            font:{size:14}
        },
                margin:{
            l:85,
            r:45,
            t:85,
            b:75
        },
                xaxis:{title:'Impressions',range:[0,Math.max(1,...city.map(q=>q.imps))*1.10]},
                yaxis:{
                title:'CTR',
                tickformat:'.3~%',
                range:[Math.max(0,cityLow-cityPad),cityHigh+cityPad]
            },
                shapes:ctr==null?[]:[{
            type:'line',
            xref:'paper',
            x0:0,
            x1:1,
            y0:ctr,
            y1:ctr,
            line:{
            color:'#64748B',
            dash:'dot',
            width:1
        }
        }],
                annotations:ctr==null?[]:[{
            xref:'paper',
            x:.02,
            text:'Overall CTR: '+(ctr*100).toFixed(3)+'%',
            yref:'y', y:ctr,
            showarrow:false,
            yanchor:'bottom',
            xanchor:'left',
            yshift:4,
            font:{size:11,color:'#64748B'}
        }]
            });
    const deviceOrder = ['Desktop','Tablet','Mobile','Unknown','Other'];
    const deviceColors = {
        Desktop:'#73B5A7',
        Tablet:'#A78BFA',
        Mobile:'#6495ED',
        Unknown:'#EAB54D',
        Other:'#BF8194'
    };
    const devColor = d => deviceColors[d] || '#94A3B8';
    const devRank = d => deviceOrder.includes(d) ? deviceOrder.indexOf(d) : 99;
    let dev = (await group('technology',['device_type'])).filter(q=>q.imps>0)
        .sort((a,b)=>devRank(a.device_type)-devRank(b.device_type));
    const total = dev.reduce((v,q)=>v+q.imps,0), dominant = [...dev].sort((a,b)=>b.imps-a.imps)[0];
    targetPlot(g,'Impression Share by Device',[{
        type:'pie',
        hole:.55,
        sort:false,
        labels: dev.map(q => q.device_type + ' — ' +
            (q.imps === total ? '100' : (100*q.imps/total).toFixed(3)) + '%'),
        values:dev.map(q=>q.imps),
        marker:{colors:dev.map(q=>devColor(q.device_type))},
        text:dev.map(q=>q.imps/total>=.12?q.device_type+'<br>'+(100*q.imps/total).toFixed(1)+'%':
            ''),
        textinfo:'text',
        textposition:'inside',
        insidetextorientation:'horizontal',
        textfont:{color:'white',size:12},
        domain:{x:[.38,1]},
        hovertemplate:'%{label}<br>Impressions: %{value:,}<extra></extra>'
    }],{
        margin:{
            l:10,
            r:15,
            t:65,
            b:25
        },legend:{
            orientation:'v',
            x:0,
            y:.5,
            xanchor:'left',
            yanchor:'middle',
            font:{size:11}
        }});
    const browsers = (await group('technology',['browser_family'])).filter(q=>q.imps>0)
        .sort((a,b)=>b.imps-a.imps).slice(0,10);
    const ranked = browsers.filter(q=>metric(q,'cpm')!=null).sort((a,b)=>metric(b,'cpm')-metric(a,
        'cpm'));
    const bx=ranked.map(q=>metric(q,'cpm')), by=ranked.map(q=>q.browser_family);
    targetPlot(g,'CPM by Browser — Top 10 by Impressions',[
        {
            type:'scatter',
            mode:'lines',
            x:bx.flatMap(v=>[0,v,null]),
            y:by.flatMap(v=>[v,v,null]),
            line:{
            color:'#D9CDF9',width:4},
            hoverinfo:'skip',
            showlegend:false
        },
        {
            type:'scatter',
            mode:'markers+text',
            x:bx,
            y:by,
            marker:{color:'#A78BFA',size:10},
            text:bx.map(v=>'$'+v.toFixed(4)),
            textposition:'middle right',
            cliponaxis:false,
            showlegend:false,
            customdata:ranked.map(q=>q.imps),
            hovertemplate:('%{y}<br>CPM: $%{x:.4f}<br>Impressions: ' +
                          '%{customdata:,}<extra></extra>')
        }],
            {
                margin:{
            l:130,
            r:50,
            t:65,
            b:75
        },
                xaxis:{
            title:'CPM (USD)',
            tickformat:'$.3~f',
            range:[0,
            Math.max(.001,...bx)*1.3]
        },
                yaxis:{
            autorange:'reversed',
            categoryorder:'array',
            categoryarray:by
        }
            });
    // Compare browsers across device types using wider heatmap cells.
    const tech = await group('technology', ['device_type', 'browser_family']);
    const xs = [...new Set(tech.map(q => q.device_type))]
        .sort((a, b) => devRank(a) - devRank(b));
    const ys = browsers.map(q => q.browser_family).sort((a, b) => a.localeCompare(b));
    const lookup = new Map(tech.map(q => [
        JSON.stringify([q.device_type, q.browser_family]), metric(q, 'ctr')
    ]));
    const z = ys.map(b => xs.map(d => lookup.get(JSON.stringify([d, b])) ?? null));
    const labels = z.map(row => row.map(v => v == null ? '' : (100*v).toFixed(2)+'%'));
    const deviceHeat = targetPlot(g, 'CTR by Device & Browser', [{
        type: 'heatmap',
        x: xs,
        y: ys,
        z,
        zmin: 0,
        colorscale: [[0, '#F0FDFA'], [1, '#65B3A6']],
        text: labels,
        texttemplate: '%{text}',
        textfont: {size: 10},
        hoverongaps: false,
        colorbar: {
            tickformat: '.2~%',
            thickness: 12,
            outlinewidth: 0, xpad: 3, tickfont:{size:11}
        },
        hovertemplate: 'Browser: %{y}<br>Device: %{x}<br>CTR: %{z:.4%}<extra></extra>'
    }], {
        height: Math.max(420, ys.length * 34 + 140),
        margin: {
            l: 95,
            r: 35,
            t: 65,
            b: 75
        },
        xaxis: {
            title: {text:'Device', standoff: 10},
            showgrid: false,
            tickangle: -35, tickfont:{size:11}
        },
        yaxis: {
            title: 'Browser',
            showgrid: false,
            autorange: 'reversed'
        }
    });

    const client=(await group('technology',['client_type',
        'device_type'])).filter(q=>q.clicked>0);
    const zeroClient=client.filter(q=>!(q.conv>0));
    const positiveClient=client.filter(q=>q.conv>0);
    const sizes=positiveClient.map(q=>q.conv);
    targetPlot(g,'CVR vs. Clicked Impressions by Client & Device',[{
        type:'scatter', showlegend:false,
        mode:'markers+text',
        x:positiveClient.map(q=>q.clicked),
        y:positiveClient.map(q=>metric(q,'cvr')),
        text:positiveClient.map(q=>q.client_type+'<br>'+q.device_type),
        textposition:'top center',
        textfont:{size:11},
        marker:{
            color:positiveClient.map(q=>devColor(q.device_type)),
            opacity:.8,
            size:sizes,
            sizemode:'area',
            sizeref:Math.max(1e-9,2*Math.max(0,...sizes)/32**2),
            sizemin:5
        },
        customdata:sizes,
        hovertemplate:('%{text}<br>Clicked impressions: %{x:,}<br>CVR: ' +
                          '%{y:.2%}<br>Converted impressions: ' +
                          '%{customdata:,}<extra></extra>')
    }, {type:'scatter',mode:'markers',showlegend:false,
        x:zeroClient.map(q=>q.clicked),y:zeroClient.map(()=>0),
        text:zeroClient.map(q=>q.client_type+' / '+q.device_type),
        marker:{size:7,symbol:'circle-open',color:'#64748B'},
        hovertemplate: '%{text}<br>Clicked impressions: %{x:,}<br>CVR: 0%<br>' +
            'Converted impressions: 0<extra></extra>'
    }],
            {
                title:{
            text:('<b>CVR vs. Clicked Impressions by Client & ' +
                 'Device</b><br><span ' +
                 'style="font-size:12px;color:#64748B">Bubble size ' +
                 'represents converted impressions; hollow dots indicate zero conversions.</span>'),
            x:0,
            font:{size:14}
        },
                margin:{
            l:85,
            r:45,
            t:85,
            b:80
        },
                xaxis:{
            type:'log',
            title:'Clicked Impressions (log scale)',
            tickmode:'array',
            tickvals:[1,10,100,1000,10000], tickangle:0,
            ticktext:['1','10','100','1,000','10,000'],
            range:client.length?[Math.log10(Math.min(...client.map(q=>q.clicked)))-.25,
            Math.log10(Math.max(...client.map(q=>q.clicked)))+.25]:[0,1]
        },
                yaxis:{
            title:'CVR',
            tickformat:'.2~%',
            range:[-Math.max(.0001,...client.map(q=>metric(q,'cvr')||0))*.15,
                Math.max(.0001,...client.map(q=>metric(q,'cvr')||0))*1.35],
            ...(positiveClient.length ? {nticks:5} :
                {tickmode:'array',tickvals:[0],ticktext:['0%']})
        },
        annotations: client.length ? (positiveClient.length ? [] : [{
            xref:'paper', yref:'paper', x:.5, y:.65, showarrow:false,
            text:'No conversions for the selected filters.'}]) : [{
            xref:'paper',
            yref:'paper',
            x:.5,
            y:.5,
            showarrow:false,
            text:'No clicked impressions for the selected filters.',
            font:{size:13,
            color:'#64748B'}
        }]
            });
    note(p, ('Segments describe observed delivery, not targeting ' +
            'intent. CVR uses converted impressions divided by ' +
            'clicked impressions. Undefined rates are omitted; small ' +
            'segments may be volatile.'));
}

// ------------------------------------------------------------
// Position segments against performance benchmarks
// ------------------------------------------------------------
function quadrant(g, title, rows, dim, total, ymax) {
    const x = rows.map(r => metric(r, 'costUSD')), y = rows.map(r => metric(r, 'ctr'));
    const m = x.reduce((a, b) => a + b, 0) / Math.max(1, x.length), ctr = metric(total, 'ctr');
    const dx = Math.max(.01, (Math.max(m, ...x) - Math.min(m, ...x)) * .30);
    const xmin = Math.max(0, Math.min(m, ...x) - dx), xmax = Math.max(m, ...x) + dx;
    const rect = (x0, x1, y0, y1, fillcolor) => ({
        type: 'rect',
        x0,
        x1,
        y0,
        y1,
        fillcolor,
        line: { width: 0 },
        layer: 'below'
    });
    const line = (x0, x1, y0, y1) => ({
        type: 'line',
        x0,
        x1,
        y0,
        y1,
        line: { dash: 'dot', color: '#64748B' }
    });
    const valid = rows.length && ctr != null;
    // Place labels after Plotly has resolved the actual axis dimensions.
    const labels = rows.map(r => r[dim] + '<br>' + fmt(r.imps));
    const d = plot(g, title, [{
        type: 'scatter',
        mode: 'markers',
        x,
        y,
        text: labels,
        marker: {
            color: '#A78BFA',
            size: rows.map(r => r.imps),
            sizemode: 'area',
            sizeref: Math.max(1, 2 * Math.max(0, ...rows.map(r => r.imps)) / 35**2),
            sizemin: 5,
            opacity: .8
        },
        hovertemplate: ('%{text}<br>Media Cost: $%{x:,.2f}<br>CTR: ' +
                       '%{y:.4%}<extra></extra>')
    }], {
                           title: {
            text: '<b>' + title + '</b><br>' +
            ('<span style="font-size:12px;color:#64748B">Bubble size ' +
            'represents total impressions.</span>'),
            x: 0,
            xanchor: 'left',
            xref: 'container',
            font: { size: 14 }
        },
                           height: 360,
                           margin: {
            l: 65,
            r: 25,
            t: 75,
            b: 55
        },
                           xaxis: {
            title: 'Media Cost (USD)',
            tickformat: '$,.2~f',
            range: [xmin, xmax]
        },
                           yaxis: {
            title: 'CTR',
            tickformat: '.2~%',
            range: [0, ymax]
        },
                           shapes: valid ? [rect(xmin, m, ctr, ymax, '#D1FAE5'),
            rect(m, xmax, 0, ctr, '#FEE2E2'), line(m, m, 0, ymax),
            line(xmin, xmax, ctr, ctr)] : [],
                           annotations: valid ? [{
            x: m,
            y: ymax,
            text: 'Mean cost',
            xanchor: 'left',
            yanchor: 'top',
            showarrow: false,
            font: { color: '#64748B' }
        },
            {
                x: xmax,
                y: ctr,
                text: 'Overall CTR',
                xanchor: 'right',
                yanchor: 'top',
                showarrow: false,
                font: { color: '#64748B' }
            }] : []
                       });
    const benchmarks = valid ? [{
        x: m,
        y: ymax,
        text: 'Mean cost',
        xanchor: 'left',
        yanchor: 'top',
        showarrow: false,
        font: { color: '#64748B' }
    },
        {
            x: xmax,
            y: ctr,
            text: 'Overall CTR',
            xanchor: 'right',
            yanchor: 'top',
            showarrow: false,
            font: { color: '#64748B' }
        }] : [];

    // ------------------------------------------------------------
    // Position labels using rendered chart dimensions
    // ------------------------------------------------------------
    function placeLabels() {
        if (!d._fullLayout || !d.isConnected) return;
        const ax = d._fullLayout.xaxis, ay = d._fullLayout.yaxis;
        const w = ax._length, h = ay._length;
        const px = x.map(v => ax.l2p(v)), py = y.map(v => ay.l2p(v));
        const canvas = document.createElement('canvas').getContext('2d');
        canvas.font = '12px Segoe UI, Arial';
        const markers = [...d.querySelectorAll('.scatterlayer .point')];
        const radii = rows.map((r, i) => Math.max(5,
            (markers[i]?.getBBox().width || 35 * Math.sqrt(r.imps /
                Math.max(1, ...rows.map(q => q.imps)))) / 2));
        const boxes = px.map((v, i) => ({
            l: v-radii[i]-3,
            r: v+radii[i]+3,
            t: py[i]-radii[i]-3,
            b: py[i]+radii[i]+3
        }));
        const bx = ax.l2p(m), by = ay.l2p(ctr);
        if (valid) {
            boxes.push({
                l:bx,
                r:bx+canvas.measureText('Mean cost').width+8,
                t:0,
                b:17
            },
                {
                    l:w-canvas.measureText('Overall CTR').width-8,
                    r:w,
                    t:by,
                    b:by+17
                });
        }
        const overlap = (a,b) => Math.max(0,Math.min(a.r,b.r)-Math.max(a.l,b.l)) *
            Math.max(0,Math.min(a.b,b.b)-Math.max(a.t,b.t));
        const annotations = rows.map((r,i) => {
            const width = Math.max(...labels[i].split('<br>').map(t =>
                canvas.measureText(t).width)) + 12, height = 34;
            const gap = radii[i] + 2, candidates = [];
            const top = dim === 'domain' && /\b(525|41861)\b/.test(r[dim]) || i%2===0;
            for (let extra=0; extra<=Math.max(w,h); extra+=5) {
                for (const sign of top ? [-1,1] : [1,-1]) {
                    for (const shift of [0,-.5,.5,-1,1,-1.5,1.5,-2,2,-3,3]) {
                        const cx = px[i]+shift*(width/2+5),
                            cy = py[i]+sign*(gap+height/2+extra);
                        const box = {
                            l:cx-width/2,
                            r:cx+width/2,
                            t:cy-height/2,
                            b:cy+height/2
                        };
                        if (box.l<2 || box.r>w-2 || box.t<2 || box.b>h-2) continue;
                        const collision = boxes.reduce((v,b)=>v+overlap(box,b),0);
                        candidates.push({
                            cx,
                            cy,
                            box,
                            score:collision*1000+
                            Math.hypot(cx-px[i],cy-py[i])+Math.abs(shift)*3+
                            (sign===(top?-1:1)?0:4)
                        });
                    }
                }
            }
            const best = candidates.sort((a,b)=>a.score-b.score)[0];
            if (!best) return {
                x:x[i],
                y:y[i],
                text:labels[i],
                showarrow:false,
                yshift:gap
            };
            boxes.push(best.box);
            const dx=best.cx-px[i], dy=best.cy-py[i];
            return {
                x:x[i],
                y:y[i],
                text:labels[i],
                showarrow:Math.abs(dx)>8 ||
                Math.abs(dy)>gap+height/2+12,
                ax:dx,
                ay:dy,
                axref:'pixel',
                ayref:'pixel',
                xshift:0,
                yshift:0,
                arrowhead:0,
                arrowwidth:.7,
                arrowcolor:'#94A3B8',
                standoff:radii[i],
                font:{size:12},
                align:'center',
                ...(Math.abs(dx)<=8 && Math.abs(dy)<=gap+height/2+12 ?
                    {xshift:dx,yshift:-dy} : {})
            };
        });
        Plotly.relayout(d,{annotations:[...benchmarks,...annotations]});
    }
    // Wait for initial rendering; recalculate when the chart width changes.
    let lastWidth = 0;
    const observer = new ResizeObserver(() => {
        if (!d.isConnected) { observer.disconnect(); return; }
        if (!d._fullLayout || d.clientWidth === lastWidth) return;
        lastWidth = d.clientWidth;
        requestAnimationFrame(placeLabels);
    });
    observer.observe(d);
    requestAnimationFrame(() => {
        if (d._fullLayout && !lastWidth) { lastWidth = d.clientWidth; placeLabels(); }
    });
}

// ------------------------------------------------------------
// Calculate reach and frequency measures
// ------------------------------------------------------------
function reachMetric(r, k) { let cost = r.paying_price_sum == null ? null :
    r.paying_price_sum / C.divisor; return k === 'CTR' ? ratio(r.click_count, r.impression_count) :
    k === 'CVR' ? ratio(r.converted_impressions, r.clicked_impressions) : ratio(cost, k === 'CPC' ?
    r.cost_eligible_clicks : r.cost_eligible_converted_impressions); }

// ------------------------------------------------------------
// Build reach and frequency analysis using deduplicated User IDs
// ------------------------------------------------------------
async function reachBlock(p, a, compact = false) {
    p.replaceChildren();
    let r = (await raw('report_reach')).find(r => r.advertiser === a),
        all = await raw('report_frequency'), f = all.filter(r => r.advertiser === a);
    if (!r) {
        el('p', p, 'No observations');
        return;
    }
    panel(p, 'Audience Summary', [['Total Impressions', fmt(r.total_impressions),
        'All delivered impressions'],
        ['Distinct User IDs', fmt(r.distinct_user_ids), 'Deduplicated identified audience'],
            ['User ID Coverage',
        fmt(ratio(r.identified_impressions, r.total_impressions), 'coverage'),
        'Impressions with User ID'], ['Avg. Frequency',
        fmt(ratio(r.identified_impressions, r.distinct_user_ids)),
        'Impressions per User ID'], ['Max. Frequency',
        fmt(Math.max(...f.map(r => r.frequency))), 'Highest impressions per User ID']], '#0D9488',
            '#F0FDFA');
    let g = grid(p), e = (await raw('report_exposure')).filter(r => a === 'All' ?
        r.advertiser !== 'All' : r.advertiser === a);
    if (compact) {
        g.remove();
        note(p,
            ('User IDs are not necessarily unique individuals. ' +
            'All-advertiser reach is deduplicated.'));
        const controls = el('div', p);
        controls.className = 'selector-row';
        const opts = (await raw('report_reach')).map(r => [r.advertiser,
            r.advertiser === 'All' ? 'All advertisers' : cleanAdvertiser(r.advertiser)]);
        select(controls, 'Reach advertiser', opts, a, v => reachBlock(p, v, true));
        const charts = document.createElement('div');
        charts.className = 'charts';
        const buckets = Array.from({ length: 11 }, (_, i) => i + 1);
        const labels = buckets.map(b => b === 11 ? '11+' : String(b));
        const freq = buckets.map(b => sum(f.filter(r => Math.min(r.frequency, 11) === b)));
        const xaxis = title => ({
            title,
            type: 'category',
            categoryorder: 'array',
            categoryarray: labels,
            tickmode: 'array',
            tickvals: labels,
            ticktext: labels,
            range: [-.5,10.5],
            showgrid: false
        });
        const baseline = { zeroline: true, zerolinecolor: '#E5E7EB', zerolinewidth: 1 };
        plot(charts, 'Frequency Distribution', [{...bar(labels,
            freq.map(r => r.user_count ?? 0), 'User IDs', '#0D9488'),
            hovertemplate: 'Impressions per User ID: %{x}<br>' +
                'User IDs: %{y:,.0f}<extra></extra>'}], {
                height: 320,
                xaxis: xaxis('Impressions per User ID'),
                yaxis: { title: 'User IDs', ...baseline }
            });
        const target = el('div', charts);
        function draw(k) {
            target.querySelectorAll('.js-plotly-plot').forEach(d => Plotly.purge(d));
            target.replaceChildren();
            const rows = buckets.map(b => sum(e.filter(r => Math.min(r.exposure_number,
                11) === b)));
            const values = rows.map(r => r.impression_count > 0 ? reachMetric(r, k) : null);
            const peak = Math.max(1e-9, ...values.filter(v => v != null));
            plot(target, 'Performance by Exposure Number', [{ ...line(labels,
                values, k, '#0D9488'),
                cliponaxis: false,
                customdata: rows.map(r => [r.impression_count ?? 0, r.click_count ?? 0,
                    r.clicked_impressions ?? 0, r.converted_impressions ?? 0]),
                hovertemplate: 'Exposure Number: %{x}<br>' + k + ': %{y:' +
                    (['CTR', 'CVR'].includes(k) ? '.4~%' : '$.4~f') +
                    '}<br>Impressions: %{customdata[0]:,.0f}<br>Clicks: %{customdata[1]:,.0f}' +
                    '<br>Clicked impressions: %{customdata[2]:,.0f}' +
                    '<br>Converted impressions: %{customdata[3]:,.0f}<extra></extra>' }], {
                    height: 320,
                    xaxis: xaxis('Exposure Number'),
                    yaxis: {
                        title: k,
                        tickformat: ['CTR', 'CVR'].includes(k) ? '.2~%' : '$.4~f',
                        rangemode: 'tozero', ...baseline,
                        ...(values.includes(0) ? {range: [-peak*.06, peak*1.12]} : {})
                    }
                });
        }
        select(controls, 'Exposure KPI', ['CTR', 'CVR', 'CPC', 'CPA'], 'CTR', draw);
        p.append(charts);
        draw('CTR');
        note(p, ('Exposure is ranked within advertiser and User ID; All ' +
                'pools advertiser-level ') +
            ('exposures. Unknown IDs and reconstructed impressions ' +
            'are excluded. Performance metrics at higher exposure numbers may be ' +
            'volatile due to smaller eligible populations.'));
        return;
    }
    const bands = ['1','2','3','4–5','6–10','11–20','21–50','51+'];
    const band = n => n <= 3 ? String(n) : n <= 5 ? '4–5' : n <= 10 ? '6–10' : n <= 20 ? '11–20' :
        n <= 50 ? '21–50' : '51+';
    const rows = bands.map(b => sum(f.filter(r => band(r.frequency) === b)));
    const cat = labels => ({
        type:'category',
        categoryorder:'array',
        categoryarray:labels,
        tickmode:'array',
        tickvals:labels,
        title:'Total Exposure Frequency'
    });
    const legend = {
        orientation:'h',
        x:0,
        y:1.13,
        xanchor:'left',
        font:{size:11}
    };
    const cumulative = k => { const total=rows.reduce((s,r)=>s+(r[k]||0),0); let v=0;
        return rows.map(r=>ratio(v+=(r[k]||0),total)); };
    const labels=['1','2','3','4–5','6–10','11+'];
    const q=labels.map((b,i)=>i===5?sum(rows.slice(5)):rows[i]);
    plot(g,'Audience Exposure Concentration',['user_count','impression_count','paying_price_sum',
        'cost_eligible_converted_impressions'].map((k,j)=>{
        const total=q.reduce((a,r)=>a+(r[k]||0),0), values=q.map(r=>ratio(r[k]||0,total));
        return {
            ...bar(labels,values,['Reach','Impressions','Media Cost','Eligible Conversions'][j],
            ['#8585F2','#73B3A5','#F0B232','#A78BFA'][j]),
            text:values.map(v=>v!=null&&v>=.01?(100*v).toFixed(1)+'%':''),
            textposition:'outside',
            cliponaxis:false,
            hovertemplate:'%{x}<br>%{y:.2%}<extra>%{fullData.name}</extra>'
        };
    }),{
        barmode:'group',
        title:{
        text:'<b>Audience Exposure Concentration</b>',
        x:0,
        y:0.99,
        yanchor:'top',
        font:{size:14}
    },
        legend:{
            ...legend,
            y:1.22,
            yanchor:'bottom'
        },
        margin:{
            l:75,
            r:30,
            t:95,
            b:65
        },
        yaxis:{
            range:[0,1.08],
            dtick:.2,
            tickformat:'.0~%',
            title:'Identified Population Share'
        },
        xaxis:cat(labels)
    },true);
    const middle=el('div',g); middle.className='charts wide reach-middle';
    const left=el('div',middle); left.className='reach-left';
    el('h4',left,'Audience Reach and Cumulative Frequency Distribution');
    plot(left,'',[
        {
            ...bar(bands,rows.map(r=>r.user_count>0?r.user_count:null)
                ,'Reached User IDs','#A5ADFA'),
            legend:'legend',
            showlegend:true
        },
        {
            ...line(bands,cumulative('paying_price_sum'),'Cumulative Media Cost','#499E91'),
            yaxis:'y2',
            legend:'legend'
        },
        {
            ...line(bands,cumulative('impression_count'),'Cumulative Impressions','#D99B30'),
            line:{
            color:'#D99B30',dash:'dot'},
            yaxis:'y2',
            legend:'legend'
        }
    ],{
        height:415,
        showlegend:true,
        legend:{ orientation:'h', x:0, xanchor:'left', y:1.04,
            yanchor:'bottom', font:{size:10} },
        margin:{
            l:70,
            r:70,
            t:105,
            b:65
        },
        xaxis:cat(bands),
        yaxis:{
            type:'log',
            title:'User IDs (Log Scale)',
            tickmode:'array',
            tickvals:[1,10,100,1000,10000,100000,1000000,10000000],
            ticktext:['1','10','100','1,000',
        '10k','100k','1M','10M']
        },
        yaxis2:{
            overlaying:'y',
            side:'right',
            range:[0,1],
            dtick:.25,
            tickformat:'.0~%',
            title:'Cumulative Share',
            showgrid:false
        }
    });
    const detail=all.filter(r=>r.advertiser!=='All'&&(a==='All'||r.advertiser===a));
    const short=v=>String(v).replace(/(?: \(\d+\))+$/,'');
    const names=[...new Set(detail.map(r=>r.advertiser))].sort((a,
        b)=>short(a).localeCompare(short(b)));
    const display = names.map(n => short(n).replace(' e-commerce', '<br>e-commerce')),
        w = el('div',middle);
    el('h4',w,'Advertiser Frequency Efficiency Matrix');
    let t;

    // ------------------------------------------------------------
    // Build the reach and frequency matrix
    // ------------------------------------------------------------
    function matrix(k){
        if(!t)return;
        t.querySelectorAll('.js-plotly-plot').forEach(d=>Plotly.purge(d));t.replaceChildren();
        const z=names.map(n=>bands.map(b=>reachMetric(
            sum(detail.filter(r=>r.advertiser===n&&band(r.frequency)===b)),
            k)));
        const format = v => v == null ? '—' : k === 'CTR' ?
            (100 * v).toFixed(3) + '%' : '$' + v.toFixed(3);
        plot(t,'',[{
            type:'heatmap',
            x:bands,
            y:display,
            z,
            text:z.map(row=>row.map(v=>v==null?'':format(v))),
            texttemplate:'%{text}',
            textfont:{
            size:10},
            xgap:2,
            ygap:2,
            hoverongaps:false,
            colorscale:k==='CTR'?[[0,'#C98487'],[.5,
            '#F5F5F5'],[1,'#73B199']]:[[0,'#73B199'],[.5,'#F5F5F5'],[1,'#C98487']],
            colorbar:{
                title:{
            text:k,side:'top'},
                tickformat:k==='CTR'?'.2~%':'$.2~f',
                thickness:12
            },
            customdata: names.map(n => bands.map(() => short(n))),
            hovertemplate:'Advertiser: %{customdata}<br>Frequency: %{x}<br>' +
                k + ': %{text}<extra></extra>'
        }],{
                height:340,
                margin:{
                l:95,
                r:55,
                t:12,
                b:65
            },
                xaxis:{
                ...cat(bands),
                showgrid:false,
                ticks:'',
                tickfont:{size:11}
            },
                yaxis:{
                type:'category',
                categoryorder:'array',
                categoryarray:display,
                autorange:'reversed',
                showgrid:false,
                ticks:'',
                tickfont:{size:11}
            },
                annotations:z.flatMap((row,
            i)=>row.flatMap((v,j)=>v==null?[{
                x:bands[j],
                y:display[i],
                text:'—',
                showarrow:false,
                font:{
            size:11,color:'#64748B'}
            }]:[]))
            });
    }
    select(w,'Efficiency metric',['CTR','CPC','CPA'],'CPC',matrix);t=el('div',w);matrix('CPC');
    for(const k of ['CTR','CPC']){
        const traces=[true,false].map(single=>{
            const cohorts=names.map(n=>
                sum(detail.filter(r=>r.advertiser===n&&(r.frequency===1)===single)));
            const x=cohorts.map(r=>reachMetric(r,k));return {
                type:'bar',
                orientation:'h',
                width: display.length === 1 ? .20 : .36,
                y:display,
                x,
                name:single?'Single Exposure':'Repeat Exposure',
                marker:{
            color:single?'#8585F2':'#499E91'},
                text:x.map(v=>v==null?'':k==='CTR'?(100*v).toFixed(4)+'%':'$'+v.toFixed(4)),
                textposition:'outside',
                cliponaxis:false,
                customdata:cohorts.map(r=>[r.user_count??0,
            r.impression_count??0]),
                hovertemplate:'<b>%{y}</b><br>'
                    + (single?'Single Exposure':'Repeat Exposure')+'<br>'+k+
                (': %{text}<br>User IDs: ' +
                                '%{customdata[0]:,.0f}<br>Impressions: ' +
                                '%{customdata[1]:,.0f}<extra></extra>')
            };
            });
        const max=Math.max(.000001,...traces.flatMap(t=>t.x).filter(v=>v!=null));
        plot(g,'Single vs. Repeat Exposure — '+k,traces,{
            barmode:'group',
            height:370,
            title:{
            text:'<b>Single vs. Repeat Exposure — '+k+'</b>',
            x:0,
            y:0.99,
            yanchor:'top',
            font:{
            size:14}
        },
            legend:{
                ...legend,
                y:1.12,
                yanchor:'bottom',
                traceorder:'normal'
            },
            margin:{
                l:155,
                r:55,
                t:72,
                b:65
            },
            xaxis:{
                title:k==='CTR'?'CTR':'CPC (USD)',
                tickformat:k==='CTR'?'.3~%':'$.3~f',
                range:[0,max*1.35],
                nticks:4
            },
            yaxis:{
                type:'category',
                categoryorder:'array',
                categoryarray:display,
                autorange:'reversed',
                ticks:'outside', ticklen:8, tickcolor:'rgba(0,0,0,0)'
            }
        });
    }
    note(p,('User IDs are not necessarily individuals. ' +
           'All-advertiser reach is deduplicated. Single and repeat ' +
           'cohorts use total frequency within each advertiser. CPC ' +
           'uses cost-eligible clicks. Undefined rates are omitted. ' +
           'Associations are not causal.'));
}

// ------------------------------------------------------------
// Page 6 — Reach and Frequency
// ------------------------------------------------------------
async function reachPage(p) { await reachBlock(p, account); }

// ------------------------------------------------------------
// Compare retained historical outcomes and costs with the eligible baseline
// ------------------------------------------------------------
function scenario(ret, base) { return {
    savings: base.paying_price_sum > 0 ?
    1 - (ret.paying_price_sum ?? 0) / base.paying_price_sum : null,
    usd:
    base.paying_price_sum == null ? null :
    (base.paying_price_sum - (ret.paying_price_sum ?? 0)) / C.divisor,
    Clicks:
    ratio(ret.click_count ?? 0, base.click_count),
    Conversions:
    ratio(ret.converted_impressions ?? 0, base.converted_impressions),
    Impressions:
    ratio(ret.impression_count ?? 0, base.impression_count)
}; }
let optOutcome='Clicks', optMode='Bid Price Optimization';
const optSelections = {}; let optMinSave=5, optMinRet=93;

// ------------------------------------------------------------
// Page 7 — Optimization Simulator: three historical scenarios
// ------------------------------------------------------------
async function optimization(p) {
    const modes = ['Bid Price Optimization', 'Ad Exposure Optimization', 'Inventory Optimization'];
    const source = {};
    for (const key of ['report_exposure', 'report_bid_scenario', 'report_inventory_scenario'])
        source[key] = await raw(key);
    const scoped = (key, adv) => { const rows = source[key];
        const exact = rows.filter(r => r.advertiser === adv);
        return adv === 'All' && !exact.length ? rows.filter(r => r.advertiser !== 'All') : exact; };
    const names = ['', 'Domain', 'Placement', 'Domain + Placement', 'Creative', 'Domain + Creative',
        'Placement + Creative', 'All three'];
    const pct = v => fmt(v, 'retention'), usd = v => fmt(v, 'costUSD');
    const purple = '#8585F2', teal = '#499E91';
    const tabs = el('div', p);
    tabs.style.cssText = ('display:flex;gap:16px;border-bottom:1px solid ' +
                         '#ddd;margin-bottom:16px');
    const content = el('div', p);
    const clear = host => { host.querySelectorAll('.js-plotly-plot').forEach(d => Plotly.purge(d));
        host.replaceChildren(); };

    // ------------------------------------------------------------
    // Calculate scenario totals for the selected advertiser and optimization method
    // ------------------------------------------------------------
    function calculate(mode, adv) {
        const key = mode === modes[0] ? 'report_bid_scenario' : mode === modes[1] ?
            'report_exposure' : 'report_inventory_scenario';
        const rows = scoped(key, adv);
        const levels = mode === modes[0] ?
            [...new Set(rows.map(r => r.reduction_pct).filter(v => v >= 0))].sort((a,
            b) => a - b) : mode === modes[1] ? Array.from({ length: 10 }, (_, i) => i + 1) : [1, 2,
            3, 4, 5, 6, 7];
        const base = mode === modes[0] ? sum(rows.filter(r => r.reduction_pct === 0)) : sum(rows);
        const results = levels.map(v => scenario(sum(rows.filter(r => mode === modes[0] ?
            r.reduction_pct === v : mode === modes[1] ? r.exposure_number <= v :
            (r.membership_code & v) === 0)),
            base));
        return {
            rows,
            levels,
            base,
            results
        };
    }

    // ------------------------------------------------------------
    // Build controls and content for the active optimization tab
    // ------------------------------------------------------------
    function renderMode() {
        clear(content);
        [...tabs.children].forEach((b, i) => {
            b.style.color = modes[i] === optMode ? '#6366F1' : '#1F2937';
            b.style.borderBottom = modes[i] === optMode ? '2px solid #6366F1' :
                '2px solid transparent';
            });
        const mode = optMode, objective = optOutcome, inv = mode === modes[2],
            bid = mode === modes[0];
        const { rows, levels, base, results } = calculate(mode, account);
        if (!levels.length) {
            note(content, 'No scenarios available.');
            return;
        }
        const details = el('details', content);
        details.style.cssText = ('border:1px solid ' +
                                '#ddd;padding:10px;border-radius:6px;margin-bottom:14px');
        el('summary', details, 'How to interpret this analysis');
        el('p', details,
            bid ? ('Choose how much to lower the original bid. An ' +
                  'impression is kept only if its historical paying price ' +
                  'is covered by the new bid. We keep its original cost, ' +
                  'not a discounted cost. Savings are the costs of ' +
                  'impressions that would no longer qualify. All KPIs ' +
                  'compare with the 0% reduction scenario, so savings ' +
                  'start at zero. Historical wins whose paying price ' +
                  'already exceeds the original bid are excluded from that ' +
                  'baseline. This is a historical price test, not a ' +
                  'forecast of auction wins.') : inv ?
                      ('Choose which inventory review candidates to exclude: ' +
                                'domains, placements or creatives. We remove their ' +
                                'historical impressions and costs. Retention shows the ' +
                                'share of original clicks or conversions that remains. ' +
                                'If an impression belongs to more than one category, its ' +
                                'cost is counted only once. These candidates need ' +
                                'further validation before exclusion.') :
                                    ('Choose the maximum number of impressions to keep for ' +
                                'each advertiser and User ID. We remove later ' +
                                'impressions and their historical costs and outcomes. ' +
                                'The matrix lets you choose the minimum savings and the ' +
                                'minimum share of clicks or conversions to keep. Green ' +
                                'means both targets are met, including outcomes with ' +
                                'valid cost data, at least one cent is saved, and the ' +
                                'share of cost-eligible outcomes kept exceeds the share ' +
                                'of cost kept. The border marks the qualifying option ' +
                                'with the largest savings. Results are historical.'));
        const control = el('div', content);
        control.className = 'control';
        const slot = el('div', content);
        const chartLayout = { legend: {
            orientation: 'h',
            x: 0,
            y: 1.13,
            xanchor: 'left'
        },
            margin: {
                l: 75,
                r: 75,
                t: 65,
                b: 65
            } };
        function draw(v) {
            optSelections[mode] = Number(v);
            clear(slot);
            const i = levels.indexOf(Number(v)), r = results[i];
            if (!r)
                return;
            panel(slot, 'Optimization Scenario', [['Media Cost Saved', pct(r.savings)],
                ['Potential Savings', usd(r.usd)], [objective + ' Retained', pct(r[objective])],
                ['Impressions Retained', pct(r.Impressions)]], '#0D9488', '#F0FDFA');
            if (!inv) {
                plot(slot,
                    bid ? 'Bid Price Reduction — Historical Retention' :
                        'Ad Exposure Saturation Explorer',
                    [line(levels, results.map(r => r[objective]), objective + ' Retained', purple),
                    { ...line(levels, results.map(r => r.savings), 'Media Cost Saved', teal),
                    yaxis: 'y2' }], {
                        ...chartLayout,
                        xaxis: {
                        title: bid ? 'Bid Reduction (%)' : 'Impression Stopping Threshold',
                        tickmode: 'array',
                        tickvals: levels
                    },
                        yaxis: { title: objective + ' Retained',
                    tickformat: '.1~%' },
                        yaxis2: {
                        title: 'Media Cost Saved',
                        overlaying: 'y',
                        side: 'right',
                        tickformat: bid ? '.0~%' : '.1~%',
                        showgrid: false,
                        ...(bid ? {
                        tickmode: 'linear',
                        tick0: 0,
                        dtick: Math.max(.1, Math.ceil(Math.max(0,
                    ...results.map(q => q.savings ?? 0)) / .5) * .1),
                        range: [Math.min(0,
                    ...results.map(q => q.savings ?? 0)), Math.max(.1, Math.ceil(Math.max(0,
                    ...results.map(q => q.savings ?? 0)) / .1) * .1)]
                    } : (() => {
                    const max = Math.max(0, ...results.map(q => q.savings ?? 0));
                    const step = [.001, .002, .005, .01, .02, .05, .1, .2, .5,
                    1].find(t => max <= 5 * t) ?? 1; return {
                        tickmode: 'linear',
                        tick0: 0,
                        dtick: step,
                        range: [0, Math.max(step, Math.ceil(max / step) * step)]
                    };
                    })())
                    },
                        shapes: [{
                        type: 'line',
                        x0: v,
                        x1: v,
                        y0: 0,
                        y1: 1,
                        yref: 'paper',
                        line: { dash: 'dot', color: '#64748B' }
                    }]
                    });
                note(slot,
                    'Retention and savings use independently scaled Y-axes. ' +
                    'The intersection of the lines does not indicate an optimal ' +
                    (bid ? 'bid reduction.' : 'stopping threshold.'));
                if (bid) {
                    const baselineRows = rows.filter(r => r.reduction_pct < 0);
                    if (baselineRows.length) {
                        const adj = scenario(base, sum(baselineRows));
                        note(slot,
                            'Historical baseline adjustment: ' + pct(adj.savings) + ' (' +
                                usd(adj.usd) + '). Excluded from incremental savings above.');
                    }
                    el('h3', slot, 'How a lower bid changes impression eligibility');
                    note(slot,
                        ('Illustrative example: $0.50 CPM is an assumed original bid, ' +
                        'not a dataset average or recommended bid. The reduced bid ' +
                        'equals $0.50 multiplied by one minus the selected reduction. ' +
                        'Historical paying prices stay unchanged.'));
                    const prices = [.15, .25, .35, .42, .48], reduced = .5 * (1 - v / 100);
                    plot(slot, 'Illustrative Bid Eligibility', [{
                        type: 'bar',
                        orientation: 'h',
                        x: prices,
                        y: prices.map((_, j) => 'Impression ' + (j + 1)),
                        marker: {
                        color: prices.map(x => x <= reduced ? teal : '#C98487') },
                        text: prices.map(x => '$' + x.toFixed(2)),
                        textposition: 'outside'
                    }], {
                            height: 300,
                            margin: {
                            l: 75,
                            r: 55,
                            t: 48,
                            b: 78
                        },
                            xaxis: {
                            title: 'CPM (USD)',
                            range: [0, .62],
                            tickformat: '$.2~f'
                        },
                            shapes: (v === 0 ? [.5] : [.5, reduced]).map((x, j) => ({
                            type: 'line',
                            x0: x,
                            x1: x,
                            y0: 0,
                            y1: 1,
                            yref: 'paper',
                            line: { color: j ? purple : '#475569',
                        dash: j ? 'dash' : 'dot' }
                        })),
                            annotations: [{
                            x: .5,
                            y: 1,
                            yref: 'paper',
                            text: v === 0 ? 'Original = Reduced bid' : 'Original bid',
                            showarrow: false,
                            xanchor: 'right',
                            yanchor: 'bottom',
                            xshift: -4
                        }, ...(v === 0 ? [] : [{
                            x: reduced,
                            y: 0,
                            yref: 'paper',
                            text: 'Reduced bid',
                            showarrow: false,
                            xanchor: 'left',
                            yanchor: 'bottom',
                            xshift: 5,
                            yshift: 4,
                            bgcolor: 'rgba(255,255,255,0.85)'
                        }])]
                        });
                    note(slot,
                        ('Green: retained at historical price. Red: excluded. No ' +
                        'discount is applied to retained wins.'));
                }
                else {
                    const box = el('section', slot);
                    box.style.cssText = 'background:#F4F5F9;padding:14px;border-radius:6px';
                    el('h4', box,
                        'Ad Exposure Saturation — Qualifying Stopping Thresholds'
                            ).style.margin = '8px 0 6px';
                    const controls = grid(box), matrix = el('div', box);
                    let minSave = optMinSave, minRet = optMinRet;

                    // ------------------------------------------------------------
                    // Reevaluate threshold qualification when either minimum target changes
                    // ------------------------------------------------------------
                    function redraw() { clear(matrix); const advertisers = ['All',
                        ...new Set(source.report_exposure.map(r => r.advertiser)
                            .filter(a => a !== 'All'))].sort((a,
                        b) => a === 'All' ? -1 : b === 'All' ? 1 :
                            cleanAdvertiser(a).localeCompare(cleanAdvertiser(b)));
                        const yy = advertisers.map(a => a === 'All' ? 'Overall' :
                            cleanAdvertiser(a));
                        const eligibleKey = objective === 'Clicks' ? 'cost_eligible_clicks' :
                            'cost_eligible_converted_impressions';
                        const rr = advertisers.map(a => { const calc = calculate(mode, a);
                        return calc.results.map((q, k) => {
                        const retained = sum(
                            calc.rows.filter(r => r.exposure_number <= calc.levels[k]));
                        return { ...q,
                        eligibleRetention: calc.base[eligibleKey] > 0 ?
                            (retained[eligibleKey] ?? 0) / calc.base[eligibleKey] : null };
                        }); }); const classify = (q, save, ret) => { if (![q.savings, q.usd,
                        q[objective], q.eligibleRetention].every(Number.isFinite))
                        return 0; if (q[objective] < ret / 100 || q.eligibleRetention < ret / 100)
                        return 1; if (q.savings < save / 100 || q.usd < .01)
                        return 2; if (q.eligibleRetention <= 1 - q.savings)
                        return 3; return 4; }; const z = rr.map(row => row.map(q => classify(q,
                            minSave, minRet))); for (const row of rr)
                        for (const q of row) {
                            for (const save of [.5, 1, 2, 3, 5, 7, 10]) {
                                let previous = true;
                                for (const ret of [90, 93, 95, 97, 99, 99.5, 100]) {
                                    const qualifies = classify(q, save, ret) === 4;
                                    if (qualifies && !previous)
                                        throw new Error('Non-monotonic outcome qualification');
                                    previous = qualifies;
                                }
                            }
                            for (const ret of [90, 93, 95, 97, 99, 99.5, 100]) {
                                let previous = true;
                                for (const save of [.5, 1, 2, 3, 5, 7, 10]) {
                                    const qualifies = classify(q, save, ret) === 4;
                                    if (qualifies && !previous)
                                        throw new Error('Non-monotonic savings qualification');
                                    previous = qualifies;
                                }
                            }
                        } const colors = ['#F8FAFC', '#E9C7C4', '#E5E7EB', '#EAE0C4', '#B5D6C1'];
                            const reasons = ['Unavailable', 'Insufficient outcome retention',
                            'Insufficient savings', 'No efficiency advantage', 'Qualifies'];
                            const colorscale = colors.flatMap((color, i) => [[i / 5, color],
                            [(i + 1) / 5, color]]); const shapes = []; rr.forEach((row, j) => {
                            let best = -1; row.forEach((q, k) => {
                            if (z[j][k] === 4 && (best < 0 || q.usd > row[best].usd))
                        best = k; }); if (best >= 0)
                        // Inset the outline within the threshold cell centered at best + 1.
                        // Half-width .47 and half-height .44 leave visible cell margins.
                        shapes.push({
                            type: 'rect',
                            x0: best + .53,
                            x1: best + 1.47,
                            y0: j - .44,
                            y1: j + .44,
                            line: { color: '#397B60', width: 3 }
                        }); }); plot(matrix,
                            '', [{
                                type: 'heatmap',
                                x: levels,
                                y: yy,
                                z,
                                zmin: -.5,
                                zmax: 4.5,
                                zauto: false,
                                colorscale,
                                showscale: false,
                                xgap: 2,
                                ygap: 2,
                                text: rr.map((row, j) => row.map((q,
                            k) => z[j][k] === 0 ? '—' : '<b>' + pct(q.savings) + '</b><br>' +
                                pct(q[objective]))),
                                customdata: z.map(row => row.map(code => reasons[code])),
                                hovertemplate: ('%{y}<br>Threshold: ' +
                                '%{x}<br>%{text}<br>%{customdata}<extra></extra>'),
                                texttemplate: '%{text}',
                                textfont: { size: 13 },
                                hoverongaps: false
                            }],
                            {
                                height: 360,
                                margin: {
                                l: 155,
                                r: 15,
                                t: 10,
                                b: 60
                            },
                                xaxis: {
                                title: 'Impression Stopping Threshold',
                                tickmode: 'array',
                                tickvals: levels
                            },
                                yaxis: { autorange: 'reversed' },
                                shapes
                            }); }
                    select(controls, 'Minimum media cost savings (%)', ['0.5', '1', '2', '3', '5',
                        '7', '10'], String(optMinSave), v => { optMinSave = minSave = +v; redraw();
                        });
                    select(controls, 'Minimum outcome retention (%)', ['90', '93', '95', '97', '99',
                        '99.5', '100'], String(optMinRet), v => { optMinRet = minRet = +v; redraw();
                        });
                    redraw();
                    // Explain matrix colors and the best qualifying threshold.
                    const legend = el('div', box);
                    legend.style.cssText = 'display:flex;flex-wrap:wrap;gap:8px 18px;' +
                        'align-items:center;font-size:12px;margin:8px 0;';
                    const entries = [
                        ['#B5D6C1', 'Qualifies'],
                        ['#E9C7C4', 'Insufficient retention'],
                        ['#E5E7EB', 'Insufficient savings'],
                        ['#EAE0C4', 'No efficiency advantage'],
                        ['#F8FAFC', 'Unavailable'],
                        ['#B5D6C1', 'Highest qualifying savings', true]
                    ];
                    entries.forEach(([color, label, best]) => {
                        const item = el('span', legend);
                        item.style.cssText = 'display:inline-flex;align-items:center;gap:6px;';
                        const swatch = el('span', item);
                        swatch.style.cssText = 'width:14px;height:14px;box-sizing:border-box;' +
                            'background:' + color + ';border:' +
                            (best ? '3px solid #397B60' : '1px solid #CBD5E1');
                        el('span', item, label);
                    });
                    note(box, 'Bold: media cost saved. Second line: outcomes retained.');
                }
            }
            else {
                const x = levels.map(k => names[k]);
                plot(slot, 'Inventory Exclusion — Cost and Outcome Retention', [['savings',
                    'Media Cost Saved', purple], [objective, objective + ' Retained',
                    teal]].map(([k, label, color]) => ({
                        ...bar(x, results.map(q => q[k]), label,
                    color),
                        marker: { color, opacity: levels.map(k => k === v ? 1 : .32) },
                        text: results.map(q => pct(q[k])),
                        textposition: 'outside',
                        cliponaxis: false
                    })), {
                        ...chartLayout,
                        height: 410,
                        margin: {
                    ...chartLayout.margin, b: 85 },
                        barmode: 'group',
                        yaxis: { range: [0, 1.18],
                    tickformat: '.0~%' },
                        xaxis: { type: 'category' }
                    });
                note(slot, 'Full-color bars identify the selected scenario: ' + names[v] + '.');
                el('h2', slot, 'Why investigate these inventory candidates?');
                el('p', slot,
                    ('Media buyers want to reduce spending that generates ' +
                    'relatively little engagement without losing valuable ' +
                    'campaign outcomes. The simulator tests historical ' +
                    'exclusion of selected high-spend, inefficient ' +
                    'inventory.'));
                el('h4', slot, 'How candidates were selected');
                el('p', slot,
                    ('Rank positive-spend inventory by media cost, including ' +
                    'ties at the cutoff. Flag candidates with both lower CTR ' +
                    'and higher CPC than the relevant benchmark, or zero ' +
                    'clicks on impressions with valid media costs.'));
                const table = el('table', slot);
                table.style.cssText = 'border-collapse:collapse;width:100%';
                for (const [j, row] of [['Inventory type', 'Screening population', 'Benchmark',
                    'Candidates', 'Reason for selection'], ['Domain (website)',
                    'Top 10 known domains by cost', 'Overall', '3',
                    'CTR below and CPC above overall benchmarks'], ['Placement (ad space)',
                    'Top 10 placements by cost', 'Overall', '6',
                    'CTR below and CPC above overall benchmarks'], ['Creative (ad asset)',
                    'Top 3 creatives by cost per advertiser', 'Advertiser', '4',
                    'CTR below and CPC above advertiser benchmarks']].entries()) {
                    const tr = el('tr', table);
                    row.forEach(t => { const td = el(j ? 'td' : 'th', tr, t);
                        td.style.cssText = 'border:1px solid #E5E7EB;padding:8px;text-align:left';
                        });
                }
                note(slot,
                    'Overall benchmarks use all advertisers; creative benchmarks use ' +
                    'the respective advertiser. CTR uses total impressions, while CPC ' +
                    'uses cost-eligible clicks.');
                note(slot,
                    ('These 13 historical candidates are fixed. CPA is not a ' +
                    'selection criterion. Advertiser filtering changes ' +
                    'evaluated impressions, not the candidate list.'));
                const overall = calculate(mode, 'All'), masks = [1, 2, 4], cats = ['Domains',
                    'Placements', 'Creatives'];
                const cost = masks.map(k => overall.results[k - 1].savings);
                const conv = masks.map(k => ratio(
                    sum(overall.rows.filter(q => (q.membership_code & k) !== 0))
                        .cost_eligible_converted_impressions,
                    overall.base.cost_eligible_converted_impressions));
                const horizontal = (label, values, color) => ({
                    type: 'bar',
                    orientation: 'h',
                    y: cats,
                    x: values,
                    name: label,
                    marker: { color },
                    text: values.map(pct),
                    textposition: 'outside',
                    cliponaxis: false
                });
                plot(slot, ('Candidate Cost vs Conversion Share — Overall Historical ' +
                           'Analysis'),
                    [horizontal('Media cost share', cost, purple),
                    horizontal('Cost-eligible conversion share', conv, teal)], {
                        ...chartLayout,
                        height: 245,
                        margin: { ...chartLayout.margin, b: 30 },
                        barmode: 'group',
                        xaxis: { tickformat: '.0~%', range: [0, .4] },
                        yaxis: {
                    autorange: 'reversed' }
                    });
                note(slot,
                    ('Fixed overall historical reference. Categories overlap. ' +
                    'Conversion share is supporting evidence, not a ' +
                    'selection criterion.'));
                el('h2', slot, 'What does the selected scenario mean?');
                el('p', slot,
                    'For ' + (account === 'All' ? 'Overall' : cleanAdvertiser(account)) +
                        ', excluding ' + names[v] + ' would have removed ' + pct(r.savings) +
                        ' of historical media cost (' + usd(r.usd) + ') and ' +
                        pct(r[objective] == null ? null : 1 - r[objective]) + ' of observed ' +
                        objective.toLowerCase() + '.');
                const retained = [r.savings == null ? null : 1 - r.savings, r[objective]];
                plot(slot, 'Selected Scenario — Retained vs Removed', [['Retained', retained, teal],
                    ['Removed', retained.map(q => q == null ? null : 1 - q), '#CBD5E1']].map(([name,
                    x, color]) => ({
                        type: 'bar',
                        orientation: 'h',
                        y: ['Media cost', objective],
                        x,
                        name,
                        marker: { color },
                        text: x.map(q => q != null && q >= .045 ? pct(q) : ''),
                        texttemplate: '%{text}',
                        textfont: {size: 11, color: name === 'Retained' ? '#FFFFFF' : '#334155'},
                        hovertemplate: '%{y}<br>' + name + ': %{x:.2%}<extra></extra>',
                        textposition: 'inside',
                        insidetextanchor: 'middle',
                        textangle: 0,
                        constraintext: 'inside'
                    })), {
                        ...chartLayout,
                        height: 215,
                        margin: {
                        l: 100,
                        r: 55,
                        t: 75,
                        b: 30
                    },
                        legend: {
                        orientation: 'h',
                        x: 0,
                        y: 1.04,
                        xanchor: 'left',
                        yanchor: 'bottom',
                        traceorder: 'normal'
                    },
                        barmode: 'stack',
                        xaxis: { range: [0, 1],
                    tickformat: '.0~%' },
                        yaxis: {
                        autorange: 'reversed',
                        ticks: 'outside',
                        ticklen: 5,
                        tickcolor: 'rgba(0,0,0,0)'
                    }
                    });
                // Interpret the selected scenario using unrounded retention shares.
                const [costKept, outcomeKept] = retained;
                let interpretation;
                if (costKept == null || outcomeKept == null) {
                    interpretation = 'Efficiency comparison unavailable for this scenario.';
                } else if (Math.abs(outcomeKept - costKept) < 1e-10) {
                    interpretation = 'Equal shares of outcomes and cost are retained.';
                } else if (outcomeKept > costKept) {
                    interpretation = 'A larger share of outcomes than cost is retained: ' +
                        'a potential efficiency gain.';
                } else {
                    interpretation = 'A smaller share of outcomes than cost is retained: ' +
                        'a potential efficiency loss.';
                }
                note(slot, interpretation + ' Validate cost-eligible outcome retention ' +
                    'and test before implementing exclusions.');
                el('h2', slot, 'Why savings cannot simply be added together');
                el('p', slot,
                    ('One impression can match multiple flagged categories. ' +
                    'Combined scenarios remove impressions matching any ' +
                    'selected category; the cost chart splits flagged ' +
                    'impressions into mutually exclusive groups.'));
                const g = grid(slot), left = el('div', g);
                el('h4', left, 'Overlapping Inventory Candidates');
                const diagram = el('div', left);
                diagram.innerHTML = ('<svg viewBox="0 0 340 270" ' +
                                'style="width:100%;height:270px"><circle cx="120" ' +
                                'cy="95" r="78" fill="#8585F2" fill-opacity=".23" ' +
                                'stroke="#8585F2"/><circle cx="220" cy="95" r="78" ' +
                                'fill="#499E91" fill-opacity=".23" ' +
                                'stroke="#499E91"/><circle cx="170" cy="175" r="78" ' +
                                'fill="#E5B42D" fill-opacity=".23" stroke="#D5A51E"/><g ' +
                                'text-anchor="middle" font-size="13" ' +
                                'fill="#334155"><text x="100" y="75">Domain</text><text ' +
                                'x="240" y="75">Placement</text><text x="170" ' +
                                'y="220">Creative</text><rect x="108" y="110" ' +
                                'width="124" height="35" fill="white"/><text x="170" ' +
                                'y="124">Shared impressions</text><text x="170" ' +
                                'y="139">Counted once</text></g></svg>');
                note(left,
                    ('Conceptual diagram: circle areas do not represent ' +
                    'actual inventory volumes.'));
                const groupNames = ['Domain only', 'Placement only', 'Domain & Placement only',
                    'Creative only', 'Domain & Creative only', 'Placement & Creative only',
                    'All three criteria'];
                const amounts = levels.map(k => (sum(rows.filter(q => q.membership_code === k))
                    .paying_price_sum ?? 0) / C.divisor);
                plot(g, 'Media Cost by Non-Overlapping Inventory Groups', [{
                    type: 'bar',
                    orientation: 'h',
                    x: amounts,
                    y: groupNames,
                    marker: { color: purple },
                    text: amounts.map(usd),
                    textposition: 'outside',
                    cliponaxis: false
                }], {
                        height: 330,
                        margin: {
                        l: 155,
                        r: 55,
                        t: 55,
                        b: 55
                    },
                        xaxis: {
                    title: 'Media Cost (USD)', tickformat: '$.2~f' },
                        yaxis: {
                    autorange: 'reversed' }
                    });
                note(slot,
                    ('Each bar represents an exact combination of flags. For ' +
                    'a combined scenario include each bar containing either ' +
                    'selected flag exactly once. Non-candidates are omitted.'));
            }
            note(slot,
                ('Historical estimates, not guaranteed savings. ' +
                'Approaches use different eligible baselines; savings ' +
                'must not be added across approaches.'));
        }
        const selected = levels.includes(optSelections[mode]) ? optSelections[mode] : levels[0];
        if (inv)
            select(control, 'Inventory exclusion', levels.map(v => [v, names[v]]), selected,
                v => draw(+v));
        else {
            el('label', control,
                bid ? 'Bid price reduction (%)' : 'Number of impressions served before stopping');
            const readout = el('div', control, String(selected));
            readout.style.color = '#6366F1';
            const slider = el('input', control);
            slider.type = 'range';
            slider.min = 0;
            slider.max = levels.length - 1;
            slider.step = 1;
            slider.value = levels.indexOf(selected);
            slider.style.cssText = 'width:100%;accent-color:#6366F1';
            slider.oninput = () => { const v = levels[+slider.value]; readout.textContent = v;
                draw(v); };
        }
        draw(selected);
    }
    for (const mode of modes) {
        const b = el('button', tabs, mode);
        b.style.cssText = 'background:white;border:0;padding:10px 0;cursor:pointer';
        b.onclick = () => { optMode = mode; renderMode(); };
    }
    renderMode();
}

// ------------------------------------------------------------
// Build the interactive multi-select filter interface
// ------------------------------------------------------------
function enhanceMulti(s) {
    const box = el('details', s.parentElement);
    box.className = 'multi';
    const head = el('summary', box);
    const options = el('div', box);
    options.className = 'multi-options';
    const search = el('input', options);
    search.placeholder = 'Search options';
    search.setAttribute('aria-label', 'Search options');
    const entries = [...s.options].map(o => {
        const label = el('label', options);
        const check = el('input', label);
        check.type = 'checkbox';
        check.checked = o.selected;
        el('span', label, o.textContent);
        check.onchange = () => { o.selected = check.checked; refresh(); };
        return {
            o,
            label,
            check
        };
    });

    // ------------------------------------------------------------
    // Refresh multi-select labels and selections
    // ------------------------------------------------------------
    function refresh() {
        head.replaceChildren();
        const selected = entries.filter(e => e.o.selected);
        if (!selected.length) head.textContent = 'All ▾';
        for (const e of selected) {
            const tag = el('button', head);
            el('span', tag, e.o.textContent);
            el('span', tag, '×');
            tag.type = 'button';
            tag.className = 'tag';
            tag.onclick = event => {
                event.preventDefault();
                event.stopPropagation();
                e.o.selected = false;
                e.check.checked = false;
                refresh();
            };
        }
    }
    search.oninput = () => {
        for (const e of entries) {
            e.label.hidden = !e.o.textContent.toLowerCase().includes(search.value.toLowerCase());
            e.label.style.display = e.label.hidden ? 'none' : 'flex';
        }
    };
    refresh();
}

// ------------------------------------------------------------
// Generate filters relevant to the active dashboard page
// ------------------------------------------------------------
function buildFilters() {
    let p = $('filters');
    p.replaceChildren();
    $('outcome-controls').replaceChildren();
    if (page >= 5) {
        select(p, 'Advertiser', ['All', ...C.filters.advertiser], pendingAccount, v => {
            pendingAccount = v; });
        $('scope').textContent = page===6?
            'Full observation period. Matrix always shows all advertisers.':
            ('Full observation period. Only advertiser filtering is ' +
                                'supported.');
        if(page===6) {
            const field=el('fieldset',$('outcome-controls'));
                field.style.cssText='border:0;padding:0;margin:14px 0 0;min-width:0';
            el('legend',field,'Outcome');
            for(const value of ['Clicks','Conversions']) {
                const label=el('label',field);
                    label.style.cssText=('display:flex;align-items:center;gap:8px;margin:6px ' +
                                '0;font-weight:400;cursor:pointer');
                const radio=el('input',label); radio.type='radio';
                    radio.name='optimization-outcome'; radio.value=value;
                    radio.checked=value===optOutcome;
                    radio.style.cssText='width:auto;margin:0;accent-color:#6366F1';
                el('span',label,value); radio.onchange=()=>{if(radio.checked){optOutcome=value;
                    render();}};
            }
        }
        return;
    }
    let groups = [['DATE RANGE', ['date']], ['ADVERTISER', ['advertiser']],
        ['TEMPORAL', ['daypart']], ['COMMERCIAL', ['exchange',
        'creative']], ['TECHNOLOGY', ['device_type']], ['AUDIENCE', ['gender', 'interest_type']]];
    for (let [title, keys] of groups) {
        if (page === 1 && title === 'AUDIENCE')
            continue;
        let primary = ['DATE RANGE', 'ADVERTISER'].includes(title);
        let box = el(primary ? 'div' : 'details', p);
        if (!primary) {
            box.className = 'filterbox';
            el('summary', box, title[0] + title.slice(1).toLowerCase());
        }
        let host = p;
        p = box;
        for (let k of keys) {
            if (k === 'date') {
                for (let [id, label, v] of [['start', 'Start Date', C.filters.date[0]], ['end',
                    'End Date', C.filters.date.at(-1)]]) {
                    el('label', p, label);
                    let s = el('input', p);
                    s.type = 'date';
                    s.id = id;
                    s.min = C.filters.date[0];
                    s.max = C.filters.date.at(-1);
                    s.value = applied[id] || v;
                }
                continue;
            }
            el('label', p, ({ device_type: 'Device Type', interest_type: 'Interest Type' })[k] ||
                k[0].toUpperCase() + k.slice(1));
            let s = el('select', p);
            s.id = 'f_' + k;
            s.multiple = true;
            for (let v of C.filters[k]) {
                let o = el('option', s, cleanAdvertiser(v));
                o.value = v;
                o.selected = (applied[k] || []).includes(v);
            }
            enhanceMulti(s);
        }
        p = host;
    }
    $('scope').textContent = 'Empty selections include all available values.';
}

// ------------------------------------------------------------
// Refresh the active page and guard against stale asynchronous results
// ------------------------------------------------------------
async function render() {

    // Track the current render request.
    let id = ++serial;
    pendingCharts.clear();
    $('title').textContent = C.pages[page].replace(' & Commercial Performance', ' & Commercial');
    $('subtitle').textContent = [`${applied.start || C.filters.date[0]} – ${
        applied.end || C.filters.date.at(-1)} | ` +
        (applied.advertiser?.length ? applied.advertiser.map(cleanAdvertiser).join(', ') :
            'All advertisers'),
        'Auction Performance · Bidding Strategy · Price Efficiency',
        'Media Investment · Cost Efficiency · Performance Optimization',
        'Inventory Mix · Placement Performance · Media Efficiency',
        'Geographic Performance · Technology Segments · Engagement',
        'Audience Reach · Exposure Distribution · Engagement',
        'Historical Scenarios · Cost Reduction · Outcome Retention'][page];

    // Prepare the loading state.
    $('status').textContent = 'Loading analytical results…';
    let p = document.createElement('div');
    try {
        await [executive, bidding, cost, inventory, targeting, reachPage, optimization][page](p);
        if (id !== serial)
            return;

        // Replace the previous charts only after the new page is ready.
        $('content').querySelectorAll('.js-plotly-plot').forEach(d => Plotly.purge(d));
        $('content').replaceChildren(p);
        constructCharts();
        $('status').textContent = '';
    }
    catch (e) {
        if (id === serial)
            $('status').textContent = 'Unable to render: ' + e.message;
        console.error(e);
    }
}

// ------------------------------------------------------------
// Load dashboard configuration and connect navigation and filter events
// ------------------------------------------------------------
async function init() {

    // Load the release manifest.
    C = await (await fetch('data/index.json')).json();
    $('source-counts').textContent = C.source_counts;
    $('source-dates').textContent = C.source_dates;

    // Build navigation buttons.
    C.pages.forEach((name, i) => {
        let b = el('button', $('nav'), ['▦', '⚒', '▣', '◇', '◎', '♧',
            '☷'][i] + '  ' + name.replace(' & Commercial Performance', ' & Commercial'));
        b.className = i === 0 ? 'active' : '';
        b.onclick = () => {
            page = i;
            for (let key of cache.keys())
                if (!C.page_tables[i].includes(key))
                    cache.delete(key);
            [...$('nav').children].forEach((x, j) => x.classList.toggle('active', j === i));
            buildFilters();
            render();
        };
    });

    // Apply pending filter selections.
    $('apply').onclick = () => {
        if (page >= 5) account = pendingAccount;
        if (page < 5) {
            let start = $('start').value, end = $('end').value;
            if (!start || !end || start > end) {
                $('status').textContent = 'Select a valid date range.';
                return;
            }
            applied = {
                ...applied,
                start,
                end
            };
            for (let k of Object.keys(C.filters))
                if (k !== 'date' && $('f_' + k))
                    applied[k] = [...$('f_' + k).selectedOptions].map(o => o.value);
        }
        render();
    };

    // Restore default filters.
    $('reset').onclick = () => { applied = {}; account = pendingAccount = 'All';
        optOutcome='Clicks'; buildFilters(); render(); };
    buildFilters();
    await render();
}
init().catch(e => $('status').textContent = e.message);

