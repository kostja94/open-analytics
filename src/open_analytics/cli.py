import argparse
import json
from pathlib import Path
from .action_plan import action_plan
from .contracts import CONTRACTS, validate
from .workflows import WORKFLOWS, execute
from .renderers import markdown

def main():
    parser = argparse.ArgumentParser(prog="open-analytics")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("discover")
    run = sub.add_parser("run")
    run.add_argument("workflow", choices=WORKFLOWS)
    run.add_argument("--config", required=True, type=Path)
    run.add_argument("--output", required=True, type=Path)
    check = sub.add_parser("validate")
    check.add_argument("dataset", choices=CONTRACTS)
    check.add_argument("file", type=Path)
    render = sub.add_parser("render")
    render.add_argument("findings", type=Path)
    plan = sub.add_parser("seo-action-plan", help="build a 30-day plan from a two-period SEO bundle")
    plan.add_argument("--bundle", required=True, type=Path)
    plan.add_argument("--output", type=Path, help="new Markdown file (defaults to stdout)")
    args = parser.parse_args()
    try:
        if args.command == "discover":
            print(json.dumps({"datasets": list(CONTRACTS), "workflows": WORKFLOWS, "transports": {"csv": "ready", "mcp": "requires host callback", "api": "planned"}}, indent=2))
        elif args.command == "validate":
            rows = validate(args.dataset, json.loads(args.file.read_text(encoding="utf-8")))
            print(f"Valid: {len(rows)} rows")
        elif args.command == "render":
            print(markdown(json.loads(args.findings.read_text(encoding="utf-8"))))
        elif args.command == "seo-action-plan":
            bundle = json.loads(args.bundle.read_text(encoding="utf-8-sig"))
            result = action_plan(bundle)
            if args.output is None:
                print(result, end="")
            else:
                with args.output.open("x", encoding="utf-8") as output:
                    output.write(result)
                print(f"Report: {args.output}")
        else:
            config = json.loads(args.config.read_text(encoding="utf-8"))
            for binding in config["bindings"]:
                if binding["transport"] == "csv":
                    binding["path"] = str((args.config.parent / binding["path"]).resolve())
            execute(args.workflow, config["context"], config["bindings"], args.output)
            print(f"Report: {args.output / 'report.md'}")
    except (ValueError, KeyError, OSError, RuntimeError) as error:
        parser.exit(2, f"Error: {error}\n")

if __name__ == "__main__":
    main()
