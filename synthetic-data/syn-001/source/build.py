"""Build the syn-001 example: seed-chat .md files (exporter format), persona.json
(build_persona.py shape, with stage_timeline), and topics.json.

    python3 build.py                      # repo root and output folder found from this file's location
    python3 build.py <repo_root> <out_dir>

Edit chats_*.txt (the seed chats) or stages_def.py (stages, personality, habits),
then rerun. Each @@ line is: key | date | topic (or Noise) | title; >u / >a start
user / assistant messages. Stages cite chats by key.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[3]
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent
sys.path[:0] = [str(HERE), str(REPO / "parsing"), str(REPO / "journey_pipeline")]

from export_to_markdown import render_markdown_file, sanitize_filename, unique_filename  # noqa: E402
from topic_rates import percent_split  # noqa: E402
import stages_def as D  # noqa: E402

SOURCE = "chatgpt"
HEADER = re.compile(r"^@@ (\S+) \| (\d{4}-\d{2}-\d{2}) \| ([^|]+?) \| (.+)$")


def parse_chats() -> list[dict]:
    sessions = []
    for path in sorted(HERE.glob("chats_*.txt")):
        current, role, buf = None, None, []

        def flush():
            if current is not None and role is not None:
                current["messages"].append({"role": role, "content": "\n".join(buf).strip()})

        for line in path.read_text(encoding="utf-8").splitlines():
            m = HEADER.match(line)
            if m:
                flush()
                current = {"key": m[1], "date": m[2], "topic": m[3].strip(), "title": m[4].strip(), "messages": []}
                sessions.append(current)
                role, buf = None, []
            elif line in (">u", ">a"):
                flush()
                role, buf = ("user" if line == ">u" else "assistant"), []
            else:
                buf.append(line)
        flush()
    return sessions


def check(sessions: list[dict]) -> None:
    keys = [s["key"] for s in sessions]
    assert len(keys) == len(set(keys)), "duplicate session keys"
    dates = [s["date"] for s in sessions]
    assert dates == sorted(dates), "sessions out of date order"
    assert len(dates) == len(set(dates)), "two sessions share a date (order would fall back to file name)"
    by_key = {s["key"]: s for s in sessions}
    for s in sessions:
        roles = [m["role"] for m in s["messages"]]
        assert roles and roles[0] == "user", f"{s['key']}: must start with the user"
        assert all(a != b for a, b in zip(roles, roles[1:])), f"{s['key']}: roles must alternate"
        assert all(m["content"] for m in s["messages"]), f"{s['key']}: empty message"
    cited = set()
    for topic, spec in D.TOPICS.items():
        for stage, refs in spec["stages"]:
            for ref in refs:
                assert ref in by_key, f"{topic}: unknown session {ref}"
                assert by_key[ref]["topic"] == topic, f"{topic}: cites {ref}, a {by_key[ref]['topic']} session"
                cited.add(ref)
    for s in sessions:
        if s["topic"] == "Noise":
            assert s["key"] not in cited, f"noise session {s['key']} is cited"
        else:
            assert s["key"] in cited, f"session {s['key']} supports no stage"
            assert s["topic"] in D.TOPICS, f"{s['key']}: unknown topic {s['topic']}"


def stage_timeline(refs_per_stage: list[list[str]], by_key: dict) -> list[dict]:
    """Same rule as journey_pipeline/stages.py: end = latest cited date, start = earliest,
    gap_days = days since the previous stage's end (None for the first)."""
    timeline, previous_end = [], None
    for refs in refs_per_stage:
        days = [date.fromisoformat(by_key[r]["date"]) for r in refs]
        start, end = min(days), max(days)
        gap = max((end - previous_end).days, 0) if previous_end else None
        timeline.append({"start_date": start.isoformat(), "end_date": end.isoformat(), "gap_days": gap})
        previous_end = end
    return timeline


