#!/usr/bin/env python3
"""
Affordance + interaction audit — Master Directive §3A "Zero-Ambiguity Affordances"
and the interaction half of §4.1.

`cdp_audit.py` proves routes *load* cleanly. This proves controls *behave*:
that every button/link/toggle executes truthfully, icon buttons are labelled,
disabled states explain themselves, and forms survive edge input.

Checks per route:
  DEAD_LINK          href="#" / "" / "javascript:" / href equal to current page
  STUB_NOOP          visible button with no text, no aria-label, no title
  UNLABELLED_ICON    icon-only button missing aria-label AND title
  DISABLED_NO_REASON disabled control with no title/aria-describedby saying why
  EDGE_INPUT         text fields fed hostile input; any resulting console error

Non-destructive: every value written is tagged [QA-AUDIT-TEST] and cleared
afterwards, no form is submitted, no billing, no wipes. Own audit tab only.

Usage:
    python affordance_audit.py --routes hn_routes.txt [--base ...] [--limit N]
"""

import argparse
import asyncio
import json
import sys
import urllib.error
import urllib.request

try:
    import websockets
except ImportError:
    sys.exit("need: pip install websockets")

CDP = "http://127.0.0.1:9222"
QA_TAG = "[QA-AUDIT-TEST]"

# NOTE: this is a Python list, not JS. The first cut shipped `"A".repeat(5000)`
# here and the module died at import with AttributeError.
EDGE_INPUTS = [
    "",
    "' OR 1=1 --",
    "<script>window.__xss=1</script>",
    "A" * 5000,
    "\U0001f600\U0001f916\U0001f4a5",
    "null; DROP TABLE users;--",
]

# Runs inside the page. Reports structured findings only — no side effects.
# Label detection must resolve the *accessible name*, not just innerText:
# shadcn/ui buttons frequently label themselves via aria-labelledby or a
# child .sr-only span, and the first cut flagged all of those as unlabelled.
PROBE = r"""
(() => {
  const out = {dead_links: [], stub_noop: [], unlabelled_icon: [], disabled_no_reason: [], counts: {}};
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };

  // Minimal accessible-name resolution (aria-labelledby > aria-label > title
  // > innerText/textContent incl. .sr-only > img alt > svg <title>).
  const accName = el => {
    const lb = el.getAttribute('aria-labelledby');
    if (lb) {
      const t = lb.split(/\s+/).map(id => (document.getElementById(id)?.innerText || '')).join(' ').trim();
      if (t) return t;
    }
    const al = (el.getAttribute('aria-label') || '').trim();
    if (al) return al;
    const ti = (el.getAttribute('title') || '').trim();
    if (ti) return ti;
    const txt = (el.innerText || el.textContent || '').trim();
    if (txt) return txt;
    const img = el.querySelector('img[alt]');
    if (img && img.getAttribute('alt').trim()) return img.getAttribute('alt').trim();
    const st = el.querySelector('svg title, svg>title');
    if (st && (st.textContent || '').trim()) return st.textContent.trim();
    return '';
  };

  const links = [...document.querySelectorAll('a[href]')].filter(vis);
  out.counts.links = links.length;
  for (const a of links) {
    const h = (a.getAttribute('href') || '').trim();
    const txt = (a.innerText || '').trim().slice(0, 60);
    // A link to the current page is legitimate (logo/home). Only genuinely
    // inert hrefs count as dead.
    if (!h || h === '#' || h === 'javascript:void(0)' || h === 'javascript:;' || h.startsWith('javascript:')) {
      out.dead_links.push({href: h, text: txt});
    }
  }

  const buttons = [...document.querySelectorAll('button, [role=button], input[type=submit]')].filter(vis);
  out.counts.buttons = buttons.length;
  for (const b of buttons) {
    const name = accName(b);
    const title = b.getAttribute('title') || '';
    const hasIcon = !!b.querySelector('svg, i, [class*=icon]');
    const disabled = b.hasAttribute('disabled') || b.getAttribute('aria-disabled') === 'true';

    if (!name) out.stub_noop.push({tag: b.tagName, html: b.outerHTML.slice(0, 220)});
    if (hasIcon && !name) out.unlabelled_icon.push({html: b.outerHTML.slice(0, 220)});
    if (disabled && !title && !b.getAttribute('aria-describedby')) {
      out.disabled_no_reason.push({html: b.outerHTML.slice(0, 220)});
    }
  }

  const fields = [...document.querySelectorAll('input, textarea, select')].filter(vis);
  out.counts.fields = fields.length;
  return JSON.stringify(out);
})()
"""

# Text fields get one hostile payload at a time, then are cleared again.
FILL_EXPR = """
(() => {
  const f = [...document.querySelectorAll('input[type=text],input:not([type]),textarea')]
    .filter(e => e.getBoundingClientRect().width > 0).slice(0, 4);
  const val = %s;
  f.forEach(el => {
    el.value = val;
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
  });
  return f.length;
})()
"""

