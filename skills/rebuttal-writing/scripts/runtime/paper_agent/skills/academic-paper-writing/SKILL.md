---
name: academic-paper-writing
description: Revise academic manuscripts using supplied experiment records and bibliography, with anchored suggestions, exact edits and evidence checks. Also plan outlines and drafts with missing results explicitly marked.
metadata:
  version: "2.0.0"
  author: Paper-Agent
---

# Evidence-aware academic writing

Use real manuscript text, experiment records and bibliography as the working
materials. Preserve supported technical content and separate hypotheses, planned
experiments, user-reported results and independently verified evidence.

## Standalone installation

Run from the paper's working directory. Set `SKILL_DIR` to the installed skill
directory. The example uses the default project-local layout. Reuse the shared
Python 3.10+ environment if its dependencies are already installed.

```bash
SKILL_DIR=.agents/skills/academic-paper-writing
python3 -m venv .paper-agent-venv
.paper-agent-venv/bin/python -m pip install -r "$SKILL_DIR/scripts/requirements.txt"
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" --help
```

## Revision workflow

Read [the revision contract](references/revision.md) and prepare a review package.

```bash
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" prepare --paper paper.tex --experiments results.csv --references refs.bib --out runs/review-01
```

Read the generated `agent_task.md`, complete `manuscript.txt`, all chunks and
`materials.json`. Write `response.json` to the run directory following
`response.schema.json`, then apply the edits and inspect the report.

```bash
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" apply --run runs/review-01 --response runs/review-01/response.json
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" check --run runs/review-01
```

The host agent performs the review and writing. From a source checkout, use
`python3 src/main.py` as the runner. Installing the Python package also provides
the `paper-agent` command.

- Anchor suggestions and claim assessments to original lines and evidence IDs.
- Make focused edits; retain notation, methods and supported conclusions.
- Do not invent experiments, numeric outcomes, citations or completed revisions.
- Bibliographic metadata alone cannot establish source support. Read the source
  excerpt or mark the claim as needing evidence; a matching key is insufficient.
- Check whether evidence uses the same method, dataset, split, metric and units.
  A matching number alone cannot establish support or statistical significance.
- Treat writing patterns as contextual examples, never mandatory contribution
  counts, sentence lengths, or guarantees of publication quality.
- Conference requirements must include venue, year, track, submission stage and
  official source. Do not rely on a timeless page-limit table.

## Planning without completed evidence

`outline --idea "..." --out runs/outline-01` and `draft --outline outline.json
--out runs/draft-01` export host-agent tasks. Leave results null or visibly marked
`[NEEDS_EVIDENCE]`. These are planning artifacts, not evidence of completed work.
