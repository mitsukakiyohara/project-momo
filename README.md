# Project MoMo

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

## Explore and edit

- Select a topic to focus its lane and open its stage list. Select a stage in
  the list or click its node to read the full description and cited chat dates.
- Expand a cited conversation to read its original transcript. Citations
  point to whole chats, and dates come from the cited conversations.
- Select **Edit** to revise the full description, then **Save** or **Cancel**.
  Save or cancel an open draft before selecting a different stage.
- Saved revisions update the details, the sidebar preview, and the graph
  label. Edited nodes have a dashed outline. **Reset to Original** restores
  the selected stage's authored wording.
- Scroll to zoom, drag the canvas to pan, and drag a node to reposition it.
  **Reset layout & zoom** restores the starting positions and overview
  without clearing saved revisions.

## Data and scope

The included `synthetic-data/syn-001/` files are unchanged from the sample
archive. Stage text and topic membership come from `persona.json`, topic
order and counts from `topics.json`, and citations from `answer_key.json`
and the referenced Markdown files. Graph edges connect adjacent stages in the
same topic. Lane spacing expresses order. Noise chats and profile-level
descriptions are outside the graph.

Saved revisions are stored separately in the browser's session storage, keyed
by profile ID, topic, and zero-based stage index. They survive a reload in the
same tab but are temporary and are not synchronized across browser sessions.
Closing the tab normally ends the session. Topic membership, chronology, and
citations continue to come from the original dataset. Dragged positions and
drafts are also temporary and are reset on reload. The stage ID convention is
intended for this fixed snapshot of the dataset.

`dataset.py` loads and validates source associations, `graph.py` specifies
graph elements and styling, and `app.py` handles the Dash interface and editing.
The browser asset `assets/graph.js` uses the single Cytoscape instance exposed
by the pinned Dash Cytoscape version to update the graph without replacing
positions users have dragged.
