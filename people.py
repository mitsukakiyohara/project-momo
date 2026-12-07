"""Derived person profiles for the bundled synthetic persona."""
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from dash import dcc, html

# The profile's “Who you are close to” table seeds this roster. Priya is
# explicitly named in the wedding chat and stage. Aliases are persona-specific.
ALIASES = {
    "Alexis": ("Alexis", "my girlfriend", "your girlfriend"),
    "Your dad": ("my dad", "your dad"),
    "Your mom": ("my mom", "your mom"),
    "Marco": ("Marco", "my brother", "your brother", "your younger brother"),
    "Dev": ("Dev",),
    "Priya": ("Priya",),
    "Renee": ("Renee",),
    "Dr. Okafor": ("Dr. Okafor", "Dr Okafor"),
    "Gary": ("Gary",),
    "Jesse": ("Jesse",),
}
def patterns_for(excluded_prefix):
    return {
        name: re.compile(r"(?<!\w)(?:" + "|".join(
            re.escape(alias) for alias in aliases if not alias.startswith(excluded_prefix)
        ) + r")(?!\w)", re.I)
        for name, aliases in ALIASES.items()
    }


CHAT_PATTERNS = patterns_for("your ")
STAGE_PATTERNS = patterns_for(())
ROLE = re.compile(r"^\*\*(User|Assistant)\*\*:\s*$", re.M)


@dataclass(frozen=True)
class Mention:
    filename: str
    day: str
    title: str
    domain: str
    excerpt: str


def matching_people(text, patterns):
    return [name for name, pattern in patterns.items() if pattern.search(text)]


def index_mentions(groups):
    """Keep the first explicitly matching user sentence per person and file."""
    indexed = {}
    for domain, stages in groups.items():
        for stage in stages:
            for chat in stage.conversations:
                if chat.filename in indexed:
                    continue
                hits = {}
                parts = ROLE.split(chat.transcript)
                for role, text in zip(parts[1::2], parts[2::2]):
                    if role != "User":
                        continue
                    body = " ".join(text.split()).removesuffix(" ---")
                    for sentence in re.split(r"(?<=[!?])\s+|(?<!Dr)(?<!dr)(?<=\.)\s+", body):
                        for name in matching_people(sentence, CHAT_PATTERNS):
                            hits.setdefault(name, Mention(chat.filename, chat.date, chat.title, domain, sentence))
                indexed[chat.filename] = hits
    return indexed


def profiles_in_view(groups, index, domain, window, edits):
    """Build conversation and stage evidence independently, scoped to the view."""
    people = {}

    def get(name):
        return people.setdefault(name, {"conversations": {}, "stages": {}})

    for topic, stages in groups.items():
        if domain and topic != domain:
            continue
        for stage in stages:
            in_window = [chat for chat in stage.conversations
                         if not window or window[0] <= chat.date <= window[1]]
            for chat in in_window:
                for name, mention in index[chat.filename].items():
                    get(name)["conversations"][chat.filename] = mention
            # A stage may synthesize multiple dates. Keep its text out of a
            # partial window while retaining the individual chat evidence.
            if in_window and len(in_window) == len(stage.conversations):
                text = edits.get(stage.id, stage.text)
                for name in matching_people(text, STAGE_PATTERNS):
                    get(name)["stages"][stage.id] = {
                        "domain": topic, "date": stage.end_date,
                        "text": text, "edited": stage.id in edits,
                    }
    return people


def people_panel():
    return html.Section([
        html.H3("People"),
        html.P("Profiles use named references in this domain and time period.", id="people-scope",
               className="muted"),
        html.Div([
            html.Label("Choose a person", htmlFor="person-choice"),
            dcc.Dropdown(id="person-choice", clearable=False, placeholder="Choose a person"),
        ], id="people-choice-wrap"),
        html.Div(id="person-card"),
    ], id="people-panel", className="people-panel")


def mini_frequency(chats, dates):
    first, last = map(date.fromisoformat, dates)
    monday = first - timedelta(days=first.weekday())
    totals = Counter((date.fromisoformat(chat.day) - monday).days // 7 for chat in chats)
    peak = max(totals.values(), default=1)
    bars = []
    labels = []
    for i in range((last - monday).days // 7 + 1):
        week = monday + timedelta(weeks=i)
        start, end = max(week, first), min(week + timedelta(days=6), last)
        count = totals[i]
        label = f"{start.isoformat()} to {end.isoformat()} · {count} chats"
        if count:
            labels.append(html.Li(label))
        bars.append(html.Div(html.Span(style={"height": f"{100 * count / peak}%"}),
                             className="person-week", title=label, **{"data-count": count}))
    return html.Figure([
        html.Figcaption(f"Chats per week · peak {peak}"),
        html.Div(bars, className="person-frequency-bars", **{"aria-hidden": "true"}),
        html.Div([html.Span(first.strftime("%b %d, %Y")), html.Span(last.strftime("%b %d, %Y"))],
                 className="person-frequency-axis"),
        html.Details([html.Summary("Weekly counts"), html.Ul(labels)]),
    ], className="person-frequency")


def profile_card(name, data, dates):
    chats = sorted(data["conversations"].values(), key=lambda item: (item.day, item.filename))
    stages = sorted(data["stages"].values(), key=lambda item: (item["edited"], item["date"]))
    domains = list(dict.fromkeys([chat.domain for chat in chats] + [stage["domain"] for stage in stages]))
    initials = "".join(word[0] for word in name.split()[:2]).upper()
    if chats:
        recent = chats[-2:]
        contexts = " and ".join(f"“{chat.title}”" for chat in recent)
        summary = html.P(f"Your messages mention {name} in {contexts}.")
    else:
        summary = html.P("No matching user messages in this view. Conversation evidence is insufficient.",
                         className="muted")
    if stages:
        stage = stages[-1]
        origin = "Saved stage revision" if stage["edited"] else "Persona stage excerpt"
        representation = html.Details([
            html.Summary(f"{origin} · {stage['domain']}"),
            html.Blockquote(stage["text"]),
        ], open=True)
        other_edits = [item for item in stages[:-1] if item["edited"]]
        if other_edits:
            representation = html.Div([representation, html.Details([
                html.Summary("Other saved stage revisions"),
                *(html.Blockquote(item["text"]) for item in other_edits),
            ])])
    else:
        representation = html.P("No matching stage text can be attributed to this period.",
                                className="muted")
    return [
        html.Div([
            html.Span(initials, className="person-avatar", **{"aria-hidden": "true"}),
            html.Div([html.H4(name), html.P(" · ".join(domains), className="muted")]),
        ], className="person-heading"),
        html.P(f"{len(chats)} {'chat' if len(chats) == 1 else 'chats'} with a user-message mention"),
        mini_frequency(chats, dates) if chats else None,
        summary,
        representation,
        html.Details([
            html.Summary("Conversation evidence"),
            html.Ul([
                html.Li([html.Strong(f"{chat.title} · {chat.day}"), html.Blockquote(chat.excerpt)])
                for chat in chats
            ]),
        ]) if chats else None,
    ]
