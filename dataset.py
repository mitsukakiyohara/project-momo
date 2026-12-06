"""Read the authored persona, stage dates, and conversation provenance."""
import json
from dataclasses import dataclass
from pathlib import Path

DATA_ROOT = Path(__file__).resolve().parent / "synthetic-data" / "syn-001"


@dataclass(frozen=True)
class Conversation:
    filename: str
    title: str
    date: str
    source: str
    messages: int
    transcript: str


@dataclass(frozen=True)
class Stage:
    id: str
    topic: str
    index: int
    text: str
    start_date: str
    end_date: str
    gap_days: int | None
    conversations: tuple[Conversation, ...]


def read_conversation(path):
    # The supplied exports have simple JSON-compatible scalars in their
    # Markdown front matter. The remaining text is the original transcript.
    opening, header, transcript = path.read_text(encoding="utf-8").split("---", 2)
    if opening.strip():
        raise ValueError(f"Unexpected Markdown front matter in {path.name}")
    metadata = {
        key: json.loads(value)
        for key, value in (line.split(":", 1) for line in header.strip().splitlines())
    }
    return Conversation(filename=path.name, transcript=transcript.strip(), **metadata)


def load_profile(root=DATA_ROOT):
    def read_json(filename):
        return json.loads((root / filename).read_text(encoding="utf-8"))

    persona = read_json("persona.json")
    topics = read_json("topics.json")
    provenance = read_json("answer_key.json")
    profile_id = persona["id"]
    if profile_id != topics["user_id"] or profile_id != provenance["user_id"]:
        raise ValueError("Dataset profile IDs differ.")
    chats = root / "seed_chats" / profile_id / "extracted-markdowns"
    groups = {}
    for metadata in topics["topics"]:
        topic = metadata["topic"]
        branch = "medical" if metadata["is_medical"] else "non_medical"
        progression = persona[branch]["progressions"][topic]
        stages = []
        rows = zip(
            progression["stages"], progression["stage_timeline"],
            provenance["stage_sources"][topic], strict=True,
        )
        for index, (text, timeline, citations) in enumerate(rows):
            if text != citations["stage"]:
                raise ValueError(f"Provenance mismatch in {topic}, stage {index + 1}.")
            stages.append(Stage(
                f"{profile_id}:{topic}:{index}", topic, index, text,
                conversations=tuple(read_conversation(chats / name) for name in citations["sessions"]),
                **timeline,
            ))
        if len(stages) != metadata["stages"]:
            raise ValueError(f"Stage count mismatch in {topic}.")
        groups[topic] = stages
    return profile_id, groups


def load_conversation_topics(root=DATA_ROOT):
    """Index chats by their source date and single assigned domain."""
    from collections import defaultdict
    from datetime import date

    provenance = json.loads((root / "answer_key.json").read_text(encoding="utf-8"))
    chats = root / "seed_chats" / provenance["user_id"] / "extracted-markdowns"
    by_day = defaultdict(list)
    for filename, topic in provenance["session_topics"].items():
        if topic != "Noise":
            day = date.fromisoformat(read_conversation(chats / filename).date)
            by_day[day].append(topic)
    return dict(by_day)
