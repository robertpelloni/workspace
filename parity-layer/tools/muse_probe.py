#!/usr/bin/env python3
"""
Read-only CDP probe of the Muse.ai tab (Master Directive §2.1).

Purpose: establish thread context BEFORE posting anything to Muse.ai.
This tool only reads DOM state. It never types, clicks, submits, or logs in.

Gotcha that made the first version useless: a bare `await ws.recv()` returns
whatever message arrives next — usually the `Runtime.enable` ack, not the
evaluate result. Always correlate on the JSON-RPC message id.

Usage:
    python muse_probe.py [--tab <targetId>]
"""

import argparse
import asyncio
import json
import sys
import urllib.request

try:
    import websockets
except ImportError:
    sys.exit("need: pip install websockets")

CDP = "http://127.0.0.1:9222"

PROBE_EXPR = """(()=>{const q=s=>[...document.querySelectorAll(s)];
return JSON.stringify({
  title:document.title, url:location.href,
  text:(document.body?.innerText||'').slice(0,700),
  inputs:q('textarea,input[type=text],[contenteditable=true]').map(e=>({
    tag:e.tagName,
    ph:e.getAttribute('placeholder')||'',
    aria:e.getAttribute('aria-label')||''
  })).slice(0,8),
  btns:q('button')
    .map(b=>(b.innerText||b.getAttribute('aria-label')||'').trim())
    .filter(Boolean).slice(0,20)
},null,1)})()"""


def find_tab(tab_id):
    with urllib.request.urlopen(CDP + "/json/list", timeout=10) as r:
        targets = json.loads(r.read().decode())
    for t in targets:
        if t["id"].startswith(tab_id):
            return t
    return None


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tab", default="22A2A50B")
    args = ap.parse_args()

    tgt = find_tab(args.tab)
    if not tgt:
        sys.exit(f"no CDP target starting with {args.tab}")

    print("tab url:", tgt["url"])

    async with websockets.connect(tgt["webSocketDebuggerUrl"], max_size=32 * 1024 * 1024) as ws:
        seq = 0

        async def rpc(method, params=None):
            """Send a CDP command and return the matching response by id."""
            nonlocal seq
            seq += 1
            mine = seq
            await ws.send(json.dumps({"id": mine, "method": method, "params": params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get("id") == mine:
                    return msg

        await rpc("Runtime.enable")
        await rpc("Page.enable")

        res = await rpc("Runtime.evaluate", {"expression": PROBE_EXPR, "returnByValue": True})
        print(res.get("result", {}).get("result", {}).get("value", "<no value>"))


if __name__ == "__main__":
    asyncio.run(main())