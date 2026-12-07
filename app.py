"""Project Momo's local Dash dashboard."""
from dash import ALL, Dash, Input, Output, State, ctx, dcc, html, no_update
from dash.exceptions import PreventUpdate
import dash_cytoscape as cyto

from dataset import DATA_ROOT, load_conversation_topics, load_profile
from graph import COLORS, STYLES, graphs
from narrative import contextual_summary, supplied_summaries
from people import index_mentions, people_panel, profile_card, profiles_in_view
from timeline import frequency_cells, timeline

PROFILE_ID, GROUPS = load_profile()
STAGES = {stage.id: stage for group in GROUPS.values() for stage in group}
OVERVIEW, DOMAINS = graphs(GROUPS)
CONVERSATIONS = load_conversation_topics()
SUPPLIED = supplied_summaries(DATA_ROOT)
PERSON_MENTIONS = index_mentions(GROUPS)
HISTORY_DATES = min(CONVERSATIONS).isoformat(), max(CONVERSATIONS).isoformat()
STORE_ID = f"momo-{PROFILE_ID}-edits-v1"

app = Dash(__name__, title="Project Momo")


def topic_buttons():
    return [
        html.Button([
            html.Span(className="topic-dot", style={"backgroundColor": COLORS[topic]}),
            html.Span(topic, className="topic-name"),
            html.Span(len(stages), className="topic-count"),
        ], id={"type": "topic", "key": topic}, n_clicks=0, className="topic-button")
        for topic, stages in GROUPS.items()
    ]


def stage_buttons():
    return [
        html.Button([
            html.Span(f"{stage.index + 1:02d}", className="stage-number"),
            html.Span(stage.text, className="stage-preview"),
        ], id={"type": "stage-link", "key": stage.id}, n_clicks=0, className="stage-link")
        for stage in STAGES.values()
    ]


def citations(stage):
    return [
        html.Details([
            html.Summary([html.Strong(chat.title), html.Span(chat.date)]),
            html.Div([
                html.P(f"Source: {chat.source} · {chat.messages} messages", className="chat-meta"),
                dcc.Markdown(chat.transcript, className="transcript"),
                html.P(chat.filename, className="chat-meta filename"),
            ], className="chat-body"),
        ], className="chat") for chat in stage.conversations
    ]


def sidebar(side, title, children, minimum, maximum, initial):
    """Keep the sidebar content mounted while its outer panel changes size."""
    return html.Aside([
        html.Button([
            html.Span(title),
            html.Span("−", className="sidebar-toggle-icon", **{"aria-hidden": "true"}),
        ], type="button", id=f"{side}-sidebar-toggle", className="sidebar-toggle",
            **{"aria-controls": f"{side}-sidebar-content", "aria-expanded": "true"}),
        html.Div(children, id=f"{side}-sidebar-content", className="sidebar-content"),
        html.Div(id=f"{side}-sidebar-divider", className="sidebar-divider", role="separator",
                 tabIndex=0, **{"aria-label": f"Resize {title.lower()} sidebar",
                                "aria-controls": f"{side}-sidebar",
                                "aria-orientation": "vertical", "aria-valuemin": minimum,
                                "aria-valuemax": maximum, "aria-valuenow": initial}),
    ], id=f"{side}-sidebar", className=f"sidebar sidebar-{side}",
        **{"aria-label": title, "data-min": minimum, "data-max": maximum, "data-width": initial})


