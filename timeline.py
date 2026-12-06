"""Conversation dates and distinct cited chats used by the longitudinal view."""
from collections import Counter, defaultdict
from datetime import date, timedelta

from dash import html

from graph import COLORS

WINDOW_DAYS = 60


def timeline(groups):
    counts = defaultdict(Counter)
    seen = set()
    for topic, stages in groups.items():
        for stage in stages:
            for chat in stage.conversations:
                if chat.filename not in seen:
                    counts[date.fromisoformat(chat.date)][topic] += 1
                    seen.add(chat.filename)
    first, last = min(counts), max(counts)
    days = (last - first).days + 1
    peak = max(sum(count.values()) for count in counts.values())
    cells = []
    for offset in range(days):
        day = first + timedelta(days=offset)
        counts_for_day = counts[day]
        height = sum(counts_for_day.values()) / peak * 100
        tooltip = f"{day.isoformat()} · {sum(counts_for_day.values())} cited conversations"
        if counts_for_day:
            tooltip += " · " + ", ".join(f"{topic} {count}" for topic, count in counts_for_day.items())
        cells.append(html.Div([
            html.Div([
                html.Span(style={"backgroundColor": COLORS[topic], "flexGrow": count})
                for topic, count in counts_for_day.items()
            ], className="frequency-bar", style={"height": f"{height}%"}, title=tooltip),
            html.Span(day.strftime("%b %Y"), className="month-tick") if offset == 0 or day.day == 1 else None,
        ], className="time-day"))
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
        html.Div(html.Div(cells, id="timeline-track"), id="timeline-scroll", tabIndex=0,
                 role="region", **{"aria-label": "Daily cited conversation counts",
                                   "data-start": first.isoformat(), "data-days": days,
                                   "data-window": WINDOW_DAYS}),
        html.P("Stages are shown when at least one cited chat falls in the window. "
               "Chat dates do not establish when the AI held a memory.", className="muted timeline-note"),
    ], className="timeline")
