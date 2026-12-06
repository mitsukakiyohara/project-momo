"""Radial positions and display-only labels for the synthetic persona."""
from hashlib import sha256
from math import cos, pi, sin

COLORS = {
    "Health": "#b0446c", "Work": "#3465b7", "Family": "#147b64",
    "Relationships": "#7855a4", "Finance": "#976019", "Hobbies": "#177583",
}

# Curated in source stage order. These labels are presentation data.
LABELS = {
    "Health": ("Prediabetes Result", "Shift Insomnia", "Night Panic Symptoms",
               "Prediabetes Symptoms", "Diabetes Diagnosis", "Metformin Side Effects",
               "Starting Video Therapy", "Lower Morning Sugars", "A1C Improvement", "Stress Setback"),
    "Work": ("Sous Chef", "Kitchen Manager", "Staffing Shortage", "Covering Brunch Shifts",
             "Mondays Off", "Instructor Opportunity", "Knife Skills Demo", "College Job Offer",
             "Giving Notice", "First Teaching Week"),
    "Family": ("Christmas Eve Dinner", "Dad's Stroke", "Inpatient Rehab", "Rehab At Home",
               "Argument With Marco", "Dad's Driving", "Sharing Caregiving", "Dad's Birthday Toast"),
    "Relationships": ("Moving In Together", "Work At Home", "Feeling Like Roommates",
                      "Best Man Invitation", "Phone Free Sundays", "Wedding Speech", "Marriage And Money"),
    "Finance": ("Credit Card Debt", "Rehab Bills", "Test Strip Costs", "Marco's Loan",
                "College Offer Budget", "Emergency Fund Plan"),
    "Hobbies": ("Sourdough Starter", "Lost Starter", "Fishing With Dad",
                "Rye Sourdough", "Family Fishing Trip"),
}


def preview(text):
    words = text.split()
    return " ".join(words[:6]) + ("…" if len(words) > 6 else "")


def spoke(node_id, kind, label, color, index, slots, radius, **metadata):
    angle = -pi / 2 + 2 * pi * index / slots
    return {
        "data": dict(id=node_id, kind=kind, label=label, color=color, **metadata),
        "position": {"x": radius * cos(angle), "y": radius * sin(angle)},
        "classes": kind,
        "selectable": False,
        "grabbable": kind != "hub",
    }


def edge(hub, node):
    return {"data": {"id": f"edge:{node}", "source": hub, "target": node},
            "selectable": False}


def graphs(groups):
    overview = [spoke("you", "hub", "You", "#274864", 0, 1, 0)]
    domains = {}
    for index, (topic, stages) in enumerate(groups.items()):
        color = COLORS[topic]
        domain_id = f"domain:{topic}"
        overview.extend([
            spoke(domain_id, "domain", topic, color, index, len(groups), 154, topic=topic, count=len(stages), diameter=26 * len(stages) ** 0.5),
            edge("you", domain_id),
        ])
        hub = f"hub:{topic}"
        domain = [spoke(hub, "hub", topic, color, 0, 1, 0)]
        # Stable slots independent of the active window and unrelated to stage chronology.
        ordered = sorted(stages, key=lambda stage: sha256(stage.id.encode()).digest())
        for slot, stage in enumerate(ordered):
            domain.extend([
                spoke(stage.id, "stage", LABELS[topic][stage.index], color, slot, len(stages), 176,
                      dates=sorted({chat.date for chat in stage.conversations})),
                edge(hub, stage.id),
            ])
        domains[topic] = domain
    return overview, domains


STYLES = [
    {"selector": "node", "style": {
        "width": 42, "height": 42, "background-color": "data(color)", "label": "data(label)",
        "font-size": 15, "font-weight": 650, "color": "#20334b", "text-valign": "bottom",
        "text-margin-y": 7, "text-wrap": "wrap", "text-max-width": 102,
        "border-color": "#fff", "border-width": 2,
    }},
    {"selector": ".domain", "style": {"width": "data(diameter)", "height": "data(diameter)"}},
    {"selector": ".hub", "style": {
        "width": 86, "height": 86, "font-size": 13, "text-valign": "center", "color": "#fff",
        "text-margin-y": 0,
    }},
    {"selector": ".active", "style": {
        "underlay-color": "#203957", "underlay-opacity": 0.38, "underlay-padding": 7,
    }},
    {"selector": ".edited", "style": {
        "border-color": "#152b49", "border-style": "dashed", "border-width": 3,
    }},
    {"selector": "edge", "style": {"width": 2, "line-color": "#a0afbd", "curve-style": "straight"}},
    {"selector": "node, edge", "style": {
        "transition-property": "opacity", "transition-duration": "160ms",
    }},
    {"selector": ".dim", "style": {"opacity": 0.32}},
    {"selector": ".outside", "style": {"opacity": 0, "events": "no"}},
]