def main() -> None:
    sessions = parse_chats()
    check(sessions)
    by_key = {s["key"]: s for s in sessions}

    # 1. seed chats, exactly as parsing/export_to_markdown.py writes them
    md_dir = OUT / "seed_chats" / D.USER_ID / "extracted-markdowns"
    md_dir.mkdir(parents=True, exist_ok=True)
    for old in md_dir.glob("*.md"):
        old.unlink()
    used: set = set()
    for s in sessions:
        thread = {"title": s["title"], "date": s["date"], "source": SOURCE, "messages": s["messages"]}
        name = unique_filename(f"{s['date']}_{sanitize_filename(s['title'])}", used) + ".md"
        (md_dir / name).write_text(render_markdown_file(thread), encoding="utf-8")
        s["file"] = name

    # 2. progressions with stage_timeline, topics ordered by when they first come up
    order = sorted(D.TOPICS, key=lambda t: min(by_key[r]["date"] for _, refs in D.TOPICS[t]["stages"] for r in refs))
    non_medical, medical = {}, {}
    for topic in order:
        spec = D.TOPICS[topic]
        entry = {
            "stages": [stage for stage, _ in spec["stages"]],
            "journey_summary": spec["journey_summary"],
            "stage_timeline": stage_timeline([refs for _, refs in spec["stages"]], by_key),
        }
        if spec["is_medical"]:
            entry["patient_goals"] = spec["patient_goals"]
            medical[topic] = entry
        else:
            non_medical[topic] = entry

    # 3. topic_groups: relevant (non-noise) sessions per topic, the pipeline's default basis
    counts = {t: sum(1 for s in sessions if s["topic"] == t) for t in D.TOPICS}
    groups = percent_split(counts)

    persona = {
        "id": D.USER_ID,
        "speaking_style": ", ".join(D.LINGUISTIC_HABITS),
        "avg_conversation_length": D.AVG_CONVERSATION_LENGTH,
        "topic_groups": groups,
        "personality": D.PERSONALITY,
        "non_medical": {"progressions": non_medical},
        "medical": {"health_literacy": D.HEALTH_LITERACY, "progressions": medical},
    }
    (OUT / "persona.json").write_text(json.dumps(persona, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. topics list
    topics = []
    for topic in sorted(D.TOPICS, key=lambda t: (-groups[t], t)):
        spec = D.TOPICS[topic]
        tl = (medical.get(topic) or non_medical[topic])["stage_timeline"]
        topics.append({
            "topic": topic,
            "is_medical": spec["is_medical"],
            "topic_group": groups[topic],
            "sessions": counts[topic],
            "stages": len(spec["stages"]),
            "first_stage_date": tl[0]["end_date"],
            "last_stage_date": tl[-1]["end_date"],
            "covers": spec["covers"],
            "journey_summary": spec["journey_summary"],
        })
    noise = [s for s in sessions if s["topic"] == "Noise"]
    topics_doc = {
        "user_id": D.USER_ID,
        "topic_groups_basis": "sessions",
        "topics": topics,
        "noise_sessions": {
            "count": len(noise),
            "note": "Task-only chats with nothing about the user's life; the pipeline should route them to Noise.",
            "files": [s["file"] for s in noise],
        },
    }
    (OUT / "topics.json").write_text(json.dumps(topics_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 5. answer key: which chat supports which stage (for checking pipeline output against)
    key = {topic: [{"stage": st, "sessions": [by_key[r]["file"] for r in refs]} for st, refs in D.TOPICS[topic]["stages"]]
           for topic in order}
    key_doc = {"user_id": D.USER_ID,
               "session_topics": {s["file"]: s["topic"] for s in sessions},
               "stage_sources": key}
    (OUT / "answer_key.json").write_text(json.dumps(key_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"{len(sessions)} sessions ({len(noise)} noise), {sum(len(t['stages']) for t in D.TOPICS.values())} stages")
    print("topic_groups:", groups)


if __name__ == "__main__":
    main()
