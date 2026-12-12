"""
theme.py · one place for every visual decision in the dashboard.

Encoding rules used by every figure (Cleveland & McGill, Munzner):
  1. The comparison that answers the page's question goes on POSITION on a common scale.
  2. LENGTH (bars) for magnitudes, never angle or area.
  3. HUE only for identity (which type, which constellation), in a FIXED order that never changes between charts.
  4. LIGHTNESS of one hue for ordered amounts (sequential), blue and orange around grey for signed amounts (diverging; red is kept for alerts).
  5. Focus and context: the series the finding is about keeps its colour, everything else turns CONTEXT grey.
  6. Pakistan is always the same green, and nothing else is ever green.

The palette sits on a dark surface (#0b111c); every identity colour clears 3:1 contrast against it,
and every chart that uses them carries a legend and direct labels or hover text.
"""
from __future__ import annotations

import copy

FONT = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

# Dark "deep space" surface. Text and lines are light; colours were re-checked for contrast on #0b111c.
INK = "#e6ebf2"        # titles, values
INK2 = "#a3aebd"       # axis labels, legends
INK3 = "#75808f"       # notes
GRID = "rgba(255,255,255,0.06)"   # hairline grid
AXIS = "#3a4557"       # baseline
SURFACE = "#0b111c"    # chart surface (cards are transparent over it)
CONTEXT = "#4b5667"    # everything that is not the focus
HISTORY = "#e6ebf2"    # observed history in forecasts
HALO = "#0b111c"       # outline around marks so they separate from each other
LABEL_BG = "rgba(11,17,28,.86)"   # behind annotation text

# identity: object types (fixed order)
TYPES = ["Payload", "Rocket body", "Debris", "Unknown"]
TYPE_COLORS = {"Payload": "#4c9bff", "Rocket body": "#ff8a4c", "Debris": "#2fd0a7", "Unknown": "#8b95a5"}

# identity: constellation groups (fixed order, same slots as types so blue always leads)
GROUPS = ["Starlink", "OneWeb", "Kuiper", "China mega", "Other"]
GROUP_COLORS = {"Starlink": "#4c9bff", "OneWeb": "#ff8a4c", "Kuiper": "#2fd0a7", "China mega": "#f3c14b", "Other": "#8b95a5"}

PAKISTAN = "#3ccf7e"

# launch scenarios: slow / current / fast
SCENARIO_COLORS = {"slow": "#2fd0a7", "current": "#4c9bff", "fast": "#ff8a4c"}

# single-series measures
MEASURE = "#4c9bff"
WARM = "#ff8a4c"       # atmospheric burden (alumina) is the one warm single series

# sequential blue, dark to light on a dark surface (magnitude: more = brighter)
SEQ_BLUE = [[0.0, "#14263f"], [0.25, "#1d4677"], [0.5, "#2c6fbd"], [0.75, "#5a9ff0"], [1.0, "#b8d8ff"]]
# ordinal blue for income groups
INCOME_ORDER = ["Low income", "Lower middle income", "Upper middle income", "High income"]
INCOME_COLORS = {"Low income": "#2a5a94", "Lower middle income": "#3f7fcf", "Upper middle income": "#74abf2", "High income": "#bcd9ff"}
# diverging blue / slate / orange (residuals, correlations). Not red: Lecture 2a reserves red for errors and alerts.
DIVERGING = [[0.0, "#3f86e0"], [0.5, "#1a2333"], [1.0, "#ef7a3a"]]

AXIS_STYLE = dict(gridcolor=GRID, zerolinecolor=AXIS, linecolor=AXIS, showline=False, ticks="",
                  tickfont=dict(size=11, color=INK2), title=dict(font=dict(size=11, color=INK3), standoff=6),
                  automargin=True)


def layout(**overrides) -> dict:
    """Base layout for a visual card. Titles live in the card header (React), not inside the figure."""
    base = dict(
        template="none",
        font=dict(family=FONT, size=12, color=INK2),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=12, t=8, b=8),
        xaxis=copy.deepcopy(AXIS_STYLE), yaxis=copy.deepcopy(AXIS_STYLE),
        showlegend=False,
        legend=dict(orientation="h", x=0, y=1.0, xanchor="left", yanchor="bottom", font=dict(size=11, color=INK2),
                    bgcolor="rgba(0,0,0,0)", itemsizing="constant", traceorder="normal"),
        hoverlabel=dict(bgcolor="#121a28", bordercolor="#2c3748", font=dict(family=FONT, size=12, color=INK)),
        hovermode="closest",
        separators=".,",
    )
    return _merge(base, overrides)


def _merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def play_controls(labels: list, prefix: str, frame_ms: int = 120) -> dict:
    """Play/pause buttons and a year slider, placed under the plot so they never cover data."""
    buttons = dict(
        type="buttons", showactive=False, x=0, y=-0.12, xanchor="left", yanchor="top", direction="left",
        pad=dict(t=4, r=6), bgcolor="#141c2a", bordercolor="#2c3748", font=dict(size=11, color=INK),
        buttons=[
            dict(label="▶ Play", method="animate",
                 args=[None, dict(frame=dict(duration=frame_ms, redraw=True), transition=dict(duration=0), fromcurrent=True, mode="immediate")]),
            dict(label="❚❚", method="animate",
                 args=[[None], dict(frame=dict(duration=0, redraw=False), transition=dict(duration=0), mode="immediate")]),
        ],
    )
    slider = dict(
        active=len(labels) - 1, x=0.2, len=0.8, y=-0.12, yanchor="top", pad=dict(t=8, b=0),
        bgcolor="#1c2535", activebgcolor=MEASURE, bordercolor="#2c3748", tickcolor="rgba(0,0,0,0)", ticklen=0, minorticklen=0,
        # step labels hidden (dozens of years would collide); the current value names the frame instead
        font=dict(size=1, color="rgba(0,0,0,0)"),
        currentvalue=dict(prefix=prefix, font=dict(size=12, color=INK), xanchor="right", offset=8),
        steps=[dict(label=str(l), method="animate",
                    args=[[str(l)], dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))]) for l in labels],
    )
    return dict(updatemenus=[buttons], sliders=[slider])


def year_marker(x: float, text: str, y: float = 1.0, color: str = INK3) -> tuple[dict, dict]:
    """A dotted vertical rule with a short label: the 'event' annotation used across time charts."""
    shape = dict(type="line", x0=x, x1=x, yref="paper", y0=0, y1=y, line=dict(color=color, width=1, dash="dot"))
    ann = dict(x=x, y=y, yref="paper", text=text, showarrow=False, xanchor="left", yanchor="top", xshift=3,
               font=dict(size=10, color=INK2), align="left", bgcolor=LABEL_BG)
    return shape, ann
