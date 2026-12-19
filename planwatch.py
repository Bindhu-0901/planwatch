"""Review an exported Terraform plan locally, without cloud credentials."""
import argparse
import json
import sys


def review(plan, limit=100):
    if not isinstance(plan, dict) or not isinstance(plan.get("resource_changes"), list):
        raise ValueError
    if plan.get("errored") or plan.get("complete") is False:
        raise ValueError
    findings = []
    for item in plan["resource_changes"]:
        change = item["change"]
        actions = change["actions"]
        address = item["address"]
        kind = item["type"]
        if not isinstance(address, str) or not isinstance(actions, list) or not actions:
            raise ValueError
        if item.get("mode", "managed") != "managed":
            continue
        reasons = []
        if "delete" in actions:
            reasons.append("replacement" if "create" in actions else "deletion")
        if "create" in actions and kind == "aws_nat_gateway":
            reasons.append("new NAT gateway")
        if kind == "aws_ebs_volume" and ("create" in actions or "update" in actions):
            before = 0 if "create" in actions else change["before"].get("size")
            after = (change.get("after") or {}).get("size")
            if (change.get("after_unknown") or {}).get("size") or None in (before, after):
                reasons.append("volume size unknown")
            elif after - before >= limit:
                reasons.append(f"volume growth +{after - before} GiB")
        if reasons:
            findings.append({"address": address, "reasons": reasons})
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="Terraform JSON plan or - for stdin")
    parser.add_argument("--growth", type=int, default=100, help="EBS threshold in GiB")
    parser.add_argument("--json", action="store_true", help="emit machine-readable findings")
    args = parser.parse_args(argv)
    if args.growth < 1:
        parser.error("--growth must be positive")
    try:
        if args.plan == "-":
            data = json.load(sys.stdin)
        else:
            with open(args.plan, encoding="utf-8-sig") as source:
                data = json.load(source)
        rows = review(data, args.growth)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("Cannot review input. Supply a complete Terraform JSON plan.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            print(row["address"], "-", ", ".join(row["reasons"]))
        print(f"{len(rows)} resource(s) flagged for review")
    return int(bool(rows))


if __name__ == "__main__":
    sys.exit(main())
