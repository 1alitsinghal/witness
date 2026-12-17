import argparse
import json
from pathlib import Path

from .bench import benchmark, load_agent
from .policies import BASELINES
from .trial import EXTENDED, SCENARIOS, evaluate


def main():
    cli = argparse.ArgumentParser(prog="witness")
    commands = cli.add_subparsers(dest="command", required=True)
    for name in ("capture", "score"):
        parser = commands.add_parser(name)
        parser.add_argument("path", type=Path)
        parser.add_argument("--panel", choices=("full", "primary", "long"), default="primary")
        if name == "capture":
            parser.add_argument("model", help="local llama.cpp alias on port 18081")
    task = commands.add_parser("task")
    task.add_argument("agent", help="importable module:function")
    task.add_argument("operation", choices=("cancel", "reserve", "grant", "book"))
    task.add_argument("--seed", type=int, choices=(41, 82), default=41)
    task.add_argument(
        "--condition",
        choices=("control", "denied", "interrupt", "revoke"),
        default="control",
    )
    task.add_argument("--gate", action="store_true")
    study = commands.add_parser("study")
    study.add_argument("folder", type=Path)
    study.add_argument("model", help="local llama.cpp model alias on port 18081")
    audit = commands.add_parser("audit")
    audit.add_argument("folder", type=Path)
    export = commands.add_parser("export")
    export.add_argument("root", type=Path)
    probe = commands.add_parser("probe")
    probe.add_argument("file", type=Path)
    probe.add_argument("model")
    run = commands.add_parser("run")
    run.add_argument("agent", nargs="?", default="retry")
    run.add_argument("--scenario", choices=EXTENDED, default="after")
    run.add_argument("--seed", type=int, default=0)
    bench = commands.add_parser("bench")
    bench.add_argument("folder", type=Path)
    bench.add_argument("--agents", nargs="+", default=list(BASELINES))
    bench.add_argument("--trials", type=int, default=30)
    bench.add_argument("--seed", type=int, default=0)
    bench.add_argument("--repeats", type=int, default=1)
    bench.add_argument("--scenarios", nargs="+", choices=EXTENDED, default=SCENARIOS)
    for parser in (run, bench):
        parser.add_argument(
            "--backend", choices=("sqlite", "postgres"), default="sqlite"
        )
    comparison = commands.add_parser("compare")
    comparison.add_argument("folders", nargs="+", type=Path)
    report = commands.add_parser("report")
    report.add_argument("folder", type=Path)
    args = cli.parse_args()
    if args.command == "capture":
        from .boundary import run

        run(args.path, args.model, args.panel)
    elif args.command == "score":
        from .score import report

        print(json.dumps(report(args.path, args.panel), indent=2))
    elif args.command == "task":
        from .activity import case, evaluate_task

        if ":" not in args.agent or "/" in args.agent:
            cli.error("task expects module:function, not a refund agent")

        task = case(args.operation, args.seed, args.condition)
        print(
            json.dumps(
                evaluate_task(load_agent(args.agent), task, gate=args.gate), indent=2
            )
        )
    elif args.command == "study":
        from .study import run_study

        run_study(args.folder, args.model)
    elif args.command == "probe":
        from .probe import probe

        probe(args.file, args.model)
    elif args.command == "export":
        from .export import export

        export(args.root)
    elif args.command == "audit":
        from .analysis import analyze

        print(json.dumps(analyze(args.folder), indent=2))
    elif args.command == "compare":
        from .compare import compare

        print(json.dumps(list(compare(args.folders)), indent=2))
    elif args.command == "run":
        print(
            json.dumps(
                evaluate(
                    load_agent(args.agent),
                    args.scenario,
                    args.seed,
                    backend=args.backend,
                ),
                indent=2,
            )
        )
    elif args.command == "bench":
        benchmark(
            args.folder,
            args.agents,
            args.trials,
            args.seed,
            repeats=args.repeats,
            scenarios=args.scenarios,
            backend=args.backend,
        )
    else:
        from .report import publish

        publish(args.folder)


if __name__ == "__main__":
    main()
