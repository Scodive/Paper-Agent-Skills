"""Conservative mechanical checks, never a scientific acceptance decision."""

import re

from .materials import citations

NUMBER = re.compile(r"(?<![\w.])-?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?(?:\s*\\?%)?")
RESULT_WORDS = re.compile(
    r"\b(achiev\w*|accuracy|bleu|f1|auc|outperform\w*|improv\w*|latency|speedup|result\w*|score\w*)\b"
    r"|准确率|提升|超过|实验结果|达到|延迟|得分|优于", re.I)
STRONG = re.compile(r"\b(state.of.the.art|significantly|proves?|guarantees?|all datasets|always)\b"
                    r"|显著|所有数据集|证明了|保证", re.I)

# Compare conditions within a single assertion. Cross-sentence references and
# multi-value tables need a human or host-agent reading.
CLAUSE_BREAK = re.compile(r"[;；。!?！？]|\.(?=\s|$)|\b(?:whereas|while|versus|vs\.?|"
                          r"compared (?:with|to)|(?:higher|lower|better) than|outperforming|but)\s+"
                          r"|,\s*(?=(?:no|not|without)\b)", re.I)
NON_ASSERTION = re.compile(r"\b(?:no|not|never|without|if|whether|hypothetical|"
                           r"planned|targeting|target|would|could|rather than|instead of)\b", re.I)
CONDITION_FIELDS = ("method", "dataset", "split", "metric")
SPLIT_ALIASES = {"training": "train", "testing": "test", "val": "validation"}
METRIC_ALIASES = {"acc": "accuracy", "f1 score": "f1"}
COMMON_METRICS = {"accuracy", "precision", "recall", "f1", "bleu", "auc", "latency", "throughput"}
NAMED_DATASET = re.compile(
    r"(?i:\bon\s+(?:the\s+)?)"
    r"(?P<name>[A-Z][\w.-]*?)\s+(?i:dataset|benchmark|(?:training|train|test|validation)\s+(?:split|set))\b")
LABELED_CONDITION = re.compile(r"\b(method|dataset|split|metric)\s*[:=]\s*([\w-]+)", re.I)


def numbers(text):
    # Citation keys, numeric citation markers and heading ordinals are identifiers,
    # not newly asserted measurements. TeX escaped percent is a percent unit.
    text = re.sub(r"\\cite[A-Za-z]*\*?(?:\s*\[[^\]]*\])*\s*\{[^}]*\}", "", text)
    text = re.sub(r"(?<![\w@])@[A-Za-z0-9][A-Za-z0-9_.:/-]*", "", text)
    text = re.sub(r"\[\d+(?:\s*,\s*\d+)*\]", "", text)
    text = re.sub(r"(?m)^(\s*#{1,6}\s+)\d+(?:\.\d+)*[.)]?\s+", r"\1", text)
    return [re.sub(r"\s+", "", m[0]).replace("\\%", "%") for m in NUMBER.finditer(text)]


def allowed_values(experiment):
    if experiment.get("status") != "completed" or experiment.get("value") is None:
        return set()
    value = float(experiment["value"])
    values = {(value, False)}
    unit = experiment.get("unit", "").lower()
    if unit in {"percent", "%"}:
        values = {(value, True)}
    elif unit in {"fraction", "ratio"}:
        values |= {(value * 100, True)}
    return values


def numeric_value(token):
    return float(token.rstrip("%")), token.endswith("%")


def numeric_match(token, experiment):
    value, percent = numeric_value(token)
    return any(percent == pct and abs(value - candidate) <= max(1e-9, abs(candidate) * 1e-9)
               for candidate, pct in allowed_values(experiment))


def _condition_key(field, value):
    name = re.sub(r"[\s_-]+", " ", value.strip().casefold())
    if field == "split":
        name = re.sub(r"\s+(?:set|split|partition)$", "", name)
        return SPLIT_ALIASES.get(name, name)
    if field == "metric":
        return METRIC_ALIASES.get(name, name)
    return name


def _condition_patterns(experiments):
    patterns = {}
    for field in CONDITION_FIELDS:
        names = {_condition_key(field, row[field]) for row in experiments if row.get(field)}
        if field == "split":
            names.update(("test", "validation", "train", *SPLIT_ALIASES))
        if field == "metric":
            names.update(COMMON_METRICS, METRIC_ALIASES)
        terms = [r"[\s_-]+".join(map(re.escape, name.split()))
                 for name in sorted(names, key=len, reverse=True) if name]
        if terms:
            patterns[field] = re.compile(r"(?<!\w)(?:" + "|".join(terms) + r")(?!\w)", re.I)
    return patterns


