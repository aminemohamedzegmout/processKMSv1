import os
import re
import uuid
import time
from datetime import datetime, timedelta
from pathlib import Path

from graphviz import Digraph
from graphviz.backend.execute import ExecutableNotFound

from database import get_process_name


# ─── GRAPH GENERATORS ────────────────────────────────────────────────────────
theme = {
    'Event': '#A1D99B',
    'Task': '#9ECAE1',
    'Gateway': '#FDD0A2'
}

type_shapes = {
    'Start': ('circle', 1),
    'Intermediate': ('circle', 1),
    'End': ('doublecircle', 1),
    'User Task': ('box', 0),
    'Service Task': ('box', 0),
    'Script Task': ('box', 0),
    'Exclusive': ('diamond', 0),
    'Parallel': ('diamond', 0),
    'Inclusive': ('diamond', 0)
}


def _sanitize_name(value):
    clean = re.sub(r'[^A-Za-z0-9._-]+', '_', str(value or '').strip())
    clean = clean.strip('._-')
    return clean or 'render'


def get_render_dir():
    appdata = os.environ.get('APPDATA') or os.environ.get('LOCALAPPDATA')
    if appdata:
        render_dir = Path(appdata) / 'ProcessKMS' / 'renders'
    else:
        render_dir = Path.home() / '.processkms' / 'renders'
    render_dir.mkdir(parents=True, exist_ok=True)
    return str(render_dir.resolve())


def _cleanup_render_dir(render_dir):
    now = datetime.now()
    horizon = now - timedelta(days=3)
    files = sorted(
        [p for p in Path(render_dir).glob('*') if p.is_file()],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )

    keep = set()
    for idx, path in enumerate(files):
        modified = datetime.fromtimestamp(path.stat().st_mtime)
        if idx < 200 and modified >= horizon:
            keep.add(path)

    for path in files:
        if path in keep:
            continue
        try:
            path.unlink()
        except OSError:
            pass



def _wait_for_render_file(path, timeout_s=2.0, poll_s=0.05):
    target = Path(path)
    deadline = time.time() + timeout_s
    last_size = -1
    while time.time() < deadline:
        if target.exists():
            try:
                size = target.stat().st_size
            except OSError:
                size = -1
            if size > 0 and size == last_size:
                return True
            last_size = size
        time.sleep(poll_s)
    return target.exists() and target.stat().st_size > 0

def safe_output_path(prefix, ext='.png'):
    render_dir = get_render_dir()
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    unique = uuid.uuid4().hex[:8]
    fname = f"{_sanitize_name(prefix)}_{stamp}_{unique}{ext}"
    return str((Path(render_dir) / fname).resolve())


def generate_graph(fn, interactions, rankdir='LR'):
    """Generate and render an interaction graph to PNG."""
    output_png = safe_output_path(fn)
    output_stem = os.path.splitext(output_png)[0]
    dot = Digraph(name=_sanitize_name(fn), format='png')
    dot.attr(rankdir=rankdir, dpi='200')
    dot.node_attr.update(shape='ellipse', style='filled', fillcolor='#FFEFD5')

    nodes = {i['from'] for i in interactions} | {i['to'] for i in interactions}
    for n in nodes:
        dot.node(n)

    for i in interactions:
        dot.edge(
            i['from'], i['to'],
            label=str(i['weight']),
            penwidth=str(1 + i['weight']),
            arrowsize='0.2'
        )

    output_png = _render_dot(dot, output_stem)
    print(f"[render] graph fn={fn} edges={len(interactions)} output={output_png}")
    return output_png


def generate_bpmn(pid, steps):
    """Generate and render a BPMN diagram for a single process."""
    fn = f"process_{pid}_bpmn"
    output_png = safe_output_path(fn)
    output_stem = os.path.splitext(output_png)[0]
    dot = Digraph(name=fn, format='png')
    dot.attr(rankdir='TB', dpi='200')
    dot.node_attr.update(
        fontname='Helvetica',
        fontsize='10',
        margin='0.1',
        style='filled,rounded'
    )

    prev = None
    for idx, e in enumerate(steps):
        shp, per = type_shapes.get(e['subtype'], ('box', 0))
        clr = theme.get(e['category'], '#D9D9D9')
        lbl = f"{e['subtype']}\\n{e['label']}\\n({e['actor']})"
        attrs = {'shape': shp, 'label': lbl, 'fillcolor': clr}
        if per > 1:
            attrs['peripheries'] = str(per)
        dot.node(str(idx), **attrs)
        if prev is not None:
            dot.edge(str(prev), str(idx), arrowsize='0.2')
        prev = idx

    output_png = _render_dot(dot, output_stem)
    print(f"[render] bpmn pid={pid} tasks={len(steps)} output={output_png}")
    return output_png


def generate_institution_bpmn(inst, byp):
    """Generate a combined BPMN diagram for all processes of an institution."""
    fn = f"institution_{_sanitize_name(inst)}_bpmn"
    output_png = safe_output_path(fn)
    output_stem = os.path.splitext(output_png)[0]
    dot = Digraph(name=fn, format='png')
    dot.attr(rankdir='TB', dpi='200')
    dot.node_attr.update(
        fontname='Helvetica',
        fontsize='10',
        margin='0.1',
        style='filled,rounded'
    )

    for pid, tasks in byp.items():
        pname = get_process_name(pid)
        with dot.subgraph(name=f'cluster_{pid}') as c:
            c.attr(label=f"{pid}: {pname}", style='dashed')
            prev = None
            for idx, e in enumerate(tasks):
                shp, per = type_shapes.get(e['subtype'], ('box', 0))
                clr = theme.get(e['category'], '#D9D9D9')
                lbl = f"{e['subtype']}\\n{e['label']}\\n({e['actor']})"
                attrs = {'shape': shp, 'label': lbl, 'fillcolor': clr}
                if per > 1:
                    attrs['peripheries'] = str(per)
                c.node(f"{pid}_{idx}", **attrs)
                if prev is not None:
                    c.edge(f"{pid}_{prev}", f"{pid}_{idx}", arrowsize='0.2')
                prev = idx

    output_png = _render_dot(dot, output_stem)
    print(f"[render] institution_bpmn inst={inst} processes={len(byp)} output={output_png}")
    return output_png


def _render_dot(dot, filename):
    try:
        rendered_path = dot.render(filename, cleanup=True)
    except ExecutableNotFound as exc:
        raise RuntimeError(
            "Graphviz executable 'dot' not found. Install Graphviz and add its "
            "bin folder to your PATH (Windows: add Graphviz/bin, then restart "
            "the app)."
        ) from exc

    # On some Windows setups, the file can be reported a moment late.
    output_png = f"{filename}.png"
    candidate = rendered_path if rendered_path and str(rendered_path).lower().endswith('.png') else output_png
    if not _wait_for_render_file(candidate):
        raise FileNotFoundError(f"Rendered graph file not found: '{candidate}'")
    return str(Path(candidate).resolve())
