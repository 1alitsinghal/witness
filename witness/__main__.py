import argparse
import json
from pathlib import Path

from .bench import benchmark, load_agent
from .policies import BASELINES
from .trial import EXTENDED, SCENARIOS, evaluate


def main():
    cli = argparse.ArgumentParser(prog="witness")
    commands = cli.add_subparsers(dest="command", required=True)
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
    if args.command == "compare":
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
