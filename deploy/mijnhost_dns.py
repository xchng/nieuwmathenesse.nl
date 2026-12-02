#!/usr/bin/env python3
"""Set DNS for nieuwmathenesse.nl + nieuw-mathenesse.nl via the mijn.host API v2.

Dry run by default: prints current and planned records. Pass --apply to write.

  python3 deploy/mijnhost_dns.py                 # show plan
  python3 deploy/mijnhost_dns.py --apply         # write
  python3 deploy/mijnhost_dns.py --mail-from roffanova.nl --apply

API key: MIJNHOST_KEY from /etc/roffanova/env (or the environment).

What it does
  nieuwmathenesse.nl   A @ + www -> VPS, removes AAAA/CNAME on @/www,
                       MX + SPF + _dmarc copied from --mail-from (a domain whose mail
                       already runs on your mijn.host package), so info@ can be a forwarder there.
  nieuw-mathenesse.nl  A @ + www -> VPS (nginx 301s to the main domain),
                       no mail: MX removed, SPF -all, DMARC reject (anti-spoofing).
All other existing records (verification TXT, DKIM, etc.) are kept.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://mijn.host/api/v2"
VPS_IPV4 = "159.195.77.97"
MAIN = "nieuwmathenesse.nl"
ALIAS = "nieuw-mathenesse.nl"
TTL = 3600


def load_key() -> str:
    key = os.environ.get("MIJNHOST_KEY", "")
    if not key and os.path.exists("/etc/roffanova/env"):
        with open("/etc/roffanova/env") as fh:  # manual parse, same as other scripts
            for line in fh:
                line = line.strip()
                if line.startswith("MIJNHOST_KEY="):
                    key = line.split("=", 1)[1].strip().strip("'").strip('"')
    if not key:
        sys.exit("MIJNHOST_KEY not found (env or /etc/roffanova/env)")
    return key


def call(method: str, path: str, key: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Api-Key": key, "Accept": "application/json",
                                          "Content-Type": "application/json", "User-Agent": "nieuwmathenesse-setup/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> HTTP {e.code}: {e.read().decode(errors='replace')}")


def get_records(domain: str, key: str) -> list[dict]:
    res = call("GET", f"/domains/{domain}/dns", key)
    data = res.get("data", res)
    recs = data.get("records") if isinstance(data, dict) else data
    if not isinstance(recs, list):
        sys.exit(f"Unexpected response for {domain}: {json.dumps(res)[:500]}")
    return recs


def fqdn_style(records: list[dict], domain: str):
    """Return a function that renders a relative name ('@', 'www', '_dmarc') in the style the API uses."""
    names = [r.get("name", "") for r in records]
    dotted = any(n.endswith(".") for n in names)
    full = any(n.rstrip(".").endswith(domain) for n in names)

    def render(rel: str) -> str:
        if not full:
            return rel
        base = domain if rel == "@" else f"{rel}.{domain}"
        return base + "." if dotted else base
    return render


def rel(name: str, domain: str) -> str:
    n = name.rstrip(".")
    if n in ("", "@", domain):
        return "@"
    if n.endswith("." + domain):
        return n[: -(len(domain) + 1)]
    return n


def plan(domain: str, current: list[dict], extra: list[tuple[str, str, str]], drop: set[tuple[str, str]]) -> list[dict]:
    render = fqdn_style(current, domain)
    keep = [r for r in current if (r.get("type", "").upper(), rel(r.get("name", ""), domain)) not in drop]
    for typ, name, value in extra:
        keep.append({"type": typ, "name": render(name), "value": value, "ttl": TTL})
    return keep


def show(title: str, recs: list[dict]) -> None:
    print(f"\n== {title}")
    for r in sorted(recs, key=lambda x: (x.get("type", ""), x.get("name", ""))):
        print(f"  {r.get('type',''):6} {r.get('name',''):40} {r.get('ttl','')!s:6} {r.get('value','')}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="write the records (default: dry run)")
    ap.add_argument("--mail-from", default="roffanova.nl", help="copy MX/SPF/DMARC from this domain (mail on your mijn.host package)")
    args = ap.parse_args()
    key = load_key()

    ref = get_records(args.mail_from, key)
    ref_mx = [(r["type"].upper(), "@", r["value"]) for r in ref if r.get("type", "").upper() == "MX" and rel(r["name"], args.mail_from) == "@"]
    ref_spf = [("TXT", "@", r["value"]) for r in ref if r.get("type", "").upper() == "TXT" and rel(r["name"], args.mail_from) == "@" and "v=spf1" in r.get("value", "")]
    ref_dmarc = [("TXT", "_dmarc", r["value"]) for r in ref if r.get("type", "").upper() == "TXT" and rel(r["name"], args.mail_from) == "_dmarc"]
    if not ref_mx:
        sys.exit(f"No MX found on {args.mail_from}; pick a --mail-from domain whose mail runs on mijn.host")
    show(f"reference mail records from {args.mail_from}", [{"type": t, "name": n, "value": v} for t, n, v in ref_mx + ref_spf + ref_dmarc])

    web = [("A", "@", VPS_IPV4), ("A", "www", VPS_IPV4)]
    web_drop = {(t, n) for t in ("A", "AAAA", "CNAME", "ALIAS") for n in ("@", "www")}

    # main domain
    cur_main = get_records(MAIN, key)
    show(f"{MAIN} current", cur_main)
    # only drop SPF TXT at apex, keep other apex TXT (verification)
    cur_main_f = [r for r in cur_main if not (r.get("type", "").upper() == "TXT" and rel(r["name"], MAIN) == "@" and "v=spf1" in r.get("value", ""))]
    cur_main_f = [r for r in cur_main_f if not (r.get("type", "").upper() == "TXT" and rel(r["name"], MAIN) == "_dmarc")] if ref_dmarc else cur_main_f
    new_main = plan(MAIN, cur_main_f, web + ref_mx + ref_spf + ref_dmarc, web_drop | {("MX", "@")})
    show(f"{MAIN} planned", new_main)

    # alias domain: web only, explicitly no mail
    cur_alias = get_records(ALIAS, key)
    show(f"{ALIAS} current", cur_alias)
    cur_alias_f = [r for r in cur_alias if not (r.get("type", "").upper() == "TXT" and (
        (rel(r["name"], ALIAS) == "@" and "v=spf1" in r.get("value", "")) or rel(r["name"], ALIAS) == "_dmarc"))]
    no_mail = [("TXT", "@", "v=spf1 -all"), ("TXT", "_dmarc", "v=DMARC1; p=reject;")]
    new_alias = plan(ALIAS, cur_alias_f, web + no_mail, web_drop | {("MX", "@")})
    show(f"{ALIAS} planned", new_alias)

    if not args.apply:
        print("\nDry run. Re-run with --apply to write these records.")
        return
    for domain, recs in ((MAIN, new_main), (ALIAS, new_alias)):
        res = call("PUT", f"/domains/{domain}/dns", key, {"records": recs})
        print(f"PUT {domain}: {res.get('status')} {res.get('status_description', '')}")
    print("Done. Propagation usually takes a few minutes.")


if __name__ == "__main__":
    main()