def _explicit_conditions(clause, patterns):
    mentions = {field: set() for field in CONDITION_FIELDS}
    for field, name in LABELED_CONDITION.findall(clause):
        field = field.lower()
        mentions[field].add(_condition_key(field, name))
    mentions["dataset"].update(_condition_key("dataset", m["name"]) for m in NAMED_DATASET.finditer(clause))
    for field, pattern in patterns.items():
        for match in pattern.finditer(clause):
            name = _condition_key(field, match[0])
            if field == "split" and name in {"test", "train", "validation"}:
                # A statistical test or a test-time algorithm is not a partition.
                prefix, suffix = clause[:match.start()], clause[match.end():]
                if re.search(r"\b(?:statistical|significance|hypothesis)\s+$", prefix, re.I):
                    continue
                if not (re.search(r"\b(?:on|during|from|in|for)\s+(?:the\s+)?$", prefix, re.I)
                        or re.match(r"[\s_-]+(?:splits?|sets?|partition|data|accuracy|score|results?|"
                                    r"performance|precision|recall|f1|auc)\b", suffix, re.I)):
                    continue
            mentions[field].add(name)
    return {field: next(iter(values)) for field, values in mentions.items() if len(values) == 1}


def _measurement_clauses(line, metric_pattern):
    line = re.sub(r"^\s*\d+(?:\.\d+)*\.\s+", "", line)  # section/list ordinals
    # In "Compared with the baseline, we achieve 93%", the baseline is the
    # comparator, not the method to which the 93% belongs.
    line = re.sub(r"(^\s*(?:compared (?:with|to)|relative to|unlike|against)\b[^,;]*),",
                  r"\1;", line, flags=re.I)
    for clause in CLAUSE_BREAK.split(line):
        # Strip identifiers for numeric extraction, but retain them when reading
        # conditions (e.g. CIFAR-100 is a dataset, not a measurement of 100).
        context = re.sub(r"\b[A-Za-z][A-Za-z0-9]*(?:[-−–]\d+)+\b", "", clause)
        context = re.sub(r"\(\d+\)", "", context)
        if ")" in context or ";" in line:
            context = re.sub(r"\b(?:18|19|20)\d{2}[a-z]?\b", "", context)
        tokens = numbers(context)
        if tokens and (RESULT_WORDS.search(line) or metric_pattern.search(clause)
                       or any(t.endswith("%") for t in tokens)):
            yield clause, tokens


