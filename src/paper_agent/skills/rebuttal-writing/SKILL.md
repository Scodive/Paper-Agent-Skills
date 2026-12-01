---
name: rebuttal-writing
description: Prepare point-by-point responses to academic reviews using the supplied manuscript and completed evidence, tracking unanswered questions and proposed experiments separately.
metadata:
  version: "2.0.0"
---

# Evidence-based rebuttal

Run from the paper's working directory. Set `SKILL_DIR` to the installed skill
directory. The example uses the default project-local layout. Reuse the shared
Python 3.10+ environment if its dependencies are already installed.

```bash
SKILL_DIR=.agents/skills/rebuttal-writing
python3 -m venv .paper-agent-venv
.paper-agent-venv/bin/python -m pip install -r "$SKILL_DIR/scripts/requirements.txt"
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" --help
```

Export the paper and reviews for the host agent.

```bash
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" rebuttal --paper paper.md --reviews reviews.txt --out runs/rebuttal-01
```

Read all inputs and write `rebuttal.md` and `actions.json` in the exported
directory. From a source checkout, use `python3 src/main.py` as the runner.
Installing the Python package also provides the `paper-agent` command.

- Split reviews into individual points. Assess misunderstanding, valid flaw,
  missing evidence, experiment request and presentation issue on their merits.
- Link factual responses to manuscript lines and actual supplied evidence.
- Track actions as proposed, not_run, completed or verified. Never describe an
  experiment as performed or a manuscript change as applied until it exists.
- When new results are supplied, use the academic revision workflow to check
  result consistency. A rebuttal example is not experimental evidence.
- Acknowledge genuine limitations and state what the evidence cannot resolve.
- Keep replies specific and professional. Do not invent reviewer score changes
  or promise that a response will reverse a decision.
- Check the current venue/year response rules before choosing length or format.
