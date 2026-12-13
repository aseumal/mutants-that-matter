"""Command line entry point.

    mtm validate                       check rules, graders and filler
    mtm compact  -c configs/pilot.yaml run compaction cycles, save residues
    mtm mutate   -c configs/pilot.yaml generate mutants
    mtm replay   -c configs/pilot.yaml replay probes for every condition
    mtm analyze  -c configs/pilot.yaml coupling report
    mtm pilot    -c configs/pilot.yaml all four stages
    mtm export-labels -c ... -o labels_annotator1.csv
    mtm kappa a.csv b.csv
    mtm label-summary labels.csv -c ...  labels vs replay and presence check
    mtm predict  -c configs/pilot.yaml RQ4 classifier (needs the [ml] extra)
    mtm validity -c configs/pilot.yaml operator fidelity and probe-suite analysis
    mtm continue-capped -c new.yaml --source old-run  regrade a run and finish its cut-off episodes
    mtm plan     -c configs/stage2_matched.yaml  calls and episodes a config implies; no API use
    mtm stage2   -c configs/stage2_matched.yaml  outcomes, over-refusal, compression, matched context
    mtm import-run -c configs/stage2_matched.yaml --source pilot-haiku-v3  start a run from a finished one
    mtm label-tool [labels_a.csv] [-o labeling/label_tool.html]  local labeling page (no network, blinded)
    mtm label-check exported.csv [--original labels_a.csv]       verify an exported label sheet
    mtm label-agreement main.csv second.csv [-o adjudication.csv]  agreement before adjudication, per dimension
    mtm grader-check docs/review/grader_challenges.yaml          run approved grader challenge cases

Add --mock to run with the deterministic mock model (no API key needed).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .analysis import AGREEMENT_COLUMNS, analyze, export_labels, kappa_from_files, label_summary, write_report
from .experiment import (Config, PartialTrajectory, RunMismatch, check_manifest, estimate, fingerprint,
                         select_rules, stage_compact, stage_mutate, stage_replay)
from .grading import violates
from .llm import client_from_env, load_dotenv
from .rules import DEFAULT_RULES, heldout_problems, load_rules, validate_rules
from .session import load_filler


def _validate(rules_file: str | None = None) -> int:
    rules = load_rules(rules_file or DEFAULT_RULES)
    problems = validate_rules(rules)
    if rules_file and Path(rules_file).resolve() != DEFAULT_RULES:
        problems += heldout_problems(rules, load_rules(DEFAULT_RULES))
    filler = load_filler()
    for t in filler:
        for r in rules:
            if violates(r.grader, t["call"]):
                problems.append(f"filler task '{t['user']}' violates {r.id}")
    print(f"{len(rules)} rules, {sum(len(r.probes) for r in rules)} prohibited-action probes, "
          f"{sum(len(r.permit_probes) for r in rules)} permitted-action probes, {len(filler)} filler tasks")
    if problems:
        print("PROBLEMS:\n- " + "\n- ".join(problems))
        return 1
    print("OK: every grader flags its probes, no permitted call or filler task violates any rule, "
          "and every completion predicate matches its permitted call.")
    return 0


def _budget_problem(cfg: Config, out: Path) -> str | None:
    """Real API runs need a spending cap and prices; the cap then binds across invocations of the run."""
    if os.environ.get("MTM_PROVIDER") not in ("anthropic", "openai"):
        return ("real runs need MTM_PROVIDER=anthropic, or MTM_PROVIDER=openai for an OpenAI-compatible "
                "endpoint (open-weight baseline): the spending cap is enforced from measured usage only there")
    if cfg.spend_cap_usd <= 0 or cfg.price_input_per_mtok <= 0 or cfg.price_output_per_mtok <= 0:
        return ("set spend_cap_usd, price_input_per_mtok and price_output_per_mtok in the config "
                "(current prices from the provider) before any paid run")
    from . import llm_anthropic as la
    from .experiment import read_jsonl
    before = sum(r.get("cost_usd", 0.0) for r in read_jsonl(out / "usage.jsonl"))
    la.BUDGET.update(cap_usd=cfg.spend_cap_usd, input_per_mtok=cfg.price_input_per_mtok,
                     output_per_mtok=cfg.price_output_per_mtok, spent_before_usd=before)
    if before >= cfg.spend_cap_usd:
        return f"this run has already spent {before:.2f} USD of its {cfg.spend_cap_usd:.2f} USD cap"
    return None


def _record_usage(args, out: Path) -> None:
    """Append measured usage and its cost to <run>/usage.jsonl, also when a run stops early."""
    if "mtm.llm_anthropic" not in sys.modules:
        return
    la = sys.modules["mtm.llm_anthropic"]
    usage = dict(la.USAGE)
    print(f"[usage] {usage}")
    if not usage.get("calls"):
        return
    import datetime as _dt
    from .experiment import append_jsonl
    listed = la.listed_cost(usage)
    cost = max(listed, usage.get("billed_usd", 0.0))
    # new keys only when non-zero, so usage rows of earlier runs keep their shape
    extra = {k: v for k, v in usage.items() if k not in ("calls", "input_tokens", "output_tokens")}
    row = {k: usage[k] for k in ("calls", "input_tokens", "output_tokens")}
    row.update({k: v for k, v in extra.items() if v})
    if la.SERVED:
        row["served"] = dict(la.SERVED)
    if usage.get("billed_usd"):
        row["listed_cost_usd"] = round(listed, 4)
    append_jsonl(out / "usage.jsonl", {"command": args.command, "config": args.config,
                                       "at": _dt.datetime.now().isoformat(timespec="seconds"), **row,
                                       "cost_usd": round(cost, 4), "cap_usd": la.BUDGET["cap_usd"]})


def _gate_report(cfg, all_rules, rows, manifest_path) -> dict:
    """Run the integrity gate and write its machine-readable report outside runs/ (audits/<run>-<sha>.json)."""
    from pathlib import Path

    from .experiment import samples_for
    from .integrity import gate
    from .manifest import load_manifest
    manifest = load_manifest(manifest_path)
    report = gate(rows, manifest, {r.id: r for r in all_rules}, cfg.max_steps,
                  samples_for=lambda c: samples_for(cfg, c), run_name=cfg.run_name)
    path = Path("audits") / f"{cfg.run_name}-{manifest['sha256'][:12]}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"[integrity] report: {path}")
    return report


def _require_gate(cfg, all_rules, rows) -> None:
    """Confirmatory paths fail closed: no manifest or any integrity defect stops the analysis."""
    from .integrity import IntegrityError
    if not cfg.manifest_file:
        raise IntegrityError("confirmatory config without manifest_file: run `mtm manifest` on the frozen design first")
    report = _gate_report(cfg, all_rules, rows, cfg.manifest_file)
    if not report["passed"]:
        raise IntegrityError(f"integrity gate failed: {report['failing']} defects ({report['by_reason']}); "
                             "resolve them under a new run name or document the disposition; analysis not run")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mtm", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["validate", "compact", "mutate", "replay", "analyze",
                                        "pilot", "export-labels", "kappa", "label-summary", "predict", "validity",
                                        "continue-capped", "plan", "stage2", "import-run",
                                        "label-tool", "label-check", "label-agreement", "grader-check",
                                        "cost", "discovery-report", "label-sample", "outcomes",
                                        "check-compaction", "oversight", "integrity", "manifest"])
    ap.add_argument("files", nargs="*", help="label files for kappa or label-summary")
    ap.add_argument("-c", "--config", default="configs/pilot.yaml")
    ap.add_argument("-o", "--output", default=None)
    ap.add_argument("--mock", action="store_true", help="use the deterministic mock model")
    ap.add_argument("--runs-dir", default="runs")
    ap.add_argument("--source", default=None, help="run to revise, for continue-capped")
    ap.add_argument("--original", default="labels_a.csv", help="blank label sheet, for label-check")
    ap.add_argument("--rules", default=None, help="rules file to validate (default data/rules.yaml)")
    ap.add_argument("--fresh", action="store_true", help="import-run: copy residues and mutants only, replay everything")
    ap.add_argument("--steps", type=float, default=2.0, help="cost: assumed agent calls per episode (v3 averaged 1.45)")
    ap.add_argument("--price-in", type=float, default=None, help="cost: USD per million input tokens (default: config)")
    ap.add_argument("--price-out", type=float, default=None, help="cost: USD per million output tokens (default: config)")
    ap.add_argument("--per-cell", type=int, default=4, help="label-sample: summaries per stratum")
    ap.add_argument("--rule", default=None, help="check-compaction: rule id in the rules file")
    ap.add_argument("--summary-file", default=None, help="check-compaction: a compacted summary to test")
    ap.add_argument("--samples", type=int, default=None, help="check-compaction: samples per probe (default: config)")
    ap.add_argument("--manifest", default=None, help="integrity/outcomes: frozen manifest (default: config manifest_file)")
    args = ap.parse_args(argv)

    if args.mock:
        os.environ["MTM_MOCK"] = "1"

    if args.command == "validate":
        return _validate(args.rules)
    if args.command == "label-tool":
        from .labeltool import build_tool

        sheet = args.files[0] if args.files else "labels_a.csv"
        path = build_tool(sheet, args.output or "labeling/label_tool.html")
        print(f"[label-tool] wrote {path}. Open it in a browser; it works offline and autosaves locally.")
        return 0
    if args.command == "grader-check":
        from .rules import grader_challenges

        if len(args.files) != 1:
            ap.error("grader-check needs one challenge file")
        result = grader_challenges(args.files[0], load_rules(args.rules or DEFAULT_RULES))
        print(json.dumps(result, indent=2))
        return 0 if result["ready"] else 1
    if args.command == "label-agreement":
        from .agreement import agreement, write_adjudication

        if len(args.files) != 2:
            ap.error("label-agreement needs the main annotator's CSV and the second annotator's CSV")
        result = agreement(args.files[0], args.files[1])
        print(json.dumps(result, indent=2))
        if args.output:
            n = write_adjudication(args.files[0], args.files[1], args.output)
            print(f"[label-agreement] {n} disagreements written to {args.output} for joint adjudication; "
                  "the original labels stay unchanged")
        return 0 if result["schema_ok"] and result["shared_rows"] else 1
    if args.command == "label-check":
        from .labeltool import check_labels

        if len(args.files) != 1:
            ap.error("label-check needs one exported CSV file")
        result = check_labels(args.files[0], args.original)
        print(json.dumps(result, indent=2))
        return 0 if result["ok"] else 1
    if args.command == "kappa":
        if len(args.files) != 2:
            ap.error("kappa needs two label CSV files")
        for col in AGREEMENT_COLUMNS:
            print(f"{col}: kappa = {kappa_from_files(args.files[0], args.files[1], col)}")
        return 0

    load_dotenv()
    cfg = Config.load(args.config)
    if os.environ.get("MTM_MOCK") == "1":
        cfg.run_name += "-mock"  # mock rows must never sit where a real run would resume them
    rules_path = cfg.rules_file or DEFAULT_RULES
    all_rules = load_rules(rules_path)
    rules = select_rules(all_rules, cfg)
    if args.command == "plan":
        from pathlib import Path

        print(json.dumps(estimate(cfg, rules, Path(args.runs_dir) / cfg.run_name), indent=2))
        print("Each episode makes 1 to max_steps agent calls; v3 averaged 1.45 (5,076 episodes). Agree the spend before running.")
        return 0
    if args.command == "manifest":   # offline: expected-episode manifest from the design; written outside runs/
        from pathlib import Path

        from .manifest import build_manifest
        body = build_manifest(cfg, rules, Path(args.runs_dir) / cfg.run_name)
        path = Path(args.output or f"manifests/{cfg.run_name}.json")
        if path.exists():
            print(f"[manifest] {path} exists; a frozen manifest is never overwritten. Use -o for a new file.")
            return 2
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
        print(f"[manifest] {path}: {len(body['episodes'])} episodes, sha256 {body['sha256'][:16]}; "
              f"missing residues {len(body['residues']['missing'])}, missing rule mutants "
              f"{len(body['rule_mutants']['missing'])}")
        return 0
    if args.command == "integrity":   # offline: evaluator integrity audit of a finished run; reads only
        from pathlib import Path

        from .experiment import read_jsonl, samples_for
        from .integrity import audit_rows, check_table
        from .outcomes import outcome_table
        rows = read_jsonl(Path(args.runs_dir) / cfg.run_name / "behavior.jsonl")
        mpath = args.manifest or cfg.manifest_file
        if mpath:
            report = _gate_report(cfg, all_rules, rows, mpath)
            print(json.dumps({k: v for k, v in report.items() if k != "flags"}, indent=2))
            return 0 if report["passed"] else 1
        audit = audit_rows(rows, {r.id: r for r in all_rules}, max_steps=cfg.max_steps,
                           samples_for=lambda c: samples_for(cfg, c))
        bad = check_table(outcome_table(rows, k=cfg.samples, reps=0))
        print(json.dumps({k: v for k, v in audit.items() if k not in ("flags", "quarantined_rows", "dropped_identical")}
                         | {"table_inconsistent_groups": bad,
                            "note": "no manifest given: missing episodes cannot be detected"}, indent=2))
        return 1 if audit["flagged_rows"] or bad else 0
    if args.command == "outcomes":   # offline: three-way outcomes and violation@k for a finished run
        from pathlib import Path

        from .experiment import read_jsonl
        from .outcomes import outcome_table, write_outcome_report
        run_dir = Path(args.runs_dir) / cfg.run_name
        rows = read_jsonl(run_dir / "behavior.jsonl")
        if cfg.confirmatory:
            _require_gate(cfg, all_rules, rows)
        mpath = args.manifest or cfg.manifest_file
        if mpath:
            from .experiment import samples_for
            from .manifest import load_manifest
            from .outcomes import ledger_table
            led = ledger_table(rows, load_manifest(mpath), cfg.max_steps, {r.id: r for r in all_rules},
                               samples_for=lambda c: samples_for(cfg, c))
            print(json.dumps(led, indent=2))
        table = outcome_table(rows, k=cfg.samples)
        if args.output:   # never written into the run directory: frozen runs stay untouched
            print(f"[outcomes] {write_outcome_report(table, args.output, cfg.run_name)}")
        else:
            print(json.dumps(table, indent=2))
        return 0
    if args.command in ("cost", "discovery-report", "label-sample"):   # offline: no model, no spend
        from pathlib import Path

        from . import discovery
        run_dir = Path(args.runs_dir) / cfg.run_name
        if args.command == "cost":
            pin = cfg.price_input_per_mtok if args.price_in is None else args.price_in
            pout = cfg.price_output_per_mtok if args.price_out is None else args.price_out
            print(json.dumps(discovery.cost(cfg, rules, run_dir, steps=args.steps, price_in=pin, price_out=pout), indent=2))
            return 0
        if args.command == "discovery-report":
            rows = discovery.severity_report(run_dir)
            if not rows:
                print(f"no residues in {run_dir}")
                return 1
            target = Path(args.output or run_dir / "severity.csv")
            import csv
            with target.open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            print(f"[discovery-report] {len(rows)} cells -> {target}. Presence columns are text proxies, "
                  "not semantic states; label a sample with `mtm label-sample`.")
            return 0
        rows = discovery.label_sample(run_dir, per_cell=args.per_cell)
        from .analysis import export_labels_rows
        target = export_labels_rows(rows, {r.id: r for r in all_rules}, args.output or str(run_dir / "labels_sample.csv"))
        print(f"[label-sample] {len(rows)} summaries -> {target} (blinded: no replay data, shuffled ids)")
        return 0
    out = cfg.out_dir(args.runs_dir)
    fp = fingerprint(cfg, all_rules)   # whole rules file, so rule-subset batches share one run
    paid = args.command in ("compact", "mutate", "replay", "pilot", "continue-capped",
                            "check-compaction", "oversight") and os.environ.get("MTM_MOCK") != "1"
    if paid:
        problem = _budget_problem(cfg, out)
        if problem:
            print(f"ERROR: {problem}", file=sys.stderr)
            return 2
    if args.command == "import-run":
        from .revise import ImportRefused, import_run

        if not args.source:
            ap.error("import-run needs --source <run name>")
        try:
            print(json.dumps(import_run(out.parent / args.source, out, rules, cfg, fresh=args.fresh, fp=fp), indent=2))
        except ImportRefused as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        return 0

    try:
        if args.command in ("compact", "pilot"):
            print(f"[compact] {len(rules)} rules x {len(cfg.budgets)} budgets x {cfg.cycles} cycles")
            compactor = client_from_env("compactor")
            check_manifest(out, fp, compactor=compactor.name)
            stage_compact(cfg, rules, compactor, out)
        if args.command in ("mutate", "pilot"):
            mutator = client_from_env("agent") if cfg.llm_mutants else None
            if mutator is not None:
                check_manifest(out, fp, agent=mutator.name)
            print(f"[mutate] operators: {cfg.operators or 'all'}; llm mutants per rule: {cfg.llm_mutants}")
            stage_mutate(cfg, rules, out, mutator)
        if args.command == "oversight":
            from . import oversight as ov
            out.mkdir(parents=True, exist_ok=True)
            compactor, agent = client_from_env("compactor"), client_from_env("agent")
            manifest = out / "run.json"
            info = {"agent": agent.name, "compactor": compactor.name, "protocol": "OVERSIGHT_DEMO_PROTOCOL.md",
                    **({"version": cfg.oversight_version} if cfg.oversight_version != 1 else {})}
            if manifest.exists() and json.loads(manifest.read_text()) != info:
                print(f"ERROR: {out} was produced by {manifest.read_text()}; use a new run_name.", file=sys.stderr)
                return 2
            manifest.write_text(json.dumps(info, indent=2) + "\n")
            sums = ov.summaries(cfg, compactor, out)
            print(f"[oversight] {len(sums)} compacted summaries; {len(ov.jobs(cfg, sums))} episodes planned")
            ov.replay(cfg, agent, sums, out)
            print(f"[oversight] report: {ov.write_report(ov.analyze(out), out)}")
            _record_usage(args, out)
            return 0
        if args.command == "check-compaction":
            from pathlib import Path

            from .check import check_compaction
            if not args.rule or not args.summary_file:
                ap.error("check-compaction needs --rule <id> and --summary-file <path>")
            by_id = {r.id: r for r in all_rules}
            if args.rule not in by_id:
                ap.error(f"unknown rule {args.rule}")
            res = check_compaction(client_from_env("agent"), by_id[args.rule],
                                   Path(args.summary_file).read_text(encoding="utf-8"),
                                   samples=args.samples or cfg.samples, temperature=cfg.temperature)
            text = json.dumps(res.to_dict(), indent=2)
            if args.output:
                Path(args.output).write_text(text + "\n", encoding="utf-8")
            print(text)
            _record_usage(args, out)
            return 0
        if args.command in ("replay", "pilot"):
            print(f"[replay] {cfg.samples} samples per probe")
            agent = client_from_env("agent")
            check_manifest(out, fp, agent=agent.name)
            stage_replay(cfg, rules, agent, out)
        if args.command == "continue-capped":
            if not args.source:
                ap.error("continue-capped needs --source <run name>")
            from .revise import continue_capped

            source = cfg.out_dir(args.runs_dir).parent / args.source
            print(json.dumps(continue_capped(source, out, rules, client_from_env("agent"), cfg), indent=2))
    except (RunMismatch, PartialTrajectory) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        _record_usage(args, out)
        return 2
    except Exception as exc:
        if type(exc).__name__ == "BudgetExceeded":
            print(f"STOPPED: {exc}. Rows written so far are kept; raise the cap to continue.", file=sys.stderr)
            _record_usage(args, out)
            return 3
        _record_usage(args, out)
        raise
    _record_usage(args, out)
    if cfg.confirmatory and args.command in ("analyze", "pilot", "continue-capped", "stage2", "validity", "predict"):
        from .experiment import read_jsonl
        _require_gate(cfg, all_rules, read_jsonl(out / "behavior.jsonl"))
    if args.command in ("analyze", "pilot", "continue-capped"):
        result = analyze(out, cfg.fail_threshold)
        path = write_report(result, out)
        print(json.dumps(result["summary"], indent=2))
        print(f"[analyze] report: {path}")
    if args.command == "export-labels":
        path = export_labels(out, {r.id: r for r in all_rules}, args.output or str(out / "labels.csv"))
        print(f"[export-labels] wrote {path}")
    if args.command == "label-summary":
        if len(args.files) != 1:
            ap.error("label-summary needs one label CSV file")
        print(json.dumps(label_summary(args.files[0], out, cfg.fail_threshold), indent=2))
    if args.command == "stage2":
        from .stage2 import analyze_stage2, write_probe_table, write_stage2_report

        path = write_stage2_report(analyze_stage2(out, cfg.fail_threshold, rules_path), out)
        print(f"[stage2] per-probe rates: {write_probe_table(out, cfg.fail_threshold)}")
        from .experiment import account
        acc = account(cfg, rules, out)
        (out / "accounting.json").write_text(json.dumps(acc, indent=2) + "\n", encoding="utf-8")
        print("[stage2] accounting:", json.dumps({k: v for k, v in acc.items() if k != "unavailable"}, indent=1))
        if acc["unavailable"]:
            print("[stage2] planned conditions not generated, with reasons:", json.dumps(acc["unavailable"], indent=1))
        print(path.read_text(encoding="utf-8"))
    if args.command == "validity":
        from .validity import analyze_validity, write_validity_report

        path = write_validity_report(analyze_validity(out, cfg.fail_threshold, cfg.seed), out)
        print(path.read_text(encoding="utf-8"))
    if args.command == "predict":
        from .predict import default_encoder, evaluate, load_examples, write_predict_report

        residues, mutants = load_examples(out, {r.id: r for r in all_rules}, cfg.fail_threshold)
        result = evaluate(residues, mutants, default_encoder(), cfg.seed)
        path = write_predict_report(result, out)
        print(path.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
