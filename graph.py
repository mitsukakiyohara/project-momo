"""Build the fixed topic lanes and their ordered stage links."""
COLORS = {
    "Health": "#b0446c", "Work": "#3465b7", "Family": "#147b64",
    "Relationships": "#7855a4", "Finance": "#976019", "Hobbies": "#177583",
}


def preview(text):
    words = text.split()
    return " ".join(words[:6]) + ("…" if len(words) > 6 else "")


def elements(groups, edits, selected):
    result = []
    for row, (topic, stages) in enumerate(groups.items()):
        color = COLORS[topic]
        result.append({
            "data": {"id": f"lane-{topic}", "label": topic, "color": color},
            "classes": "lane", "selectable": False, "grabbable": False,
        })
        for stage in stages:
            position = {"x": stage.index * 144, "y": row * 144}
            edited = stage.id in edits
            classes = ["stage"]
            if edited:
                classes.append("edited")
            if selected == stage.id:
                classes.append("active")
            result.append({
                "data": {
                    "id": stage.id, "parent": f"lane-{topic}", "color": color,
                    "label": preview(edits.get(stage.id, stage.text)),
                    "home": position,
                },
                "position": position, "classes": " ".join(classes), "selectable": False,
            })
            if stage.index:
                previous = stages[stage.index - 1]
                result.append({
                    "data": {"id": f"next:{stage.id}", "source": previous.id, "target": stage.id},
                    "selectable": False,
                })
    return result


STYLES = [
    {"selector": ".lane", "style": {
        "label": "data(label)", "color": "data(color)", "font-size": 22,
        "font-weight": 700, "text-valign": "top", "text-halign": "center",
        "text-margin-y": 11,
        "min-width": 1350, "min-width-bias-left": "0%", "min-width-bias-right": "100%",
        "background-color": "#edf2f4", "background-opacity": 0.78,
        "border-width": 1, "border-color": "#dce4e9", "shape": "round-rectangle",
        "padding": 19,
    }},
    {"selector": ".stage", "style": {
        "width": 28, "height": 28, "background-color": "data(color)",
        "label": "data(label)", "font-size": 15, "font-weight": 500,
        "min-zoomed-font-size": 7,
        "color": "#273751", "text-valign": "bottom", "text-margin-y": 6,
        "text-wrap": "wrap", "text-max-width": 125,
        "border-width": 2, "border-color": "#ffffff",
    }},
    {"selector": ".stage.active", "style": {
        "underlay-color": "#203957", "underlay-opacity": 0.38, "underlay-padding": 7,
        "font-weight": 700,
    }},
    {"selector": ".stage.edited", "style": {
        "border-color": "#152b49", "border-style": "dashed", "border-width": 3,
    }},
    {"selector": "edge", "style": {
        "curve-style": "straight", "width": 2, "line-color": "#8496aa",
        "target-arrow-color": "#8496aa", "target-arrow-shape": "triangle",
        "arrow-scale": 1.25,
    }},
]