app.layout = html.Div([
    dcc.Store(id=STORE_ID, storage_type="session"),
    dcc.Store(id="selected"),
    dcc.Store(id="domain"),
    dcc.Store(id="active-window"),
    dcc.Store(id="graph-model", data={"overview": OVERVIEW, "domains": DOMAINS}),
    dcc.Store(id="graph-rendered"),
    dcc.Store(id="editing", data=False),
    dcc.Store(id="graph-view"),
    html.Header([
        html.Div([html.Span(className="brand-mark", **{"aria-hidden": "true"}),
                  html.H1("Project Momo")], className="brand"),
        html.Div("Synthetic dataset", className="dataset-tag"),
    ], className="topbar"),
    html.Main([
        sidebar("left", "Topics", [
            html.Button("Back to Overview", id="overview", n_clicks=0, className="btn", hidden=True),
            html.Nav(topic_buttons(), className="topic-list", **{"aria-label": "Topics"}),
            html.Div([
                html.H3(id="stage-list-title"),
                html.Nav(stage_buttons(), className="stage-list", **{"aria-label": "Stages"}),
            ], className="stage-navigation"),
            html.Button("Reset layout & zoom", id="reset-view", n_clicks=0, className="btn"),
        ], minimum=165, maximum=380, initial=224),
        html.Section([
            html.Div([
                html.Div([html.H2("Memory map"), html.P("Choose a domain to explore its stages.", id="map-caption", className="muted")]),
                html.Div([
                    html.Span([html.I(className="key-edit"), "Edited"]),
                ], className="legend"),
            ], className="map-header"),
            cyto.Cytoscape(
                id="map", elements=OVERVIEW, stylesheet=STYLES,
                layout={"name": "preset", "fit": True, "padding": 24},
                autoRefreshLayout=False,
                minZoom=0.14, maxZoom=2.4, boxSelectionEnabled=False,
                style={"width": "100%", "height": "100%"},
            ),
            html.P("No cited stages in this period.", id="empty-map", hidden=True),
            html.Div(id="domain-tooltip", role="tooltip", hidden=True, className="domain-tooltip"),
            timeline(CONVERSATIONS),
        ], className="map-panel"),
        sidebar("right", "Memory context", [
            html.A("People profiles", href="#people-panel", className="people-shortcut"),
            html.Section(id="context-summary", className="context-summary"),
            html.P(id="outside-window", className="window-notice", role="status"),
            html.Div([
                html.Button("Back to Domain Summary", id="summary-back", n_clicks=0, className="btn"),
                html.Div(id="stage-heading", className="stage-heading"),
                html.Section([
                    html.H3("Persona stage"),
                    html.P(id="description", className="description"),
                    html.Div([
                        html.Label("Stage description", htmlFor="draft"),
                        dcc.Textarea(id="draft", className="draft"),
                        html.P("Save your changes before selecting another stage.", className="muted"),
                    ], id="editor", hidden=True),
                    html.Div([
                        html.Button("Edit", id="edit", n_clicks=0, className="btn"),
                        html.Button("Save", id="save", n_clicks=0, className="btn primary", hidden=True),
                        html.Button("Cancel", id="cancel", n_clicks=0, className="btn", hidden=True),
                        html.Button("Reset to Original", id="restore", n_clicks=0, className="btn",
                                    hidden=True),
                    ], className="actions"),
                    html.Div(id="feedback", role="status", className="feedback"),
                ], className="description-section"),
                html.Section([
                    html.H3("Cited conversations"),
                    html.Div(id="citations"),
                ], className="citations"),
            ], id="stage-detail", hidden=True),
            people_panel(),
        ], minimum=240, maximum=560, initial=350),
    ], id="dashboard", className="dashboard"),
    html.Footer("Stage descriptions are constructed persona information. They do not describe a real person.",
                className="footbar"),
])


