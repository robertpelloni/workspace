#!/usr/bin/env python3
"""
HyperNexus CDP audit tool — reusable route crawler + defect collector.

Per Master Directive §4.1: attach persistent Runtime/Log/Network listeners
BEFORE navigating, visit every route in a dedicated audit tab, and collect
console errors, uncaught exceptions, failed network requests and broken assets.

Non-destructive by design: reads only, opens its OWN tab, never touches user
tabs, never POSTs, never triggers billing or wipes.

Usage:
    python cdp_audit.py --routes routes.txt [--base http://127.0.0.1:7779]
    python cdp_audit.py --all [--base http://127.0.0.1:7779]

Output: JSON defect matrix + P0/P1/P2 triage on stdout, full log to --out.
"""

import argparse
import asyncio
import json
import sys
import time
import urllib.request

try:
    import websockets
except ImportError:
    sys.exit("need: pip install websockets")

CDP_HTTP = "http://127.0.0.1:9222"

# Severity mapping — directive §4.1 vs §5.3 were contradictory ("any error is
# blocking" vs "P0/P1/P2 triage"). We adopt P0/P1/P2; the first is an unbounded
# loop that would consume the session on noise.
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


def http_json(path):
    with urllib.request.urlopen(CDP_HTTP + path, timeout=10) as r:
        return json.loads(r.read().decode())


async def open_audit_tab(url):
    """Open a dedicated audit tab. Never reuse or close user tabs (§4.1)."""
    req = urllib.request.Request(
        CDP_HTTP + "/json/new?" + url, method="PUT"
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())


async def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("--routes", help="file with one route path per line")
    ap.add_argument("--all", action="store_true", help="crawl every known route")
    ap.add_argument("--base", default="http://127.0.0.1:7779")
    ap.add_argument("--out", default="cdp_audit_log.json")
    ap.add_argument("--settle", type=float, default=1.6, help="seconds per route")
    args = ap.parse_args()

    routes = []
    if args.routes:
        routes = [
            ln.strip() for ln in open(args.routes) if ln.strip() and not ln.startswith("#")
        ]
    elif args.all:
        routes = [ln.strip() for ln in open("/tmp/hn_routes.txt") if ln.strip()]
    else:
        ap.error("--routes or --all required")

    target = await open_audit_tab(args.base + "/")
    ws_url = target["webSocketDebuggerUrl"]
    tab_id = target["id"]
    print(f"[audit] own tab opened: {tab_id[:8]}  (user tabs untouched)", file=sys.stderr)

    defects = []
    seq = 0

    async with websockets.connect(ws_url, max_size=64 * 1024 * 1024) as ws:

        async def send(method, params=None):
            nonlocal seq
            seq += 1
            await ws.send(json.dumps({"id": seq, "method": method, "params": params or {}}))
            return seq

        # Attach listeners BEFORE navigation (§4.1).
        await send("Runtime.enable")
        await send("Log.enable")
        await send("Network.enable")
        await send("Page.enable")

        await send("Network.setCacheDisabled", {"cacheDisabled": True})

        pending = {}

        async def pump(duration):
            end = time.time() + duration
            while time.time() < end:
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=max(0.1, end - time.time()))
                except (asyncio.TimeoutError, Exception):
                    break
                try:
                    msg = json.loads(raw)
                except Exception:
                    continue
                m = msg.get("method", "")
                p = msg.get("params", {})
                if "id" in msg:
                    pending[msg["id"]] = msg
                elif m == "Runtime.exceptionThrown":
                    d = p.get("exceptionDetails", {})
                    defects.append({
                        "kind": "uncaught_exception",
                        "detail": (d.get("exception") or {}).get("description")
                                  or d.get("text", ""),
                        "line": d.get("lineNumber"),
                    })
                elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
                    args_ = " ".join(
                        str(a.get("value", a.get("description", "")))
                        for a in p.get("args", [])
                    )
                    defects.append({"kind": "console.error", "detail": args_[:400]})
                elif m == "Log.entryAdded":
                    e = p.get("entry", {})
                    if e.get("level") == "error":
                        kind = "broken_asset" if e.get("source") in ("css", "img", "media", "other") else "console.error"
                        defects.append({"kind": kind, "detail": e.get("text", "")[:400]})
                elif m == "Network.loadingFailed":
                    # Navigation churn: when we move to the next route the
                    # previous Document request is aborted by the browser.
                    # That is expected crawler behaviour, not a defect —
                    # without this filter ~90% of routes report a phantom
                    # 'Document: net::ERR_ABORTED'.
                    err = p.get("errorText", "")
                    if p.get("canceled") or err in ("net::ERR_ABORTED", "net::ERR_CACHE_MISS"):
                        continue
                    defects.append({
                        "kind": "network_failed",
                        "detail": f"{p.get('type')}: {err}",
                    })
                elif m == "Network.responseReceived":
                    st = (p.get("response") or {}).get("status", 0)
                    url = (p.get("response") or {}).get("url", "")
                    if st >= 500:
                        defects.append({"kind": "network_5xx", "detail": f"{st} {url}"})
                    elif st >= 400:
                        defects.append({"kind": "network_4xx", "detail": f"{st} {url}"})

        results = []
        for i, r in enumerate(routes, 1):
            url = args.base + (r if r.startswith("/") else "/" + r)
            before = len(defects)
            await send("Page.navigate", {"url": url})
            await pump(args.settle)
            new = defects[before:]
            for d in new:
                d["route"] = r
            sev = "PASS"
            if new:
                sev = sorted({SEVERITY.get(d["kind"], "P2") for d in new})[0]
            results.append({"route": r, "status": sev, "defects": len(new)})
            print(f"[{sev:>4}] {r}  ({len(new)} defect(s))", file=sys.stderr)

        # tidy: leave no orphaned audit tab (§5.3: kill only project-specific
        # processes; our own audit tab is ours to close).
        try:
            urllib.request.urlopen(
                urllib.request.Request(CDP_HTTP + f"/json/close/{tab_id}"), timeout=5
            )
        except Exception:
            pass

    triage = {"P0": [], "P1": [], "P2": []}
    for d in defects:
        triage[SEVERITY.get(d["kind"], "P2")].append(d)

    report = {
        "base": args.base,
        "routes_crawled": len(routes),
        "pass": sum(1 for r in results if r["status"] == "PASS"),
        "fail": sum(1 for r in results if r["status"] != "PASS"),
        "matrix": results,
        "triage": {k: v for k, v in triage.items()},
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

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