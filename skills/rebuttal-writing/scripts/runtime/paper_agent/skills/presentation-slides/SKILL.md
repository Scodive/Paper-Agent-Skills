---
name: presentation-slides
description: Turn a supplied research paper into a source-linked slide storyboard and speaker notes for a lab meeting or conference presentation.
metadata:
  version: "2.0.0"
---

# Research presentation storyboard

Run from the paper's working directory. Set `SKILL_DIR` to the installed skill
directory. The example uses the default project-local layout. Reuse the shared
Python 3.10+ environment if its dependencies are already installed.

```bash
SKILL_DIR=.agents/skills/presentation-slides
python3 -m venv .paper-agent-venv
.paper-agent-venv/bin/python -m pip install -r "$SKILL_DIR/scripts/requirements.txt"
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" --help
```

Export the paper for the host agent.

```bash
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" slides --paper paper.pdf --out runs/slides-01
```

Read the exported manuscript and write `storyboard.md` with slide titles,
messages, source locators and speaker notes. From a source checkout, use
`python3 src/main.py` as the runner. Installing the Python package also
provides the `paper-agent` command.

- Derive the narrative from the actual problem, insight, method, evidence and
  limitations. Do not infer acceptance or oral status from the task request.
- Choose length and timing for the stated audience and presentation slot;
  when unspecified, record the timing assumption.
- For each scientific claim and chosen figure, cite a manuscript page or line.
  Identify existing figures to reuse rather than fabricating experimental visuals.
- Keep chart units, baseline names, uncertainty and dataset/split qualifiers.
- Use a clear visual focus when it helps. Avoid mandatory word counts or a fixed
  slide count when equations, comparisons or methods require another layout.
- Flag missing evidence and required figure assets before final deck production.
