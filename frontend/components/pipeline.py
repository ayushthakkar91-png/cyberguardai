"""
Pipeline HTML builder for the animated system flow diagram.
Used in the Detection Demo page to animate data flowing through the system.
"""


def build_pipeline_html(stage: int = 0, pred: str = "?", is_threat: bool = False) -> str:
    """
    Build the 8-stage pipeline HTML.
    Stages 0-8 control which nodes light up:
      0 = all dim (idle)
      1 = Traffic lit
      ...
      8 = Verification lit (all done)
    """
    nodes = [
        ("📡", "Traffic", "Network packet"),
        ("🔢", "Features", "77 dimensions"),
        ("🌐", "FastAPI", "POST /predict"),
        ("🧠", "ML Model", "Random Forest"),
        ("🏷", "Prediction", pred if stage >= 5 else "—"),
        ("💾", "MongoDB", "Event stored"),
        ("🔗", "Blockchain", "SHA-256 hash"),
        ("✅", "Verified", "Integrity ✓"),
    ]
    html = '<div class="pipeline-container">'
    for i, (icon, label, sub) in enumerate(nodes):
        if i > 0:
            a_cls = ""
            if i <= stage:
                a_cls = "threat-lit" if (is_threat and i >= 4) else "lit"
            html += f'<div class="pipe-arrow {a_cls}">▸▸</div>'
        cls = ""
        if i < stage:
            cls = "threat" if (is_threat and i >= 4) else "done"
        elif i == stage:
            cls = "active"
        html += f'''<div class="pipe-node {cls}">
            <div class="p-icon">{icon}</div>
            <div class="p-label">{label}</div>
            <div class="p-sub">{sub}</div>
        </div>'''
    html += '</div>'
    return html


def narration_html(title: str, body: str, code: str = "", color: str = "#06b6d4", border: str = "#334155") -> str:
    """Render a styled narration box below the pipeline."""
    code_block = ""
    if code:
        r, g, b = _hex_to_rgb(color)
        code_block = f'<div class="narration-code" style="background:rgba({r},{g},{b},.08);color:{color}">{code}</div>'
    return f"""
<div class="narration" style="background:#f8fafc;border:1px solid {border}">
    <div class="narration-title" style="color:{color}">{title}</div>
    <div class="narration-body">{body}</div>
    {code_block}
</div>"""


def _hex_to_rgb(hex_color: str) -> tuple:
    """Convert '#rrggbb' to (r, g, b) integers."""
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
