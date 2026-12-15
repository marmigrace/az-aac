"""Write public-safe evidence for the Azure test harness."""

import datetime as dt
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, urlencode
from xml.etree import ElementTree as ET

AZURE_ID = re.compile(
    r"/subscriptions/[^\s\"]*|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}",
    re.IGNORECASE,
)
XML_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def write_junit(work, service, code):
    fields = sys.stdin.buffer.read().decode("utf-8", errors="replace").removesuffix("\0").split("\0")
    suite = ET.Element("testsuite", name=service)
    failures = skipped = 0
    for step, name, outcome, note in zip(fields[::4], fields[1::4], fields[2::4], fields[3::4]):
        clean = [XML_CONTROL.sub("", AZURE_ID.sub("[redacted]", value)) for value in (step, name, note)]
        case = ET.SubElement(suite, "testcase", classname=service, name=f"{clean[0]} {clean[1]}")
        if outcome in {"FAIL", "FINDING"}:
            ET.SubElement(case, "failure", type=outcome, message=clean[2])
            failures += 1
        elif outcome == "SKIP":
            ET.SubElement(case, "skipped", message=clean[2])
            skipped += 1
    if code and not failures:
        case = ET.SubElement(suite, "testcase", classname=service, name="run outcome")
        ET.SubElement(case, "failure", message=f"The runner exited with code {code}.")
        failures += 1
    suite.attrib.update(tests=str(len(suite)), failures=str(failures), skipped=str(skipped), errors="0")
    ET.ElementTree(suite).write(work / "junit.xml", encoding="utf-8", xml_declaration=True)


def query_azure(args):
    """Return JSON and a safe error reason, without returning CLI output on failure."""
    try:
        result = subprocess.run(
            ["az", *args, "--only-show-errors", "-o", "json"],
            capture_output=True, text=True, timeout=30, check=False,
        )
    except subprocess.TimeoutExpired:
        return None, "Azure CLI timed out"
    except OSError:
        return None, "Azure CLI could not start"
    if result.returncode:
        if re.search(r"authorizationfailed|forbidden|accessdenied|unauthorized", result.stderr, re.I):
            return None, "the current identity lacks access"
        return None, "Azure CLI could not complete the query"
    try:
        return json.loads(result.stdout) if result.stdout.strip() else None, None
    except ValueError:
        return None, "Azure returned invalid JSON"


def safe_value(value):
    # These Activity Log fields are timestamps or Azure operation and enum labels.
    if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.:/+ -]+", value) and not AZURE_ID.search(value):
        return value
    return None


def collect_activity(work, subscription, group, start, end):
    group_literal = group.replace("'", "''")
    params = urlencode({
        "api-version": "2015-04-01",
        "$filter": f"eventTimestamp ge '{start}' and eventTimestamp le '{end}' and resourceGroupName eq '{group_literal}'",
        "$select": "eventTimestamp,operationName,level,status",
    }, quote_via=quote)
    scope = f"/subscriptions/{quote(subscription, safe='')}"
    endpoint = f"{scope}/providers/Microsoft.Insights/eventtypes/management/values"
    page, error = query_azure(["rest", "--method", "get", "--url", f"{endpoint}?{params}"])
    events = page.get("value") if isinstance(page, dict) else None
    if not isinstance(events, list) or any(not isinstance(event, dict) for event in events):
        return f"Activity Log unavailable. {error or 'Azure returned no event list'}."
    filtered = []
    for event in events[:1000]:
        operation = event.get("operationName")
        status = event.get("status")
        filtered.append({
            "timestamp": safe_value(event.get("eventTimestamp")),
            "operation": safe_value(operation.get("value")) if isinstance(operation, dict) else None,
            "level": safe_value(event.get("level")),
            "status": safe_value(status.get("value")) if isinstance(status, dict) else None,
        })
    (work / "activity-log.json").write_text(json.dumps(filtered, indent=2) + "\n", encoding="utf-8")
    if page.get("nextLink") or len(events) > len(filtered):
        return f"Activity Log saved {len(filtered)} events. The snapshot is truncated. Later events can still arrive."
    if not filtered:
        return "Activity Log returned no events yet. Azure may still be publishing them."
    return f"Activity Log saved {len(filtered)} events. Later events can still arrive."


def collect_cost(subscription, group, start, end, keep_group):
    body = {
        "type": "Usage",
        "timeframe": "Custom",
        "timePeriod": {"from": start, "to": end},
        "dataset": {
            "granularity": "None",
            "aggregation": {"totalCost": {"name": "PreTaxCost", "function": "Sum"}},
            "filter": {"dimensions": {"name": "ResourceGroup", "operator": "In", "values": [group]}},
        },
    }
    scope = f"/subscriptions/{subscription}"
    # Kept groups retain their grants. A deleted group must be queried from the subscription.
    if keep_group:
        scope += f"/resourceGroups/{group}"
    result, error = query_azure([
        "rest", "--method", "post",
        "--url", f"{scope}/providers/Microsoft.CostManagement/query?api-version=2025-03-01",
        "--body", json.dumps(body),
    ])
    if error:
        return f"Cost unavailable. {error}."
    try:
        properties = result["properties"] if result is not None else {}
        rows = properties.get("rows")
        if not rows:
            return "Cost unavailable. Azure has no rows yet. Usage reporting can lag."
        columns = [column["name"] for column in properties["columns"]]
        amounts = [(row[columns.index("PreTaxCost")], row[columns.index("Currency")]) for row in rows]
        if len(amounts) != 1 or properties.get("nextLink"):
            return "Cost unavailable. Azure did not return one complete group total."
        amount, currency = amounts[0]
        valid_amount = type(amount) is int or (type(amount) is float and math.isfinite(amount))
        if valid_amount and isinstance(currency, str) and re.fullmatch(r"[A-Z]{3}", currency):
            return f"Cost reported by Azure for the group in the query window is {amount} {currency}. Usage reporting can lag."
    except (TypeError, KeyError, ValueError, IndexError, AttributeError):
        pass
    return "Cost unavailable. Azure returned an unexpected result."


def main():
    command, target, *args = sys.argv[1:]
    work = Path(target)
    if command == "junit":
        service, code = args
        write_junit(work, service, int(code))
    else:
        subscription, group, start, keep_group = args
        end = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        print(collect_activity(work, subscription, group, start, end))
        print(collect_cost(subscription, group, start, end, keep_group == "1"))


if __name__ == "__main__":
    main()