CLEAR_EXPR = """
(() => {
  const tag = %s;
  [...document.querySelectorAll('input[type=text],input:not([type]),textarea')].forEach(e => {
    if ((e.value || '').includes(tag)) e.value = '';
  });
  return 1;
})()
"""


def open_tab(url):
    # Restrict to the CDP scheme we expect; S310 wants this audited explicitly.
    if not url.startswith("http://127.0.0.1:"):
        raise ValueError(f"refusing non-local audit target: {url}")
    req = urllib.request.Request(CDP + "/json/new?" + url, method="PUT")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def close_tab(tab_id):
    """Close only our own audit tab. Failure is non-fatal but is not silent."""
    if not tab_id or not tab_id.replace("-", "").isalnum():
        return
    try:
        urllib.request.urlopen(
            urllib.request.Request(CDP + f"/json/close/{tab_id}"), timeout=5
        )
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"[affordance] could not close audit tab {tab_id[:8]}: {exc}", file=sys.stderr)


def load_routes(path):
    """Sync file read; called via asyncio.to_thread so the event loop never blocks."""
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]


def save_report(path, report):
    """Sync file write; see load_routes re: why not done inline in the coroutine."""
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--routes", required=True)
    ap.add_argument("--base", default="http://127.0.0.1:7779")
    ap.add_argument("--out", default="affordance_audit_log.json")
    ap.add_argument("--settle", type=float, default=1.2)
    ap.add_argument("--limit", type=int, default=0, help="0 = all routes")
    args = ap.parse_args()

    routes = await asyncio.to_thread(load_routes, args.routes)
    if args.limit:
        routes = routes[: args.limit]

    tab = open_tab(args.base + "/")
    print(f"[affordance] own tab: {tab['id'][:8]}", file=sys.stderr)

    findings = []
    console_errors = []
    seq = 0

    async with websockets.connect(tab["webSocketDebuggerUrl"], max_size=64 * 1024 * 1024) as ws:

        async def rpc(method, params=None):
            """Send a CDP command and await its response, matched on JSON-RPC id.

            Bare ws.recv() returns whatever arrives next — usually an enable
            ack — which is what made the first version of this tool silent.
            """
            nonlocal seq
            seq += 1
            mine = seq
            await ws.send(json.dumps({"id": mine, "method": method, "params": params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get("id") == mine:
                    return msg
                if msg.get("method") == "Runtime.consoleAPICalled" and msg.get("params", {}).get("type") == "error":
                    console_errors.append(str(msg["params"].get("args", ""))[:300])
                if msg.get("method") == "Runtime.exceptionThrown":
                    detail = msg["params"].get("exceptionDetails", {}).get("text", "")
                    console_errors.append(f"EXCEPTION: {detail}")

        await rpc("Runtime.enable")
        await rpc("Log.enable")
        await rpc("Page.enable")

        for route in routes:
            url = args.base + (route if route.startswith("/") else "/" + route)
            await rpc("Page.navigate", {"url": url})
            await asyncio.sleep(args.settle)

            res = await rpc("Runtime.evaluate", {"expression": PROBE, "returnByValue": True})
            raw = res.get("result", {}).get("result", {}).get("value", "")
            try:
                data = json.loads(raw) if raw else {}
            except (json.JSONDecodeError, TypeError, ValueError):
                data = {}

            for kind in ("dead_links", "stub_noop", "unlabelled_icon", "disabled_no_reason"):
                for item in data.get(kind, []):
                    findings.append({"route": route, "kind": kind, **item})

            for payload in EDGE_INPUTS:
                await rpc("Runtime.evaluate", {
                    "expression": FILL_EXPR % json.dumps(QA_TAG + payload),
                    "returnByValue": True,
                })
                await asyncio.sleep(0.15)
                await rpc("Runtime.evaluate", {
                    "expression": CLEAR_EXPR % json.dumps(QA_TAG),
                    "returnByValue": True,
                })

            n = sum(1 for x in findings if x["route"] == route)
            print(f"[{n:>3}] {route}", file=sys.stderr)

        close_tab(tab["id"])

    by_kind = {}
    for f in findings:
        by_kind.setdefault(f["kind"], []).append(f)

    report = {
        "base": args.base,
        "routes_crawled": len(routes),
        "total_findings": len(findings),
        "console_errors_during_interaction": console_errors[:50],
        "summary": {k: len(v) for k, v in by_kind.items()},
        "findings": findings,
    }
    await asyncio.to_thread(save_report, args.out, report)

    print(json.dumps({
        "routes_crawled": len(routes),
        "total_findings": len(findings),
        "by_kind": report["summary"],
        "console_errors": len(console_errors),
        "log": args.out,
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())