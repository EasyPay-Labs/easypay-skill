"""Check the documented catalog against the public, unauthenticated MCP metadata."""
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MCP_URL = "https://mcp.appload.tech/mcp/"
GUIDE_URL = "https://docs.myshipstack.com/s/228aae3c-2e06-4b22-9982-8508a08d9d04"
GUIDE_TITLE = "MCP-сервер EasyPay"


def request(url, payload=None):
    headers = {"User-Agent": "Mozilla/5.0 (EasyPay catalog check)", "Accept-Encoding": "identity"}
    if payload is not None:
        headers.update({
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            "MCP-Protocol-Version": "2025-03-26",
        })
    return Request(url, data=payload, headers=headers)


def fetch(req):
    for attempt in range(3):
        try:
            with urlopen(req, timeout=12) as response:
                if response.geturl() != req.full_url:
                    raise ValueError(f"Expected a direct response from {req.full_url}")
                return response.headers.get_content_type(), response.read()
        except (URLError, TimeoutError) as exc:
            if isinstance(exc, HTTPError) and exc.code < 500 and exc.code != 429:
                raise
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def live_catalog():
    tools = {}
    cursor = None
    for page in range(1, 11):
        params = {"cursor": cursor} if cursor else {}
        data = json.dumps({"jsonrpc": "2.0", "id": page, "method": "tools/list", "params": params}).encode()
        content_type, body = fetch(request(MCP_URL, data))
        if content_type == "text/event-stream":
            events = [json.loads(line[6:]) for line in body.splitlines() if line.startswith(b"data: ")]
            message = next(event for event in events if event.get("id") == page)
        else:
            message = json.loads(body)
        result = message["result"]
        for tool in result["tools"]:
            name = tool["name"]
            if name in tools:
                raise ValueError(f"Duplicate tool returned by tools/list: {name}")
            tools[name] = tool["inputSchema"]
        cursor = result.get("nextCursor")
        if not cursor:
            return tools
    raise ValueError("Tool catalog has more than ten pages")


def check_first_period(tools):
    single = tools["create_partner_ruble_subscription_checkout"]
    reusable = tools["create_partner_ruble_payment_offer"]
    first = single["properties"].get("first_period", {})
    if "first_period" in single.get("required", []) or "first_period" in reusable["properties"]:
        raise ValueError("The first_period availability described in SKILL.md needs an update")

    variants = first.get("anyOf", [])
    objects = [variant for variant in variants if variant.get("type") == "object"]
    if len(variants) != 2 or len(objects) != 1 or {v.get("type") for v in variants} != {"object", "null"}:
        raise ValueError("Expected first_period to be an optional object in the single-buyer schema")

    period = objects[0]
    # The MCP schema accepts positive kopecks. The checkout guide documents the backend's 1 RUB floor.
    constraints = {
        "amount_kopecks": {"type": "integer", "minimum": 1, "maximum": None},
        "duration_days": {"type": "integer", "minimum": 5, "maximum": 30},
    }
    properties = period.get("properties", {})
    if (period.get("additionalProperties") is not False or set(properties) != set(constraints)
            or set(period.get("required", [])) != set(constraints)):
        raise ValueError("The first_period fields or their required status changed")
    for field, expected in constraints.items():
        if any(properties[field].get(key) != value for key, value in expected.items()):
            raise ValueError(f"The first_period constraints for {field} changed")


def main():
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = skill.split("## Available tools\n", 1)[1].split("\n## ", 1)[0]
    documented = re.findall(r"(?m)^- \*\*`([a-z][a-z_0-9]+)`\*\*", section)
    if len(documented) != len(set(documented)):
        raise ValueError("Each tool needs exactly one catalog entry")

    tools = live_catalog()
    missing = sorted(set(tools) - set(documented))
    unexpected = sorted(set(documented) - set(tools))
    if missing or unexpected:
        raise ValueError(f"Catalog drift: undocumented {missing}, unavailable {unexpected}")

    if f"describes the {len(tools)} MCP tools" not in readme:
        raise ValueError("The README tool count differs from the live catalog")
    if GUIDE_URL not in readme or "https://docs.thenextgen.store/" in readme:
        raise ValueError("Use the direct public customer guide link")
    kind, guide = fetch(request(GUIDE_URL))
    if kind != "text/html" or GUIDE_TITLE not in guide.decode("utf-8"):
        raise ValueError("Customer guide returned an unexpected page")

    check_first_period(tools)
    print(f"Checked {len(tools)} tools, the direct guide, and the first_period contract")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
