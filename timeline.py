"""Scrollable timeline and weekly conversation frequency."""
from collections import Counter
from datetime import date, timedelta

from dash import dcc, html
import plotly.graph_objects as go

from graph import COLORS

WINDOW_DAYS = 60
WEEK = timedelta(days=7)


def weekly_counts(conversations, topic_names, window=None):
    first, last = window or (min(conversations), max(conversations))
    monday = first - timedelta(days=first.weekday())
    counts = Counter(
        (day - timedelta(days=day.weekday()), topic)
        for day, topics in conversations.items() if first <= day <= last
        for topic in topics
    )
    return [
        (max(week, first), min(week + timedelta(days=6), last),
         [counts[week, topic] for topic in topic_names])
        for week in (monday + WEEK * i for i in range((last - monday).days // 7 + 1))
    ]


def frequency_chart(conversations, topics, window=None):
    first, last = window or (min(conversations), max(conversations))
    bins = weekly_counts(conversations, topics, (first, last))
    fig = go.Figure()
    for i, topic in enumerate(topics):
        fig.add_scatter(
            name=topic, mode="lines+markers", x=[start for start, _, _ in bins],
            y=[counts[i] for _, _, counts in bins],
            customdata=[f"{start:%b %d, %Y} – {end:%b %d, %Y}" for start, end, _ in bins],
            line={"color": COLORS[topic], "width": 2}, marker={"size": 4},
            hovertemplate="%{fullData.name}<br>%{customdata}<br>Conversations: %{y}<extra></extra>",
        )
    fig.update_layout(
        template="plotly_white", autosize=True, font={"color": "#20334b", "size": 11},
        margin={"l": 58, "r": 14, "t": 8, "b": 65},
        legend={"orientation": "h", "yanchor": "top", "y": -0.4, "x": 0},
        hovermode="x unified", showlegend=True, dragmode=False,
        xaxis={"title": {"text": "Time", "standoff": 4}, "type": "date",
               "range": [first - timedelta(days=1), last + timedelta(days=1)], "fixedrange": True,
               "nticks": 5},
        yaxis={"title": {"text": "Number of Conversations", "standoff": 6},
               "dtick": 1, "rangemode": "tozero", "fixedrange": True},
    )
    return fig


def timeline(conversations):
    first, last = min(conversations), max(conversations)
    days = (last - first).days + 1
    cells = []
    for offset in range(days):
        day = first + timedelta(days=offset)
        cells.append(html.Div(
            html.Span(day.strftime("%b %Y"), className="month-tick")
            if offset == 0 or day.day == 1 else None,
            className="time-day",
        ))
    return html.Section([
        html.Div([
            html.Div([
                html.H3("Conversation frequency"),
                html.P("Weeks start Monday. Counts include only dates in view.", className="muted"),
            ]),
            html.Button("All dates", id="all-dates", className="btn", n_clicks=0),
        ], className="timeline-heading"),
        html.Div([
            html.Button("Earlier", id="earlier", className="btn", n_clicks=0),
            html.Output("All dates", id="window-label", **{"aria-live": "polite"}),
            html.Button("Later", id="later", className="btn", n_clicks=0),
        ], className="timeline-controls"),
        html.Div(html.Div(cells, id="timeline-track"), id="timeline-scroll", tabIndex=0,
                 role="region", **{"aria-label": "Scroll dates to explore a 60-day window",
                                   "data-start": first.isoformat(), "data-days": days,
                                   "data-window": WINDOW_DAYS}),
        dcc.Graph(id="frequency-chart", responsive=True, config={"displayModeBar": False},
                  className="frequency-chart", style={"height": 220}),
        html.P("Stages appear when a cited chat falls in the window. Chat dates do not establish "
               "when the AI held a memory.", className="muted timeline-note"),
    ], className="timeline")
