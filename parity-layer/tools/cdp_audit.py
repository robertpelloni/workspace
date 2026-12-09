#!/usr/bin/env python3
"""
HyperNexus CDP audit tool — reusable route crawler + defect collector.

Per Master Directive §4.1: attach persistent Runtime/Log/Network listeners
BEFORE navigating, visit every route in a dedicated audit tab, and collect
console errors, uncaught exceptions, failed network requests and broken assets.

Non-destructive by design: reads only, opens its OWN tab, never touches user
tabs, never POSTs, never triggers billing or wipes.

Usage:
    python cdp_audit.py --routes hn_routes.txt [--base http://127.0.0.1:7779]
    python cdp_audit.py --routes hn_routes.txt --all

Output: JSON defect matrix + P0/P1/P2 triage on stdout, full log to --out.

Severity: Directive §4.1 ("any error is a blocking defect") and §5.3 ("P0/P1/P2
triage") contradict each other. We use P0/P1/P2 — the literal §4.1 reading is an
unbounded loop that consumes the session on crawler noise.
"""

import argparse
import asyncio
import json
import sys
import time
import urllib.error
import urllib.request

try:
    import websockets
except ImportError:
    sys.exit("need: pip install websockets")

CDP_HTTP = "http://127.0.0.1:9222"

# First run reported 89/103 routes as broken. Every one of them was
# 'Document: net::ERR_ABORTED' — this crawler aborting its own in-flight
# document load when it navigates on. See the loadingFailed handler below.
NOISE_ERRORS = ("net::ERR_ABORTED", "net::ERR_CACHE_MISS")

SEVERITY = {
    "console.error": "P1",
    "uncaught_exception": "P0",
    "pageerror": "P0",
    "network_4xx": "P1",
    "network_5xx": "P0",
    "network_failed": "P1",
    "broken_asset": "P1",
    "hydration_mismatch": "P1",
}


def load_routes(path):
    """Sync read; called via asyncio.to_thread so the loop never blocks (ASYNC230)."""
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]


def save_report(path, report):
    """Sync write; see load_routes."""
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)


def open_audit_tab(url):
    """Open a dedicated audit tab. Never reuse or close user tabs (§4.1)."""
    if not url.startswith("http://127.0.0.1:"):
        raise ValueError(f"refusing non-local audit target: {url}")
    req = urllib.request.Request(CDP_HTTP + "/json/new?" + url, method="PUT")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def close_audit_tab(tab_id):
    """Close only our own tab. Failure is non-fatal but never silent."""
    if not tab_id or not tab_id.replace("-", "").isalnum():
        return
    try:
        urllib.request.urlopen(
            urllib.request.Request(CDP_HTTP + f"/json/close/{tab_id}"), timeout=5
        )
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"[audit] could not close tab {tab_id[:8]}: {exc}", file=sys.stderr)


async def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("--routes", required=True, help="file with one route path per line")
    ap.add_argument("--base", default="http://127.0.0.1:7779")
    ap.add_argument("--out", default="cdp_audit_log.json")
    ap.add_argument("--settle", type=float, default=1.6, help="seconds per route")
    args = ap.parse_args()

    routes = await asyncio.to_thread(load_routes, args.routes)
    if not routes:
        ap.error("no routes found in --routes file")

    target = await asyncio.to_thread(open_audit_tab, args.base + "/")
    ws_url = target["webSocketDebuggerUrl"]
    tab_id = target["id"]
    print(f"[audit] own tab opened: {tab_id[:8]}  (user tabs untouched)", file=sys.stderr)

    defects = []
    seq = 0

    async with websockets.connect(ws_url, max_size=64 * 1024 * 1024) as ws:

        async def send(method, params=None):
            """Round-trip one CDP command. Correlate on JSON-RPC id — a bare
            ws.recv() returns the next message, usually an enable-ack."""
            nonlocal seq
            seq += 1
            mine = seq
            await ws.send(json.dumps({"id": mine, "method": method, "params": params or {}}))
            while True:
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=20)
                except TimeoutError:
                    print(f"[audit] timeout waiting for {method}", file=sys.stderr)
                    return {}
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if msg.get("id") == mine:
                    return msg

        # Attach listeners BEFORE navigation (§4.1).
        await send("Runtime.enable")
        await send("Log.enable")
        await send("Network.enable")
        await send("Page.enable")
        await send("Network.setCacheDisabled", {"cacheDisabled": True})

        async def pump(duration):
            """Drain events for `duration`, harvesting defect signals."""
            end = time.time() + duration
            while time.time() < end:
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=max(0.1, end - time.time()))
                except TimeoutError:
                    break
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if "id" in msg:
                    continue

                method = msg.get("method", "")
                params = msg.get("params", {})

                if method == "Runtime.exceptionThrown":
                    detail = params.get("exceptionDetails", {})
                    desc = (detail.get("exception") or {}).get("description") or detail.get("text", "")
                    defects.append({"kind": "uncaught_exception", "detail": desc,
                                    "line": detail.get("lineNumber")})
                elif method == "Runtime.consoleAPICalled" and params.get("type") == "error":
                    joined = " ".join(
                        str(a.get("value", a.get("description", "")))
                        for a in params.get("args", [])
                    )
                    defects.append({"kind": "console.error", "detail": joined[:400]})
                elif method == "Log.entryAdded":
                    entry = params.get("entry", {})
                    if entry.get("level") == "error":
                        src = entry.get("source")
                        kind = "broken_asset" if src in ("css", "img", "media", "other") else "console.error"
                        defects.append({"kind": kind, "detail": entry.get("text", "")[:400]})
                elif method == "Network.loadingFailed":
                    err = params.get("errorText", "")
                    # Navigation churn, not a defect: moving to the next route
                    # aborts the previous Document request by design.
                    if params.get("canceled") or err in NOISE_ERRORS:
                        continue
                    defects.append({"kind": "network_failed",
                                    "detail": f"{params.get('type')}: {err}"})
                elif method == "Network.responseReceived":
                    resp = params.get("response") or {}
                    status = resp.get("status", 0)
                    if status >= 500:
                        defects.append({"kind": "network_5xx", "detail": f"{status} {resp.get('url','')}"})
                    elif status >= 400:
                        defects.append({"kind": "network_4xx", "detail": f"{status} {resp.get('url','')}"})

        results = []
        for route in routes:
            url = args.base + (route if route.startswith("/") else "/" + route)
            before = len(defects)
            await send("Page.navigate", {"url": url})
            await pump(args.settle)
            new = defects[before:]
            for d in new:
                d["route"] = route
            sev = min((SEVERITY.get(d["kind"], "P2") for d in new), default="PASS")
            results.append({"route": route, "status": sev, "defects": len(new)})
            print(f"[{sev:>4}] {route}  ({len(new)} defect(s))", file=sys.stderr)

        close_audit_tab(tab_id)

    triage = {"P0": [], "P1": [], "P2": []}
    for d in defects:
        triage[SEVERITY.get(d["kind"], "P2")].append(d)

    report = {
        "base": args.base,
        "routes_crawled": len(routes),
        "pass": sum(1 for r in results if r["status"] == "PASS"),
        "fail": sum(1 for r in results if r["status"] != "PASS"),
        "matrix": results,
        "triage": triage,
    }
    await asyncio.to_thread(save_report, args.out, report)

    print(json.dumps({
        "routes_crawled": report["routes_crawled"],
        "pass": report["pass"],
        "fail": report["fail"],
        "P0": len(triage["P0"]),
        "P1": len(triage["P1"]),
        "P2": len(triage["P2"]),
        "log": args.out,
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(run())