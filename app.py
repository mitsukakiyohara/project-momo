"""Project MoMo's local Dash dashboard."""
from dash import ALL, Dash, Input, Output, State, ctx, dcc, html, no_update
from dash.exceptions import PreventUpdate
import dash_cytoscape as cyto

from dataset import load_profile
from graph import COLORS, STYLES, elements, preview

PROFILE_ID, GROUPS = load_profile()
STAGES = {stage.id: stage for group in GROUPS.values() for stage in group}
INITIAL = next(iter(STAGES))
STORE_ID = f"momo-{PROFILE_ID}-edits-v1"

app = Dash(__name__, title="Project MoMo")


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
            html.Span(preview(stage.text), className="stage-preview"),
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


app.layout = html.Div([
    dcc.Store(id=STORE_ID, storage_type="session"),
    dcc.Store(id="selected", data=INITIAL),
    dcc.Store(id="editing", data=False),
    dcc.Store(id="graph-view"),
    html.Header([
        html.Div([html.Span(className="brand-mark", **{"aria-hidden": "true"}),
                  html.H1("Project MoMo")], className="brand"),
        html.Div("Synthetic dataset", className="dataset-tag"),
    ], className="topbar"),
    html.Main([
        html.Aside([
            html.H2("Topics"),
            html.Nav(topic_buttons(), className="topic-list", **{"aria-label": "Topics"}),
            html.Div([
                html.H3(id="stage-list-title"),
                html.Nav(stage_buttons(), className="stage-list", **{"aria-label": "Stages"}),
            ], className="stage-navigation"),
            html.Button("Reset layout & zoom", id="reset-view", n_clicks=0, className="btn"),
        ], className="panel navigation"),
        html.Section([
            html.Div([
                html.Div([html.H2("Memory map"), html.P("46 stages · 6 topics", className="muted")]),
                html.Div([
                    html.Span([html.I(className="key-line"), "Next stage"]),
                    html.Span([html.I(className="key-edit"), "Edited"]),
                ], className="legend"),
            ], className="map-header"),
            cyto.Cytoscape(
                id="map", elements=elements(GROUPS, {}, INITIAL), stylesheet=STYLES,
                layout={"name": "preset", "fit": True, "padding": 24},
                minZoom=0.14, maxZoom=2.4, boxSelectionEnabled=False,
                style={"width": "100%", "height": "100%"},
            ),
            html.P("Scroll to zoom · Drag the canvas to pan · Drag a node to move it",
                   className="map-footer"),
        ], className="map-panel"),
        html.Aside([
            html.H2("Stage details"),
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
        ], className="panel inspection", **{"aria-label": "Stage details"}),
    ], className="dashboard"),
    html.Footer("Stage descriptions are constructed persona information. They do not describe a real person.",
                className="footbar"),
])


@app.callback(
    Output("selected", "data"), Output("editing", "data"), Output(STORE_ID, "data"),
    Output("draft", "value"), Output("feedback", "children"), Output("graph-view", "data"),
    Input("map", "tapNode"),
    Input({"type": "topic", "key": ALL}, "n_clicks"),
    Input({"type": "stage-link", "key": ALL}, "n_clicks"),
    Input("reset-view", "n_clicks"), Input("edit", "n_clicks"),
    Input("save", "n_clicks"), Input("cancel", "n_clicks"), Input("restore", "n_clicks"),
    State("selected", "data"), State("editing", "data"), State(STORE_ID, "data"),
    State("draft", "value"),
    prevent_initial_call=True,
)
def respond(tapped, _topics, _stages, _reset, _edit, _save, _cancel, _restore,
            selected, editing, edits, draft):
    action = ctx.triggered_id
    edits = edits or {}
    stage = STAGES[selected]
    unchanged = (no_update,) * 6
    if action == "reset-view":
        return (*unchanged[:5], {"action": "reset", "click": _reset})

    target = None
    viewport = no_update
    if isinstance(action, dict):
        key = action["key"]
        if action["type"] == "topic":
            target = GROUPS[key][0].id
            viewport = {"action": "focus", "id": target, "click": _topics[list(GROUPS).index(key)]}
        else:
            target = key
            viewport = {"action": "focus", "id": key, "click": _stages[list(STAGES).index(key)]}
    elif action == "map" and tapped:
        target = tapped["data"]["id"]
    if target in STAGES:
        if editing and target != selected:
            return (*unchanged[:4], "Save or cancel your draft to switch stages.", no_update)
        if target == selected:
            return (*unchanged[:5], viewport)
        return target, False, no_update, "", "", viewport

    if action == "edit":
        return no_update, True, no_update, edits.get(selected, stage.text), "", no_update
    if action == "cancel":
        return no_update, False, no_update, "", "Draft discarded.", no_update
    if action == "save" and editing:
        text = draft or ""
        if not text.strip():
            return (*unchanged[:4], "Enter a stage description before saving.", no_update)
        revised = dict(edits)
        if text == stage.text:
            revised.pop(selected, None)
        else:
            revised[selected] = text
        return no_update, False, revised, "", "Stage description saved.", no_update
    if action == "restore" and selected in edits and not editing:
        revised = dict(edits)
        del revised[selected]
        return no_update, False, revised, "", "Original description restored.", no_update
    raise PreventUpdate


@app.callback(
    Output("stage-heading", "children"), Output("description", "children"),
    Output("citations", "children"), Output("stage-list-title", "children"),
    Output({"type": "topic", "key": ALL}, "className"),
    Output({"type": "stage-link", "key": ALL}, "className"),
    Output({"type": "stage-link", "key": ALL}, "children"),
    Input("selected", "data"), Input(STORE_ID, "modified_timestamp"),
    State(STORE_ID, "data"),
)
def show_stage(selected, _timestamp, edits):
    edits = edits or {}
    stage = STAGES[selected]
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
    topic_styles = ["topic-button current" if topic == stage.topic else "topic-button"
                    for topic in GROUPS]
    stage_styles = [
        "stage-link" + (" current" if item.id == selected else "") +
        (" off-topic" if item.topic != stage.topic else "") for item in STAGES.values()
    ]
    stage_labels = [
        [
            html.Span(f"{item.index + 1:02d}", className="stage-number"),
            html.Span(preview(edits.get(item.id, item.text)), className="stage-preview"),
            html.Span("Edited", className="mini-edit") if item.id in edits else None,
        ] for item in STAGES.values()
    ]
    return (heading, edits.get(selected, stage.text), citations(stage), f"{stage.topic} stages",
            topic_styles, stage_styles, stage_labels)


@app.callback(
    Output("editor", "hidden"), Output("description", "hidden"),
    Output("edit", "hidden"), Output("save", "hidden"), Output("cancel", "hidden"),
    Output("restore", "hidden"),
    Input("editing", "data"), Input("selected", "data"), Input(STORE_ID, "modified_timestamp"),
    State(STORE_ID, "data"),
)
def show_editor(editing, selected, _timestamp, edits):
    return not editing, editing, editing, not editing, not editing, editing or selected not in (edits or {})


app.clientside_callback(
    """function(selected, timestamp, view, edits) {
        window.momoGraph.update(selected, view, edits || {});
        return window.dash_clientside.no_update;
    }""",
    Output("map", "responsive"),
    Input("selected", "data"), Input(STORE_ID, "modified_timestamp"), Input("graph-view", "data"),
    State(STORE_ID, "data"),
)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050)
