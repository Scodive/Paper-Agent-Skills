# Paper-Agent-Skills

Evidence-aware research writing skills for AI agents. Revise a manuscript against supplied experiment records and references, with traceable suggestions, focused edits, and validation reports.

Includes **academic paper revision**, **rebuttal preparation**, and **presentation storyboarding**. The host agent performs the review; bundled Python tools package the evidence and validate edits. The tools require no model API key.

Available in the [skills.sh directory](https://skills.sh/scodive/paper-agent-skills).

## Installation

From the directory containing your paper, install the skills with Node.js and set up Python 3.10+ for the bundled tools.

```bash
npx skills add Scodive/Paper-Agent-Skills --agent universal --skill '*' --copy --yes
SKILL_DIR=.agents/skills/academic-paper-writing
python3 -m venv .paper-agent-venv
.paper-agent-venv/bin/python -m pip install -r "$SKILL_DIR/scripts/requirements.txt"
.paper-agent-venv/bin/python "$SKILL_DIR/scripts/paper_agent.py" --help
```

All three skills share this Python environment. The final command displays the available commands.

### As a DeepSeek Harness (dsh) plugin

The same three skills also ship as a DSH plugin bundle, which registers them as a bundled skill provider in the model's skill catalog:

```bash
dsh plugin --profile web add dsh-paper-agent-skills
```

Either installation path works. The plugin bundle requires DSH 0.2.1 or newer and needs no build step.

## Usage

Open an agent session in the same directory and ask it to revise your paper.

> Use academic-paper-writing to revise paper.tex against results.csv and references.bib. Use .paper-agent-venv/bin/python. Complete preparation, full-text review, edit application, and checks. Save the run to runs/review-01 and retain unresolved evidence gaps.

Open `runs/review-01/results/` for the revised manuscript (`revised.md` or `revised.tex`), recommendations (`suggestions.md`), exact edits (`changes.diff`) and check report (`checks.md`). [Supported input formats](docs/input-formats.md)

## See a revision

In a synthetic DSH run, the experiment log recorded 93% validation accuracy and listed the robustness ablation as planned. [Experiment records](examples/revision/results.csv) · [Full DSH response](validation/dsh-response.json)

| Before | After |
| --- | --- |
| The proposed method achieves 98% accuracy on the DemoSet test split. | The proposed temperature-scaled method achieves 93% accuracy on the DemoSet validation split. |
| The robustness ablation confirms consistent gains. | The robustness ablation is planned but has not been run, so no robustness result is reported. |

## Validation

| Evaluation | Observed result |
| --- | --- |
| [Local engineering checks](validation/engineering.json) | 50/50 tests passed, including condition mismatches and unresolved claims. All 9 invalid response scenarios were rejected. |
| Fixed-response replay | Mechanical findings fell from 5 to 0. The report retained 2 pending suggestions and 1 unresolved claim. |
| [DSH paper revision](validation/dsh.json) | One synthetic manuscript, 6 edits, 3 pending suggestions. |
| [DSH rebuttal](validation/rebuttal/rebuttal.md) | All 3 reviewer requests addressed with manuscript line references. The [action list](validation/rebuttal/actions.json) preserves the unrun ablation. |

These runs document behavior on one synthetic case. Writing quality and scientific correctness require independent evaluation. The slide skill has loading and task-export coverage. [Methodology and distribution checks](docs/validation.md)

## Development

```bash
python3 -m pip install -e '.[collection]'
python3 scripts/build_skill_bundles.py --check
python3 scripts/validate_release.py --out output/validation.json
```

For a local output preview: `python3 examples/revision/demo.py --out output/demo-01`. This replays a pre-authored synthetic review. Source workflows and additional commands are documented in the [detailed guide](docs/advanced-usage.md).

MIT License. Collected papers retain their original licenses. Experimental records are not reproduced, references are not independently verified, and PDF layout is not preserved by the tools.
