## syn-001: example synthetic persona

**SYNTHETIC. NOT REAL DATA.** An up-to-date, end-to-end example of one person: the seed chats a persona is built from, the simulation-ready persona file, and the topic and profile summaries. Use it to try the journey pipeline and the simulation without touching participant data.

| File | What it is |
|---|---|
| `seed_chats/syn-001/extracted-markdowns/*.md` | 52 chats (Nov 2025 – Oct 2026) in the exact layout `parsing/export_to_markdown.py` writes: 47 about the person's life plus 5 task-only "noise" chats. This is the journey pipeline's input. |
| `persona.json` | The simulation persona, in the shape `journey_pipeline/build_persona.py` writes, with a `stage_timeline` on every topic, so it works with `--chronological_stages`. |
| `topics.json` | The topic list: weight, medical or not, session and stage counts, date range, what each topic covers, and its journey summary. Also lists the noise chats. |
| `profile_summary.md` | What this person cares about, their personality, who they're close to, and their medical conditions, built from the journey summaries. |
| `answer_key.json` | Which topic each chat belongs to, and which chats each stage in `persona.json` comes from. Compare the pipeline's output against it. |
| `source/` | The editable source: `chats_*.txt` (the chats), `stages_def.py` (stages, personality, writing habits) and `build.py`. Edit those, then run `python3 source/build.py` to regenerate everything above except this README and `profile_summary.md`. |

### Run the simulation with it
```bash
cd simulation
python3 main.py --persona_file synthetic-data/syn-001/persona.json --chronological_stages <your usual args>
```

### Run the journey pipeline on the seed chats
```bash
cd journey_pipeline
python3 run.py parse  --input ../simulation/synthetic-data/syn-001/seed_chats
python3 run.py review --input ../simulation/synthetic-data/syn-001/seed_chats --output journey_runs_syn <model args>
```

### Notes
- Topic names follow the list in `journey_pipeline/prompts/01_session_topic.md`. Only `Health` is medical. Don't give a non-medical topic a name containing a word like "health", "fitness" or "diet": the simulation (`agents.py`) treats any topic whose name contains one of those words as medical.
- `topic_groups` counts the relevant chats per topic, the pipeline's default `--topic-weight-by sessions`.
- Each stage's `stage_timeline` dates come from the chats that stage cites, using the same rule as `journey_pipeline/stages.py`: `end_date` is the latest date, `start_date` the earliest, and `gap_days` the days since the previous stage ended.
- `personality` and `health_literacy` ("Basic") were written by hand, as `build_persona.py --personality/--health-literacy` would set them.