def check_manuscript(text, experiments, references, *, line_evidence=None):
    known = {r["id"] for r in references}
    used = citations(text)
    findings = []
    numeric = []
    patterns = _condition_patterns(experiments)
    line_evidence = line_evidence or {}
    for number, line in enumerate(text.splitlines(), 1):
        for key in sorted(citations(line) - known):
            findings.append({"code": "unresolved_citation", "severity": "high", "line": number,
                             "message": f"Citation key {key!r} is absent from supplied bibliography."})
        if re.search(r"\b(?:TODO|TBD|FIXME)\b|\[NEEDS[_ ]EVIDENCE\]", line):
            findings.append({"code": "unfinished_content", "severity": "medium", "line": number,
                             "message": "Placeholder or unresolved evidence marker remains."})
        if STRONG.search(line):
            findings.append({"code": "strong_claim_requires_review", "severity": "medium", "line": number,
                             "message": "Check scope, comparisons and statistical support for strong wording."})
        cited_ids = line_evidence.get(number, ())
        sources = [e for e in experiments if e["evidence_id"] in cited_ids] if cited_ids else experiments
        for clause, tokens in _measurement_clauses(line, patterns["metric"]):
            conditions = {}
            asserted = re.sub(r"\(\s*(?:not|no|without)\b[^()]*\)", "", clause, flags=re.I)
            if len(tokens) == 1 and not NON_ASSERTION.search(asserted):
                conditions = _explicit_conditions(asserted, patterns)
            for token in tokens:
                matches = [e for e in sources if numeric_match(token, e)]
                candidate = {"line": number, "value": token, "candidate_evidence_ids": [e["evidence_id"] for e in matches],
                             "status": "value_match_only" if matches else "no_matching_value"}
                numeric.append(candidate)
                if not matches:
                    scope = f" among cited experiments ({', '.join(sorted(cited_ids))})" if cited_ids else ""
                    findings.append({"code": "unmatched_result_number", "severity": "high", "line": number,
                                     "message": f"Result-like number {token} has no matching completed record{scope}. "
                                                "This is a heuristic; dataset, split, unit and meaning need review."})
                elif conditions:
                    candidate["explicit_conditions"] = conditions
                    # Missing metadata cannot establish a contradiction. Every
                    # condition must be compatible with the *same* result row.
                    conflicts = {}
                    for entry in matches:
                        different = {field: entry[field] for field, stated in conditions.items()
                                     if entry.get(field) and _condition_key(field, entry[field]) != stated}
                        if different:
                            conflicts[entry["evidence_id"]] = different
                    if len(conflicts) == len(matches):
                        candidate["status"] = "condition_mismatch"
                        stated = ", ".join(f"{k}={v}" for k, v in conditions.items())
                        details = "; ".join(f"{eid} ({', '.join(f'{k}={v}' for k, v in row.items())})"
                                            for eid, row in conflicts.items())
                        findings.append({"code": "experiment_condition_mismatch", "severity": "high",
                                         "line": number, "conflicting_records": conflicts,
                                         "message": f"{token} is stated with {stated}. The value matches "
                                                    f"supplied records with conflicting conditions: {details}."})
    return {"findings": findings, "numeric_claim_candidates": numeric,
            "citations": {"used": sorted(used), "missing": sorted(used - known),
                          "resolved_keys": sorted(used & known),
                          "detection_scope": "TeX/Pandoc/numeric citation candidates; author-year prose is not parsed",
                          "detection_status": "candidates_detected" if used else "no_supported_syntax_detected",
                          "identity_verification": "not_performed",
                          "claim_support_verification": "requires_source_reading"},
            "experiment_status_counts": {s: sum(e["status"] == s for e in experiments)
                                         for s in sorted({e["status"] for e in experiments})},
            "limitations": ["Checks are lexical heuristics and can have false positives and false negatives.",
                            "Condition checks compare explicit names in single-value clauses with supplied records. "
                            "Implicit conditions, ambiguous comparisons and missing metadata require review.",
                            "Supplied experiment records have not been reproduced; log locators are not fetched.",
                            "Bibliography keys resolve locally; publication identity and claim support are unverified."]}


def report_markdown(report):
    lines = ["# Revision check report", "", f"State: {report['state']}", "",
             "Mechanical checks do not establish scientific validity or publication readiness.", ""]
    for name in ("original", "revised"):
        if name not in report:
            continue
        check = report[name]
        lines += [f"## {name.title()}", "", f"Findings: {len(check['findings'])}", ""]
        lines.extend(f"- L{f['line']} [{f['severity']}] {f['code']}: {f['message']}" for f in check["findings"])
        lines += ["", f"Unresolved citation keys: {', '.join(check['citations']['missing']) or 'none'}",
                  f"Detection: {check['citations']['detection_status']}",
                  f"Scope: {check['citations']['detection_scope']}", ""]
    if "agent_review" in report:
        review = report["agent_review"]
        lines += ["## Agent review", "", f"Summary: {review['summary']}", "",
                  f"Chunk coverage (agent-reported): {review['reviewed_chunks']}/{review['total_chunks']}",
                  f"Applied edits: {review['edits']}", "",
                  "Claim assessments are the agent's judgments, not independent scientific verification.", ""]
        for item in review["pending_suggestions"]:
            lines += [f"- Pending {item['id']} ({item['status']}): {item['recommendation']}"]
        lines += [""]
        if review.get("pending_claims"):
            lines += ["## Claims still requiring review", ""]
            for item in review["pending_claims"]:
                lines += [f"- Original L{item['start_line']}–L{item['end_line']} ({item['status']}) "
                          f"— {item['claim']} — {item['reason']} [{item['id']}]"]
            lines += [""]
    lines += ["## Limitations and input warnings", ""]
    lines.extend(f"- {w}" for w in report.get("warnings", []))
    lines.extend(f"- {w}" for w in report["original"]["limitations"])
    return "\n".join(lines) + "\n"