@app.callback(
    Output("selected", "data"), Output("editing", "data"), Output(STORE_ID, "data"),
    Output("draft", "value"), Output("feedback", "children"), Output("graph-view", "data"),
    Output("domain", "data"),
    Input("map", "tapNode"),
    Input({"type": "topic", "key": ALL}, "n_clicks"),
    Input({"type": "stage-link", "key": ALL}, "n_clicks"),
    Input("reset-view", "n_clicks"), Input("edit", "n_clicks"),
    Input("save", "n_clicks"), Input("cancel", "n_clicks"), Input("restore", "n_clicks"),
    Input("overview", "n_clicks"), Input("summary-back", "n_clicks"),
    State("selected", "data"), State("editing", "data"), State(STORE_ID, "data"),
    State("draft", "value"), State("domain", "data"),
    prevent_initial_call=True,
)
def respond(tapped, _topics, _stages, reset, _edit, _save, _cancel, _restore, _overview, _summary_back,
            selected, editing, edits, draft, domain):
    action = ctx.triggered_id
    edits = edits or {}
    stage = STAGES.get(selected)
    if action == "reset-view":
        return (no_update,) * 5 + (reset, no_update)

    target = None
    next_domain = domain
    if isinstance(action, dict):
        if action["type"] == "topic":
            next_domain = action["key"]
        else:
            target = action["key"]
    elif action == "overview":
        next_domain = None
    elif action == "map" and tapped:
        node = tapped["data"]
        if node["kind"] == "domain":
            next_domain = node["topic"]
        elif node["kind"] == "stage":
            target = node["id"]

    if next_domain != domain or (target in STAGES and target != selected) or action == "summary-back":
        if editing:
            return no_update, no_update, no_update, no_update, "Save or cancel your draft to navigate.", no_update, no_update
        return target, False, no_update, "", "", no_update, next_domain
    if stage is None:
        raise PreventUpdate

    if action == "edit":
        return no_update, True, no_update, edits.get(selected, stage.text), "", no_update, no_update
    if action == "cancel":
        return no_update, False, no_update, "", "Draft discarded.", no_update, no_update
    if action == "save" and editing:
        text = draft or ""
        if not text.strip():
            return (no_update,) * 4 + ("Enter a stage description before saving.", no_update, no_update)
        revised = dict(edits)
        if text == stage.text:
            revised.pop(selected, None)
        else:
            revised[selected] = text
        return no_update, False, revised, "", "Stage description saved.", no_update, no_update
    if action == "restore" and selected in edits and not editing:
        revised = dict(edits)
        del revised[selected]
        return no_update, False, revised, "", "Original description restored.", no_update, no_update
    raise PreventUpdate


@app.callback(
    Output("stage-heading", "children"), Output("description", "children"),
    Output("citations", "children"), Output("stage-list-title", "children"),
    Output({"type": "topic", "key": ALL}, "className"),
    Output({"type": "stage-link", "key": ALL}, "className"),
    Output({"type": "stage-link", "key": ALL}, "children"),
    Output("stage-detail", "hidden"), Output("context-summary", "hidden"),
    Output("overview", "hidden"), Output("map-caption", "children"),
    Input("selected", "data"), Input("domain", "data"), Input(STORE_ID, "modified_timestamp"),
    State(STORE_ID, "data"),
)
def show_stage(selected, domain, _timestamp, edits):
    edits = edits or {}
    stage = STAGES.get(selected)
    heading = []
    if stage:
        date = stage.start_date
        if stage.end_date != date:
            date += f" – {stage.end_date}"
        heading = [
            html.Div([
                html.Span(stage.topic, className="topic-chip",
                          style={"--topic-color": COLORS[stage.topic]}),
                html.Span("Edited", className="edit-tag") if selected in edits else None,
            ], className="badges"),
            html.P(f"Stage {stage.index + 1} of {len(GROUPS[stage.topic])}", className="ordinal"),
            html.P(f"Cited chat date{'s' if stage.start_date != stage.end_date else ''} · {date}",
                   className="muted"),
        ]
    topic_styles = ["topic-button current" if topic == domain else "topic-button"
                    for topic in GROUPS]
    stage_styles = [
        "stage-link" + (" current" if item.id == selected else "") +
        (" off-topic" if item.topic != domain else "") for item in STAGES.values()
    ]
    stage_labels = [
        [
            html.Span(f"{item.index + 1:02d}", className="stage-number"),
            html.Span(edits.get(item.id, item.text), className="stage-preview"),
            html.Span("Edited", className="mini-edit") if item.id in edits else None,
        ] for item in STAGES.values()
    ]
    return (heading, edits.get(selected, stage.text) if stage else "",
            citations(stage) if stage else [], f"{domain} stages" if domain else "",
            topic_styles, stage_styles, stage_labels, not stage, bool(stage), not domain,
            f"{domain} · Select a stage to inspect it." if domain else "Choose a domain to explore its stages.")


