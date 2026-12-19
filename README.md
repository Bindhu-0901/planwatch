# PlanWatch

Spot potential cost increases and destructive changes before applying a Terraform plan. PlanWatch reads JSON locally and needs only Python 3.10+ and its standard library.

## Try it without AWS

    python planwatch.py examples/demo.json

Expected output (exit 1 means review required):

    aws_ebs_volume.logs - volume growth +200 GiB
    aws_nat_gateway.egress - new NAT gateway
    module.api.aws_instance.web - replacement
    3 resource(s) flagged for review

The demo uses synthetic data. The first finding shows a disk growing from 50 to 250 GiB. Check the requested capacity and retention policy before accepting the increase.

## Review a saved plan

From your Terraform working directory, point Python to the script in this checkout.

    terraform show -json saved.tfplan | python /path/to/planwatch.py - --growth 50 --json

Keep real plans private. They may contain secrets. Only resource addresses and reasons appear in findings, but addresses may include sensitive identifiers too.

| Check | When it fires |
| --- | --- |
| Deletion or replacement | Any managed resource with a delete action, including create-before-destroy |
| NAT gateway | Creation of an aws_nat_gateway, including replacements |
| Disk capacity | A standalone aws_ebs_volume grows by at least 100 GiB by default, or its size is unknown. Creates and replacements count from zero. |

Use exit 0 for no findings, 1 for review and 2 for input errors. Check the Terraform command's exit status independently in automation. The included GitHub Actions workflow runs unit tests only.

## Scope and contributions

This is a review aid. It does not estimate bills, inspect inline EC2 disks or validate the entire Terraform schema. A clean result only covers the rules above.

Run tests with `python -m unittest -v`. To propose a rule, include a synthetic plan fragment, the expected finding and a case that should pass. Please keep production plans out of issues and pull requests.

MIT licensed.
