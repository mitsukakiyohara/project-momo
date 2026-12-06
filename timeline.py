"""Original daily conversation bars and their scrollable longitudinal track."""
from collections import Counter
from datetime import timedelta

from dash import html

from graph import COLORS

WINDOW_DAYS = 60


def frequency_cells(conversations, domain=None):
    """Build the complete date track, keeping positions and scale across domains."""
    first, last = min(conversations), max(conversations)
    days = (last - first).days + 1
    peak = max(map(len, conversations.values()))
    cells = []
    for offset in range(days):
        day = first + timedelta(days=offset)
        counts_for_day = Counter(
            topic for topic in conversations.get(day, ()) if domain is None or topic == domain
        )
        height = sum(counts_for_day.values()) / peak * 100
        tooltip = f"{day.isoformat()} · {sum(counts_for_day.values())} cited conversations"
        if counts_for_day:
            tooltip += " · " + ", ".join(f"{topic} {count}" for topic, count in counts_for_day.items())
        cells.append(html.Div([
            html.Div([
                html.Span(style={"backgroundColor": COLORS[topic], "flexGrow": count})
                for topic, count in counts_for_day.items()
            ], className="frequency-bar", style={"height": f"{height}%"}, title=tooltip,
                         **{"data-date": day.isoformat(), "data-count": sum(counts_for_day.values())}),
            html.Span(day.strftime("%b %Y"), className="month-tick") if offset == 0 or day.day == 1 else None,
        ], className="time-day"))
    return cells


def timeline(conversations):
    first, last = min(conversations), max(conversations)
    days = (last - first).days + 1
    return html.Section([
        html.Div([
            html.Div([
                html.H3("Cited conversation frequency"),
                html.P("Scroll across dates to explore a 60-day window.", className="muted"),
            ]),
            html.Button("All dates", id="all-dates", className="btn", n_clicks=0),
        ], className="timeline-heading"),
        html.Div([
            html.Button("Earlier", id="earlier", className="btn", n_clicks=0),
            html.Output("All dates", id="window-label", **{"aria-live": "polite"}),
            html.Button("Later", id="later", className="btn", n_clicks=0),
        ], className="timeline-controls"),
        html.Div(html.Div(frequency_cells(conversations), id="timeline-track"), id="timeline-scroll", tabIndex=0,
                 role="region", **{"aria-label": "Daily cited conversation counts",
                                   "data-start": first.isoformat(), "data-days": days,
                                   "data-window": WINDOW_DAYS}),
        html.P("Stages are shown when at least one cited chat falls in the window. "
               "Chat dates do not establish when the AI held a memory.", className="muted timeline-note"),
    ], className="timeline")