@app.callback(
    Output("editor", "hidden"), Output("description", "hidden"),
    Output("edit", "hidden"), Output("save", "hidden"), Output("cancel", "hidden"),
    Output("restore", "hidden"),
    Input("editing", "data"), Input("selected", "data"), Input(STORE_ID, "modified_timestamp"),
    State(STORE_ID, "data"),
)
def show_editor(editing, selected, _timestamp, edits):
    return not editing, editing, editing, not editing, not editing, editing or selected not in (edits or {})


@app.callback(
    Output("timeline-track", "children"),
    Input("domain", "data"),
    prevent_initial_call=True,
)
def show_frequency(domain):
    return frequency_cells(CONVERSATIONS, domain)


@app.callback(
    Output("context-summary", "children"),
    Input("domain", "data"), Input("active-window", "data"),
    Input(STORE_ID, "modified_timestamp"), State(STORE_ID, "data"),
)
def show_summary(domain, window, _timestamp, edits):
    source, paragraphs = contextual_summary(GROUPS, domain, window, edits or {}, SUPPLIED)
    return [
        html.H2(f"{domain} summary" if domain else "Overall persona summary"),
        html.P(source, className="muted"),
        *(html.P(paragraph) for paragraph in paragraphs),
    ]


@app.callback(
    Output("person-choice", "options"), Output("person-choice", "value"),
    Output("people-choice-wrap", "hidden"), Output("people-scope", "children"),
    Input("domain", "data"), Input("active-window", "data"),
    Input(STORE_ID, "modified_timestamp"),
    State(STORE_ID, "data"), State("person-choice", "value"),
)
def show_people(domain, window, _timestamp, edits, person):
    profiles = profiles_in_view(GROUPS, PERSON_MENTIONS, domain, window, edits or {})
    names = sorted(profiles, key=str.casefold)
    scope = f"{domain or 'All domains'} · " + (" to ".join(window) if window else "All dates")
    return names, person if person in profiles else None, not names, scope


@app.callback(
    Output("person-card", "children"),
    Input("person-choice", "value"), Input("domain", "data"), Input("active-window", "data"),
    Input(STORE_ID, "modified_timestamp"), State(STORE_ID, "data"),
)
def show_person(person, domain, window, _timestamp, edits):
    profiles = profiles_in_view(GROUPS, PERSON_MENTIONS, domain, window, edits or {})
    if person in profiles:
        return profile_card(person, profiles[person], window or HISTORY_DATES)
    message = "Choose a person to inspect their mentions." if profiles else (
        "No matching people in this view. There isn’t enough evidence to show a profile."
    )
    return html.P(message, className="muted")


@app.callback(
    Output("outside-window", "children"),
    Input("selected", "data"), Input("active-window", "data"),
)
def show_window_notice(selected, window):
    if selected and window and not any(
        window[0] <= chat.date <= window[1] for chat in STAGES[selected].conversations
    ):
        return "This stage is outside the active time window."


app.clientside_callback(
    """function(domain, selected, timestamp, range, reset, edits, model) {
        globalThis.momoGraph.update(model, domain, selected, range, reset, edits || {});
        return globalThis.dash_clientside.no_update;
    }""",
    Output("graph-rendered", "data"),
    Input("domain", "data"), Input("selected", "data"), Input(STORE_ID, "modified_timestamp"),
    Input("active-window", "data"), Input("graph-view", "data"),
    State(STORE_ID, "data"), State("graph-model", "data"),
)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050)
