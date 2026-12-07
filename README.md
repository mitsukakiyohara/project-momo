# Project Momo

A local Dash and Dash Cytoscape prototype for inspecting and revising how a
system represents a user. It uses the supplied synthetic persona, syn-001.

## Run locally

Install Python 3.10 or newer, extract the archive, and open a terminal in the
`project-momo` folder.

```sh
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux,
or `.venv\Scripts\Activate.ps1` in Windows PowerShell. Then run:

```sh
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:8050/>. Press Ctrl+C in the terminal to stop the server.
Once dependencies are installed, the application runs locally without an
internet connection.

## Sidebar layout

Drag either sidebar’s inner edge to change its width. From the keyboard,
focus the divider and use the arrow keys, or use Home and End to reach its
current limits. Select **Topics** or **Stage details** to collapse or expand
that sidebar. The panels keep their widths while you navigate. Narrow
screens stack the panels and use the same collapse controls.

## Explore and edit

- Choose one of the six domains around **You** to open its memory graph.
  Select a stage node or use the sidebar to read its full description and
  cited chat dates. **Back to Overview** returns to **You**.
- Scroll the timeline horizontally or use **Earlier** and **Later** to explore
  a rolling 60-day window. **All dates** clears the window. The daily frequency bars
  count distinct cited conversations by date and domain.
- Within the window, the overview shows how many stages match each domain
  and dims domains with no matches. Domain graphs show any stage with at least
  one cited conversation in the window. A selected stage that moves outside
  the window stays in the details panel with a notice.
- Expand a cited conversation to read its original transcript. Citations
  point to whole chats, and dates come from the cited conversations.
- Select **Edit** to revise the full description, then **Save** or **Cancel**.
  Save or cancel an open draft before selecting a different stage.
- Saved revisions update the details, the sidebar preview, and the graph
  label. Edited labels use up to three words extracted from the revised
  description. Edited nodes have a dashed outline. **Reset to Original** restores
  the selected stage's authored wording.
- Scroll to zoom, drag the canvas to pan, and drag a node to reposition it.
  **Reset layout & zoom** restores the current graph’s starting positions and zoom
  without clearing saved revisions.

## Data and scope

The included `synthetic-data/syn-001/` files are unchanged from the sample
archive. Stage text and topic membership come from `persona.json`, topic
order and counts from `topics.json`, and citations from `answer_key.json`
and the referenced Markdown files. Graph edges show profile and domain membership. Stage ring slots are stable
and independent of chronological order. Original short labels are curated in
`graph.py` separately from the source text. The timeline uses the dates of
actual cited chats, including separate dates for a stage that cites two
chats. These dates do not establish when the AI held a memory. Noise chats
and profile-level descriptions are outside the graph.

Saved revisions are stored separately in the browser's session storage, keyed
by profile ID, topic, and zero-based stage index. They survive a reload in the
same tab but are temporary and are not synchronized across browser sessions.
Closing the tab normally ends the session. Topic membership, chronology, and
citations continue to come from the original dataset. Dragged positions and
drafts are also temporary and are reset on reload. The stage ID convention is
intended for this fixed snapshot of the dataset.

`dataset.py` loads and validates source associations, `graph.py` specifies
graph elements and styling, `timeline.py` builds the daily frequency strip, and
`app.py` handles the Dash interface and editing.
The browser asset `assets/graph.js` uses the single Cytoscape instance exposed
by the pinned Dash Cytoscape version to update the graph without replacing
positions users have dragged.

## Conversation counts and summaries

The frequency strip counts each conversation file once using its single
domain assignment in `answer_key.json` and its Markdown conversation date.
The overview stacks domain colors by day. A domain view shows only that
domain’s conversations, with the same date positions and height scale.
Unassigned `Noise` chats are excluded. Hover a bar for its date and counts.
The bars share the horizontal scroll track with the timeline labels, so
the visible dates move together and the full history stays accessible.

In the overview, domain node diameter is `26 × sqrt(stage count)` in graph
units, so positive circle areas are proportional to matching stage counts.
Zero-count domains use a dimmed 18-unit marker. The ring positions stay fixed
as counts change. Hover a domain for its exact stage count.

The all-dates persona view draws on the dataset's profile introduction and
curated stage descriptions. With all dates selected and no relevant revisions,
a domain shows its supplied journey summary. A filtered or revised view uses
manually curated clauses for the first and last unedited stage in view per
domain, plus verbatim text from visible saved revisions. These are selective
summaries rather than exhaustive accounts. A window with no matching stages
shows an insufficient-information message. No external model call is used.
Select **Back to Domain Summary** from a stage to return to the narrative.

## People profiles

The People panel follows the selected domain and timeline window, including
when a stage is open. These are derived profiles for the supplied synthetic
persona. The dataset has a prose relationship table, names in chat and
stage text, and stage-to-chat citations. It has no structured person
records or person-to-conversation links.

`people.py` keeps a separate, persona-specific roster based on the prose
table plus Priya, who is explicitly named in the wedding data. Case-insensitive
whole-name matching uses a handful of documented aliases for recurring
references like “my dad.” It skips pronouns and ambiguous roles such as
“my doctor,” and it cannot discover new names or distinguish two people
who share the same matched name. Indirect references may be missed.

Counts include each cited chat once per person when at least one **User**
message matches a name or alias. They do not measure real-world interactions.
Each match retains the chat filename, date, title, domain and first matching
excerpt. Weekly bars use Monday-based bins clipped to the selected dates.
Chat and stage evidence are separate. A stage that crosses the window
boundary contributes only its matching in-window chats until all its source
dates are in scope. A person may consequently have stage evidence but zero
counted chats.

The card describes recent matching chat contexts and shows a labeled stage
excerpt when available. A matching saved revision takes precedence over the
original stage text and never changes the chat counts. This is an extractive
summary of available evidence, with no external model or inferred personality
traits. The panel explains when mentions or stage evidence are insufficient.
