"""Local, source-grounded narrative extracts keyed to the synthetic stages."""
import json

# Short clauses curated from the original stage text, in source stage order.
CLAUSES = {
    "Health": (
        "learning of a prediabetes result", "struggling to sleep after closing shifts",
        "wondering whether nighttime symptoms might be panic attacks",
        "noticing persistent thirst and blurry vision", "starting metformin after a type 2 diabetes diagnosis",
        "switching medication formulations after side effects", "starting weekly video therapy",
        "seeing lower morning glucose after changes in routine", "seeing A1C fall to 6.6",
        "seeing morning glucose rise again during a stressful week",
    ),
    "Work": (
        "working as a sous chef and being offered a management role",
        "taking a salaried kitchen manager role with long hours",
        "covering the line after two cooks quit", "working brunch shifts after your dad’s stroke",
        "asking for Mondays off for appointments", "considering a college culinary instructor opening",
        "teaching a knife-skills demo at an interview", "weighing a college instructor offer",
        "giving notice and offering to train your replacement", "finishing your first week of teaching",
    ),
    "Family": (
        "cooking Christmas Eve dinner for the family", "supporting your family after your dad’s stroke",
        "coordinating visits during inpatient rehab", "helping when rehab moved home",
        "arguing with Marco about caregiving", "worrying about your dad driving again",
        "sharing caregiving after reconciling with Marco", "hearing your dad thank you both at his birthday",
    ),
    "Relationships": (
        "preparing to move in with Alexis", "navigating work habits at home",
        "trying to reconnect after Alexis said she felt like a roommate", "being asked to be Dev’s best man",
        "agreeing on phone-free Sundays with Alexis", "giving a wedding speech and feeling close to Alexis",
        "balancing hopes for marriage with money worries",
    ),
    "Finance": (
        "trying to repay credit-card debt", "using savings to help pay rehab bills",
        "facing high costs for test strips", "waiting for Marco to repay a loan",
        "comparing lower take-home pay with better benefits",
        "paying down debt and planning an emergency fund",
    ),
    "Hobbies": (
        "unwinding with sourdough baking", "losing a sourdough starter after a break",
        "taking your dad fishing after his stroke", "experimenting with rye sourdough",
        "planning a family fishing trip",
    ),
}


def supplied_summaries(root):
    profile = (root / "profile_summary.md").read_text(encoding="utf-8")
    introduction = profile.split("## Who you are\n", 1)[1].split("\n## ", 1)[0].strip()
    topics = json.loads((root / "topics.json").read_text(encoding="utf-8"))
    return introduction, {item["topic"]: item["journey_summary"] for item in topics["topics"]}


def contextual_summary(groups, domain, window, edits, supplied):
    visible = {
        topic: [stage for stage in stages if not window or any(
            window[0] <= chat.date <= window[1] for chat in stage.conversations
        )]
        for topic, stages in groups.items() if not domain or topic == domain
    }
    if not any(visible.values()):
        return "Insufficient information", [
            "No stages cite a conversation in this period, so a narrative summary is unavailable."
        ]

    revised = [stage for stages in visible.values() for stage in stages if stage.id in edits]
    introduction, journeys = supplied
    if not window and not revised and domain:
        return "Dataset journey summary · Full history", [journeys[domain]]

    paragraphs = []
    clauses = []
    for topic, stages in visible.items():
        originals = [stage for stage in stages if stage.id not in edits]
        if originals:
            first = CLAUSES[topic][originals[0].index]
            last = CLAUSES[topic][originals[-1].index]
            phrase = first if first == last else f"{first} and {last}"
            clauses.append(f"In {topic.lower()}, the stages describe you as {phrase}.")
    if clauses:
        if domain and len(visible[domain]) == 1 and not revised:
            paragraphs.append("Only one stage supports this period’s summary. " + clauses[0])
        else:
            paragraphs.extend(" ".join(clauses[i:i + 3]) for i in range(0, len(clauses), 3))
    if revised:
        paragraphs.extend(
            f"Your revision in {stage.topic} describes this as “{edits[stage.id]}”"
            for stage in revised
        )
    if not window and not revised:
        return "Dataset profile and stage-based synthesis · Full history", [introduction, *paragraphs]
    return "Derived from the stages in view", paragraphs
